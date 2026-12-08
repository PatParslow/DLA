"""Sign event examples in a Markdown file with the published test keys.

Write "sig": "COMPUTE-SAM" (reviewer key) or "sig": "COMPUTE-DLA" (the DLA's
federation key) in an example's signature object, with the matching
public_key, then run:

    python tools/sign_examples.py docs/05-interfaces/<file>.md

Each placeholder is replaced by the Ed25519 signature over
"DLA-EVT-SIG-v1\n" + the canonical envelope without event_id, seq,
recorded_at, prev_hash and signature (Volume 5, EVT-ENV-24). Re-sign an
example whenever its content changes; tools/validate_events.py reports one
that no longer verifies. Needs the `cryptography` package.
"""
import io
import json
import re
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

KEYS = {"COMPUTE-SAM": "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
        "COMPUTE-DLA": "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb"}


def sign_block(m):
    b = m.group(1)
    for placeholder, seed in KEYS.items():
        if placeholder in b:
            d = json.loads(b)
            sk = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(seed))
            pub = sk.public_key().public_bytes_raw().hex()
            if pub != d["signature"]["public_key"]:
                sys.exit(f"{d['type']}: public_key does not match {placeholder}")
            body = {k: v for k, v in d.items() if k not in ("event_id", "seq", "recorded_at", "prev_hash", "signature")}
            data = b"DLA-EVT-SIG-v1\n" + json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
            b = b.replace(placeholder, sk.sign(data).hex())
            print("signed", d["type"])
    return "```json\n" + b + "```"


def main():
    path = sys.argv[1]
    md = io.open(path, encoding="utf-8").read()
    new = re.sub(r"```json\n(.*?)```", sign_block, md, flags=re.S)
    if new != md:
        io.open(path, "w", encoding="utf-8", newline="\n").write(new)


if __name__ == "__main__":
    main()
