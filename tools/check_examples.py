"""Run the PatLang example programs and check them against the documentation.

examples/manifest.json lists every program in examples/. For each entry of
kind "check" (and "slow" with --slow) the program is run with PatLang's v2
interpreter, and each output block that the documentation shows for it
("expected", copied from the doc lines named in "doc_output_lines") must
appear in the program's output, in order and as consecutive lines. Lines named
in "variable" (timings, counts that depend on the machine) are matched by a
regular expression instead. "exit" gives the exit code the program must end
with, where it is not 0 (some examples stop on purpose to show a contract or a
depth limit).

Entries of kind "library" are included by other examples and not run;
"benchmark" entries are run only with --bench, and their timings are printed,
not checked. The output blocks are also compared with the docs, so an example
whose doc changed is reported.

Usage (from the repository root):
    python tools/check_examples.py [--slow] [--bench] [name ...]
    python tools/check_examples.py --refresh   # recopy every "expected" block from the docs

After a doc's output block is deliberately changed, --refresh updates the
manifest, and the next run checks the program against the new block.

PATLANG_ROOT names the PatLang checkout (default D:/PatLang). Each program is
run in a temporary copy of its directory, with include paths under D:/PatLang
rewritten to PATLANG_ROOT, so files it writes do not land in the repository.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(ROOT, "examples")
PATLANG = os.environ.get("PATLANG_ROOT", "D:/PatLang").replace("\\", "/").rstrip("/")
INTERP = os.path.join(PATLANG, "self_hosting", "build", "v2_interp.exe")


def doc_block(doc, line):
    s = io.open(os.path.join(ROOT, doc), encoding="utf-8").read()
    for m in re.finditer(r"^```(\w*)\n(.*?)^```", s, re.S | re.M):
        if s[:m.start()].count("\n") + 1 == line:
            return [l.rstrip() for l in m.group(2).strip("\n").split("\n")]
    return None


def matches(block, out, start, variable):
    """Index after the first occurrence of block in out at or after start, or -1."""
    n = len(block)
    for i in range(start, len(out) - n + 1):
        ok = True
        for j in range(n):
            pat = variable.get(str(j))
            if pat is not None:
                if not re.fullmatch(pat, out[i + j]):
                    ok = False
                    break
            elif out[i + j] != block[j]:
                ok = False
                break
        if ok:
            return i + n
    return -1


def run(entry, workdir):
    src_dir = os.path.join(EXAMPLES, os.path.dirname(entry["program"]))
    dst = os.path.join(workdir, os.path.dirname(entry["program"]))
    shutil.copytree(src_dir, dst)
    for f in os.listdir(dst):
        if f.endswith(".patlang"):
            p = os.path.join(dst, f)
            t = io.open(p, encoding="utf-8").read()
            if "D:/PatLang/" in t and PATLANG != "D:/PatLang":
                io.open(p, "w", encoding="utf-8", newline="\n").write(t.replace("D:/PatLang/", PATLANG + "/"))
    t0 = time.time()
    r = subprocess.run([INTERP, os.path.basename(entry["program"])] + entry.get("args", []),
                       cwd=dst, stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace")
    return r.returncode, [l.rstrip() for l in r.stdout.strip("\n").split("\n")], r.stderr, time.time() - t0


def doc_blocks(doc):
    """Every unlabelled fenced block of a doc: {line: [lines]}."""
    s = io.open(os.path.join(ROOT, doc), encoding="utf-8").read()
    res = {}
    for m in re.finditer(r"^```(\w*)\n(.*?)^```", s, re.S | re.M):
        if m.group(1) == "":
            res[s[:m.start()].count("\n") + 1] = [l.rstrip() for l in m.group(2).strip("\n").split("\n")]
    return res


def refresh(manifest, path):
    """Re-anchor each expected block: a block that moved is found again by its
    content; a block whose content changed is replaced by the doc block that the
    program's current output reproduces."""
    changed, problems = 0, []
    for e in manifest:
        lines = e.get("doc_output_lines", [])
        if not lines:
            continue
        blocks = doc_blocks(e["doc"])
        out = None
        for k, ln in enumerate(lines):
            if blocks.get(ln) == e["expected"][k]:
                continue
            same = [l for l, b in blocks.items() if b == e["expected"][k]]
            if same:
                lines[k] = min(same, key=lambda l: abs(l - ln))
            else:
                if out is None:
                    with tempfile.TemporaryDirectory(prefix="dla-ex-") as w:
                        out = run(e, w)[1]
                var = e.get("variable", {}) if k == 0 else {}
                hits = [l for l, b in blocks.items() if matches(b, out, 0, var) >= 0]
                if not hits:
                    problems.append(f"{e['program']}: no block in {e['doc']} matches its output")
                    continue
                lines[k] = min(hits, key=lambda l: abs(l - ln))
                e["expected"][k] = blocks[lines[k]]
            changed += 1
            print(f"refreshed {e['program']}: {e['doc']}:{lines[k]}")
    json.dump(manifest, io.open(path, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    print(f"{changed} blocks refreshed")
    if problems:
        print("\n".join(problems))
        sys.exit(1)

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    slow, bench = "--slow" in sys.argv, "--bench" in sys.argv
    path = os.path.join(EXAMPLES, "manifest.json")
    manifest = json.load(io.open(path, encoding="utf-8"))
    if "--refresh" in sys.argv:
        refresh(manifest, path)
        return
    if not os.path.exists(INTERP):
        sys.exit(f"no interpreter at {INTERP}: set PATLANG_ROOT")
    failures, ran, skipped = [], 0, []
    for e in manifest:
        name = e["program"]
        if args and not any(a in name for a in args):
            continue
        kind = e["kind"]
        if kind == "library" or (kind == "slow" and not slow) or (kind == "benchmark" and not bench):
            if kind != "library":
                skipped.append(name)
            continue
        problems = []
        for k, ln in enumerate(e.get("doc_output_lines", [])):
            if doc_block(e["doc"], ln) != e["expected"][k]:
                problems.append(f"the output block at {e['doc']}:{ln} no longer matches the manifest; "
                                "update the manifest or the doc")
        with tempfile.TemporaryDirectory(prefix="dla-ex-") as w:
            rc, out, err, secs = run(e, w)
        ran += 1
        if kind == "benchmark":
            print(f"BENCH {name} ({secs:.0f} s, exit {rc})")
            print("\n".join("    " + l for l in out))
            continue
        if rc != e.get("exit", 0):
            problems.append(f"exit code {rc}, expected {e.get('exit', 0)}")
        pos = 0
        for k, block in enumerate(e.get("expected", [])):
            var = e.get("variable", {}) if k == 0 else {}
            nxt = matches(block, out, pos, var)
            if nxt < 0:
                problems.append(f"output does not contain the block shown at {e['doc']}:{e['doc_output_lines'][k]}")
            else:
                pos = nxt
        if problems:
            failures.append(name)
            print(f"FAIL {name} ({secs:.1f} s)")
            for p in problems:
                print("    " + p)
            print("    output:\n" + "\n".join("      " + l for l in out[:40]))
            if err.strip():
                print("    stderr:\n" + "\n".join("      " + l for l in err.strip().split("\n")[:10]))
        else:
            print(f"ok   {name} ({secs:.1f} s)")
    print(f"\n{ran} run, {len(failures)} failed" + (f", {len(skipped)} skipped (use --slow / --bench): "
                                                    + ", ".join(skipped) if skipped else ""))
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
