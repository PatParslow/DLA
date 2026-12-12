"""Validate the event examples of Volume 5 (docs/05-interfaces).

Checks, for every ```json block that is an event envelope (has
producer_event_key) in chapters 3 to 7:

- the JSON parses, object keys are sorted, there are no floats, rationals are
  reduced, and every opinion's b + d + u is 1 with u > 0 (canonical form,
  Volume 5 chapter 1);
- the type is in tools/event_registry.py, with the registry's category and an
  allowed producer; the producer event key matches the producer;
- sequencer fields (event_id, seq, recorded_at, prev_hash) are absent;
- subjects are sorted and unique, and every person named in the payload is a
  subject;
- the provenance origin fits the category;

and, across the volume:

- each event type has exactly one section heading, and every registry type has
  one; no two examples claim the same sequence number;
- every example payload conforms to the JSON Schema that payload_schemas.py builds
  from its type's payload table, and no field is loosely typed;
- the Produces and Consumes lists of chapter 9 agree with the registry
  (service_contracts.py);
- every signed example (with a "signature" object) in Volumes 5 to 9 verifies
  with Ed25519 over "DLA-EVT-SIG-v1\\n" + the canonical envelope without the
  sequencer fields and the signature, using the published test keys
  (RFC 8032 test vector 1 for Sam's reviewer key; the DLA key below).

Usage (from the repository root):
    python tools/validate_events.py [docs-dir]
Needs the `cryptography` package for the signature check and `jsonschema` for
the payload check.
"""
import fractions
import glob
import io
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_registry import R  # noqa: E402
import service_contracts  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAT = re.compile(r"^-?(0|[1-9][0-9]*)/([1-9][0-9]*)$")
SEQ_FIELDS = ("event_id", "seq", "recorded_at", "prev_hash")
# Example signing keys, published in Volume 5: seeds, not secrets.
TEST_KEYS = {
    "reviewer (Sam)": "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
    "DLA federation": "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
}


def canonical(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def check_value(o, path, errs):
    if isinstance(o, dict):
        k = list(o.keys())
        if k != sorted(k):
            errs.append(f"{path}: keys not sorted {k}")
        if set(o.keys()) == {"a", "b", "d", "u"}:
            try:
                v = [fractions.Fraction(o[x]) for x in "bdu"]
                if sum(v) != 1 or v[2] <= 0:
                    errs.append(f"{path}: opinion b + d + u = {sum(v)}, u = {v[2]}")
            except (ValueError, TypeError):
                errs.append(f"{path}: opinion with non-rational parts {o}")
        for kk, vv in o.items():
            check_value(vv, path + "." + kk, errs)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            check_value(v, path + f"[{i}]", errs)
    elif isinstance(o, float):
        errs.append(f"{path}: float")
    elif isinstance(o, str) and RAT.match(o):
        n, d = o.lstrip("-").split("/")
        if math.gcd(int(n), int(d)) != 1 and not (n == "0" and d == "1"):
            errs.append(f"{path}: unreduced rational {o}")


def check_envelope(d, where, errs):
    t = d.get("type")
    p = f"{where}: {t}"
    check_value(d, p, errs)
    r = R.get(t)
    if not r:
        errs.append(p + ": type not in the registry")
        return
    if d["category"] != r["cat"]:
        errs.append(p + f": category {d['category']}, registry says {r['cat']}")
    ps = d["producer"]["service"]
    if r["prod"] != ["any"] and ps not in r["prod"]:
        errs.append(p + f": producer {ps} not allowed")
    if not d["producer_event_key"].startswith(f'{ps}/{d["producer"]["instance"]}.e'):
        errs.append(p + ": producer_event_key does not match the producer")
    for k in SEQ_FIELDS:
        if k in d:
            errs.append(p + f": sequencer field {k} present")
    s = d["subjects"]
    if s != sorted(set(s)):
        errs.append(p + ": subjects not sorted and unique")
    o = d["provenance"]["origin"]
    if d["category"] == "observation" and o != "observed":
        errs.append(p + f": observation with origin {o}")
    if d["category"] == "proposal" and o not in ("proposed", "derived"):
        errs.append(p + f": proposal with origin {o}")
    for person in set(re.findall(r"dla\.pat-01/person/\d{10}", json.dumps(d["payload"]))):
        if person not in s:
            errs.append(p + f": {person} in the payload but not in subjects")


def check_signatures(docs, errs):
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    except ImportError:
        print("signatures: not checked (pip install cryptography)")
        return 0
    keys = {}
    for name, seed in TEST_KEYS.items():
        sk = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(seed))
        keys[sk.public_key().public_bytes_raw().hex()] = (name, sk)
    n = 0
    for f in sorted(glob.glob(os.path.join(docs, "0[5-9]-*", "*.md"))):
        for b in re.findall(r"```json\n(.*?)```", io.open(f, encoding="utf-8").read(), re.S):
            try:
                d = json.loads(b)
            except ValueError:
                continue
            if not (isinstance(d, dict) and isinstance(d.get("signature"), dict) and "sig" in d["signature"]):
                continue
            n += 1
            where = f"{os.path.relpath(f, docs)}: {d.get('type')}".replace("\\", "/")
            pk = d["signature"].get("public_key")
            if pk not in keys:
                errs.append(where + ": signed with a key that is not one of the published test keys")
                continue
            body = {k: v for k, v in d.items() if k not in SEQ_FIELDS + ("signature",)}
            sig = keys[pk][1].sign(b"DLA-EVT-SIG-v1\n" + canonical(body)).hex()
            if sig != d["signature"]["sig"]:
                errs.append(where + f": signature does not verify with the {keys[pk][0]} key; "
                            "the example was changed after it was signed")
    return n


