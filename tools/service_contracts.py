"""Check Volume 5, chapter 9 (service contracts) against tools/event_registry.py.

For every service section, the "Produces." and "Consumes." lists must agree with
the registry:

- every type named exists in the registry;
- a type a service lists as produced names that service (or "any") among its
  registry producers, and every type whose registry producers name the service is
  listed (the types every service produces, section 9.1.1, are implied);
- every type to which the service has a default subscription (Table 8.2) is listed
  as consumed (the audit-service receives everything and lists nothing);
- a type listed as consumed without a default subscription must have a routing
  rule in the registry (chapter 8, section 8.2.2), because routing is the only
  other way a service receives an event;
- each list ends with a full stop or a semicolon, not a dangling comma.

Usage (from the repository root):
    python tools/service_contracts.py
"""
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from event_registry import ALL, R  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICES = list(ALL)
# Section 9.1.1: produced or consumed by every service, so not repeated per section.
COMMON_PRODUCED = {"ServiceStarted", "ServiceStopped", "SnapshotPartWritten", "AgendaItemRequested",
                   "ContractChecked", "AgendaItemCompleted"}


def sections(text):
    out = {}
    for m in re.finditer(r"^## 9\.\d+ ([a-z-]+) \([A-Z]+\)\s*$(.*?)(?=^## |\Z)", text, re.M | re.S):
        out[m.group(1)] = m.group(2)
    return out


def _list(body, label):
    m = re.search(r"^\*\*" + label + r"\.\*\* (.*)$", body, re.M)
    if not m:
        return None, ""
    return set(re.findall(r"`([A-Z][A-Za-z]+)`", m.group(1))), m.group(1).rstrip()


def _subscribers(t):
    s = R[t]["subs"]
    return set(ALL) if s == "every service" else set(s) | {"audit-service"}


def _routable(t, svc):
    """Whether the registry's routing rule for t can deliver it to svc (chapter 8, section 8.2.2)."""
    route = R[t]["route"]
    if not route:
        return False
    if any(name in route for name in ALL):
        if svc in route:
            return True
    if "proposer" in route:
        return any(svc in r["prod"] and r["cat"] == "proposal" for r in R.values())
    if "requester" in route:
        return any(svc in r["prod"] and n.endswith("Requested") for n, r in R.items())
    # owner_service, owner of the element, owners..., applies_to, producer: the target is
    # named in the event itself, so any service can be one.
    return not any(name in route for name in ALL)


def findings(text):
    out = []
    secs = sections(text)
    for svc in SERVICES:
        if svc not in secs:
            out.append(f"{svc}: no section")
    for svc, body in secs.items():
        prod, prod_text = _list(body, "Produces")
        cons, cons_text = _list(body, "Consumes")
        for label, names, raw in (("Produces", prod, prod_text), ("Consumes", cons, cons_text)):
            if names is None:
                out.append(f"{svc}: no {label} list")
                continue
            if raw.endswith(","):
                out.append(f"{svc}: {label} list ends with a comma")
            for t in sorted(names - set(R)):
                out.append(f"{svc}: {label} names {t}, which is not a registered event type")
        if prod is None or cons is None:
            continue
        prod &= set(R)
        cons &= set(R)
        for t in sorted(prod):
            if R[t]["prod"] != ["any"] and svc not in R[t]["prod"]:
                out.append(f"{svc}: produces {t}, but the registry's producers are {R[t]['prod']}")
        registry_prod = {t for t in R if svc in R[t]["prod"]} - COMMON_PRODUCED
        for t in sorted(registry_prod - prod):
            out.append(f"{svc}: the registry lists it as a producer of {t}, which its Produces list omits")
        if svc == "audit-service":
            continue
        subscribed = {t for t in R if svc in _subscribers(t)}
        for t in sorted(subscribed - cons):
            out.append(f"{svc}: has a default subscription to {t}, which its Consumes list omits")
        for t in sorted(cons - subscribed):
            if not _routable(t, svc):
                out.append(f"{svc}: consumes {t}, which has no default subscription for it and no routing rule "
                           f"that can deliver it there (route: {R[t]['route'] or 'none'})")
    return out


def main():
    path = os.path.join(ROOT, "docs", "05-interfaces", "09-service-contracts.md")
    f = findings(io.open(path, encoding="utf-8").read())
    print(f"{len(SERVICES)} services checked against {len(R)} event types")
    if f:
        print("\n".join(f))
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
