"""Regenerate or check the traceability matrix of Volume 1.

The matrix (docs/01-requirements/traceability.md) is derived from the metadata
lines of every requirement in docs/01-requirements/0[2-9]-*.md: Priority, Phase,
Verification, Gate, Sources, Interfaces and Scenarios. This script rebuilds the
forward matrix (section T.3, Table T.1) and the reverse-coverage tables
(section T.4, Tables T.2 to T.7) and puts them in place. The prose sections
(T.1, T.2, T.5) are left as they are; `stats` prints the figures T.5 quotes, so
they can be checked by hand.

Usage (from the repository root):
    python tools/traceability.py --check   # exit 1 if the matrix is out of date
    python tools/traceability.py --write   # rewrite the generated sections
    python tools/traceability.py stats     # counts and coverage gaps
"""
import collections
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ_DIR = os.path.join(ROOT, "docs", "01-requirements")
MATRIX = os.path.join(REQ_DIR, "traceability.md")
ADR_DIR = os.path.join(ROOT, "docs", "09-adr")

AREAS = ["EPI", "TRU", "GOL", "DIS", "REF", "IDN", "COM", "FED",
         "EVT", "DEP", "AUD", "LMI", "INT", "PRV", "SAF", "PER", "VAL"]

# Short names used in Table T.2. A new ADR needs an entry here.
ADR_LABELS = {
    1: "Model maintenance", 2: "Claims, not facts", 3: "Faceted contextual trust",
    4: "Event-sourced log", 5: "Single sequencer", 6: "Explicit gaps",
    7: "Discovery and methods", 8: "Inferred communities", 9: "LMs at the boundary",
    10: "Local-first escalation", 11: "PatLang", 12: "Subjective logic",
    13: "Weak-AI discipline", 14: "Trust-gated learning", 15: "Deterministic identifiers",
    16: "Single node first", 17: "Open learner models", 18: "Exact rationals",
    19: "Declared incoming listeners", 20: "Synced commits", 21: "Domain-scoped integrity",
    22: "Crypto-shredding transition",
}
N_PRINCIPLES = 11
N_ANTIPATTERNS = 14
N_SCENARIOS = 7


def read(path):
    return io.open(path, encoding="utf-8").read()


def requirements():
    reqs = []
    for f in sorted(glob.glob(os.path.join(REQ_DIR, "0[2-9]-*.md"))):
        parts = re.split(r"^### (DLA-[A-Z]{3}-\d{3}): (.*)$", read(f), flags=re.M)
        for i in range(1, len(parts), 3):
            rid, title, body = parts[i], parts[i + 1], parts[i + 2]

            def field(k):
                m = re.search(r"\*\*" + k + r":\*\* ([^*\n]*?)(?:\.\s*\*\*|\.\s*$)", body, re.M)
                return m.group(1) if m else ""
            src = (re.search(r"\*\*Sources:\*\* (.*?)\*\*Interfaces", body, re.S) or [None, ""])[1]
            intf = (re.search(r"\*\*Interfaces:\*\* (.*?)\*\*Scenarios", body, re.S) or [None, ""])[1]
            scn = (re.search(r"\*\*Scenarios:\*\* (.*?)\.?\s*$", body, re.M) or [None, ""])[1]
            ont = re.findall(r"Ontology ([\d., ]+?)(?:;|$|\))", src)
            add = re.findall(r"ADD ([\d., ()A-Za-z0-9]+?)(?:;|$)", src)
            reqs.append(dict(
                id=rid, title=title.strip(), pri=field("Priority"), ph=field("Phase"),
                ver=field("Verification"), gate=field("Gate"),
                ont=", ".join(o.strip(" ,.") for o in ont) or "—",
                add=", ".join(a.strip(" ,.") for a in add) or "—",
                aps=sorted(set(re.findall(r"\bAP\d+\b", src)), key=lambda x: int(x[2:])),
                adrs=sorted(set(re.findall(r"ADR-\d{3}", src))),
                antis=sorted(set(re.findall(r"ANTI-\d\d", src))),
                intf=intf.strip().rstrip(".").replace("\n", " "),
                scn=sorted(set(re.findall(r"SCN-\d\d", scn))),
                gates=re.findall(r"P\d-AC\d", field("Gate")),
                must="Must" in field("Priority"),
                nscen=len(re.findall(r"^\s*Scenario:", body, re.M))))
    return reqs


def gate_labels(matrix_text):
    """Exit-gate labels in the order of section T.2's table."""
    t2 = matrix_text.split("## T.2", 1)[1].split("## T.3", 1)[0]
    return re.findall(r"^\| (P\d-AC\d+) \|", t2, re.M)


def roadmap_labels():
    """Exit-gate labels as ADD chapter 13 writes them on its acceptance criteria."""
    text = read(os.path.join(ROOT, "docs", "02-architecture", "13-roadmap.md"))
    return re.findall(r"^- \*\*(P\d-AC\d+)\.\*\*", text, re.M)


def adr_numbers():
    nums = sorted(int(m) for m in re.findall(r"ADR-(\d{3})-", " ".join(os.listdir(ADR_DIR))))
    missing = [n for n in nums if n not in ADR_LABELS]
    if missing:
        sys.exit(f"ADR_LABELS has no short name for ADR {missing}; add one")
    return nums