def check_payloads(docs, errs):
    """Every example payload against the schema payload_schemas.py builds from its table."""
    try:
        import payload_schemas
    except ImportError:
        print("payloads: not checked (pip install jsonschema)")
        return 0
    schemas, loose = payload_schemas.build_all(docs)
    errs.extend("loosely typed field " + x for x in loose)
    errs.extend(payload_schemas.check_examples(docs, schemas))
    return len(schemas)


def main():
    docs = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs")
    vol5 = os.path.join(docs, "05-interfaces")
    errs, seen, heads, n_examples = [], {}, {}, 0
    for f in sorted(glob.glob(os.path.join(vol5, "0[3-7]-*.md"))):
        md = io.open(f, encoding="utf-8").read()
        name = os.path.basename(f)
        for m in re.finditer(r"^### \d+\.\d+\.\d+ `([A-Za-z]+)`", md, re.M):
            heads.setdefault(m.group(1), []).append(name)
        for m in re.finditer(r"committed as seq (\d+)", md):
            seen.setdefault(int(m.group(1)), []).append(name)
        for b in re.findall(r"```json\n(.*?)```", md, re.S):
            try:
                d = json.loads(b)
            except ValueError as e:
                errs.append(f"{name}: JSON does not parse ({e}): {b[:80]}")
                continue
            if isinstance(d, dict) and "producer_event_key" in d:
                n_examples += 1
                check_envelope(d, name, errs)
    for k, v in heads.items():
        if len(v) > 1:
            errs.append(f"event type {k} has {len(v)} headings: {v}")
    missing = sorted(set(R) - set(heads))
    if missing:
        errs.append(f"registry types with no heading in Volume 5: {missing}")
    extra = sorted(set(heads) - set(R))
    if extra:
        errs.append(f"Volume 5 headings not in the registry: {extra}")
    for k, v in seen.items():
        if len(v) > 1:
            errs.append(f"sequence number {k} claimed by {len(v)} examples: {v}")
    n_sig = check_signatures(docs, errs)
    n_schema = check_payloads(docs, errs)
    errs.extend("service contracts: " + f for f in service_contracts.findings(
        io.open(os.path.join(vol5, "09-service-contracts.md"), encoding="utf-8").read()))
    print(f"{len(heads)} event types, {n_examples} envelope examples, {n_sig} signed examples, "
          f"{n_schema} payload schemas")
    if errs:
        print("\n".join(errs))
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