def forward(reqs):
    out, cur = [], None
    for r in reqs:
        a = r["id"][4:7]
        if a != cur:
            cur = a
            out += ["", f"### {a}", "",
                    "| Requirement | Pri | Phase | Ontology | ADD | Interfaces | Decisions | SCN | Gate |",
                    "|---|---|---|---|---|---|---|---|---|"]
        dec = ", ".join(r["aps"] + r["adrs"] + r["antis"]) or "—"
        out.append(f"| {r['id']} {r['title']} | {r['pri'][:1]} | {r['ph']} | {r['ont']} | {r['add']} | "
                   f"{r['intf'] or '—'} | {dec} | {', '.join(r['scn']) or '—'} | {', '.join(r['gates']) or '—'} |")
    return "\n".join(out).strip("\n")


def reverse(reqs, gates):
    out = []

    def tab(title, key, items, labels=None):
        out.extend(["", f"**{title}.**", "", "| Item | Requirements | Count |", "|---|---|---|"])
        for i in items:
            ids = [r["id"] for r in reqs if i in r[key]]
            lab = (labels or {}).get(i, "")
            out.append(f"| {i}{(' ' + lab) if lab else ''} | {', '.join(x[4:] for x in ids) or '**none**'} | {len(ids)} |")
    adrs = adr_numbers()
    tab("Table T.2: Coverage of decision records", "adrs", [f"ADR-{i:03d}" for i in adrs],
        {f"ADR-{k:03d}": f"({v})" for k, v in ADR_LABELS.items()})
    tab("Table T.3: Coverage of architectural principles", "aps", [f"AP{i}" for i in range(1, N_PRINCIPLES + 1)])
    tab("Table T.4: Coverage of anti-patterns", "antis", [f"ANTI-{i:02d}" for i in range(1, N_ANTIPATTERNS + 1)])
    tab("Table T.5: Coverage of scenarios", "scn", [f"SCN-{i:02d}" for i in range(1, N_SCENARIOS + 1)])
    tab("Table T.6: Coverage of exit-gate criteria", "gates", gates)
    out.extend(["", "**Table T.7: Requirements by area, priority and phase.**", "",
                "| Area | Must | Should | Could | Total | Scenarios | Phases |", "|---|---|---|---|---|---|---|"])
    for a in AREAS:
        rs = [r for r in reqs if r["id"][4:7] == a]
        c = collections.Counter(r["pri"] for r in rs)
        ph = ", ".join(f"{p} {n}" for p, n in sorted(collections.Counter(r["ph"] for r in rs).items()))
        out.append(f"| {a} | {c['Must']} | {c['Should']} | {c['Could']} | {len(rs)} | {sum(r['nscen'] for r in rs)} | {ph} |")
    out.append(f"| **All** | {sum(r['pri'] == 'Must' for r in reqs)} | {sum(r['pri'] == 'Should' for r in reqs)} | "
               f"{sum(r['pri'] == 'Could' for r in reqs)} | {len(reqs)} | {sum(r['nscen'] for r in reqs)} | |")
    return "\n".join(out).strip("\n")


def rebuild(text, reqs):
    gates = gate_labels(text)
    t1 = "**Table T.1: Requirements traced to their sources, interfaces, decisions, scenarios and gates.**\n\n"
    head, rest = text.split(t1, 1)
    _, rest = rest.split("\n## T.4", 1)
    t4_intro, rest = rest.split("\n**Table T.2:", 1)
    _, tail = rest.split("\n## T.5", 1)
    return (head + t1 + forward(reqs) + "\n\n## T.4" + t4_intro.rstrip("\n") + "\n\n"
            + reverse(reqs, gates) + "\n\n## T.5" + tail)


def stats(reqs, text):
    gates = gate_labels(text)
    print("requirements", len(reqs), dict(collections.Counter(r["id"][4:7] for r in reqs)))
    print("priority", dict(collections.Counter(r["pri"] for r in reqs)))
    print("scenarios", sum(r["nscen"] for r in reqs))
    print("Must requirements without a scenario", [r["id"] for r in reqs if r["must"] and r["nscen"] == 0])
    print("requirements missing priority, phase or verification",
          [r["id"] for r in reqs if not (r["pri"] and r["ph"] and r["ver"])])
    items = ([("adrs", f"ADR-{i:03d}") for i in adr_numbers()]
             + [("aps", f"AP{i}") for i in range(1, N_PRINCIPLES + 1)]
             + [("antis", f"ANTI-{i:02d}") for i in range(1, N_ANTIPATTERNS + 1)]
             + [("scn", f"SCN-{i:02d}") for i in range(1, N_SCENARIOS + 1)]
             + [("gates", g) for g in gates])
    print("items cited by no requirement", [i for k, i in items if not any(i in r[k] for r in reqs)])
    print(f"decision records {len(adr_numbers())}, exit-gate criteria {len(gates)}")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--check"
    reqs = requirements()
    text = read(MATRIX)
    if mode == "stats":
        stats(reqs, text)
        return
    new = rebuild(text, reqs)
    if mode == "--write":
        if new != text:
            io.open(MATRIX, "w", encoding="utf-8", newline="\n").write(new)
            print("traceability.md rewritten")
        else:
            print("traceability.md already up to date")
    elif mode == "--check":
        if roadmap_labels() != gate_labels(text):
            sys.exit("exit-gate labels differ between ADD chapter 13 and section T.2: "
                     f"{roadmap_labels()} vs {gate_labels(text)}")
        if new != text:
            import difflib
            sys.stdout.writelines(difflib.unified_diff(text.splitlines(True), new.splitlines(True),
                                                       "traceability.md", "regenerated", n=0))
            sys.exit("traceability.md is out of date: run tools/traceability.py --write")
        print(f"traceability.md is up to date ({len(reqs)} requirements)")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
