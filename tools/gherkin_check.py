"""Check that Volume 1's acceptance scenarios parse in PatLang's Gherkin runner.

Each area of Volume 1 (docs/01-requirements/0[2-9]-*.md) carries its scenarios
in ```gherkin blocks: the first block of an area holds the Feature header and
Background, and the rest are that area's scenarios in order. This script writes
one .feature file per area into a temporary directory, runs them all through
PatLang's runner (self_hosting/lib/gherkin.patlang) with no step definitions,
and checks that:

- the runner reports every scenario the Markdown contains;
- it runs every step the Markdown contains, counting each Background step once
  per scenario (the runner skips a line it does not recognise without an
  error, so a misspelt keyword shows up only as a missing step);
- every step fails only as "undefined step" (nothing fails to parse).

That is the expected state until step definitions exist (phase P0).

Usage (from the repository root):
    python tools/gherkin_check.py [--keep DIR]

PATLANG_ROOT names the PatLang checkout (default D:/PatLang); the interpreter is
$PATLANG_ROOT/self_hosting/build/v2_interp.exe. --keep writes the feature files
to DIR and leaves them there.
"""
import glob
import io
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATLANG = os.environ.get("PATLANG_ROOT", "D:/PatLang").replace("\\", "/")
INTERP = os.path.join(PATLANG, "self_hosting", "build", "v2_interp.exe")




def count_steps(feature_text):
    """Steps the runner should run: each scenario's own steps plus the Background's."""
    background, own, n_scen, section, in_doc = 0, [], 0, None, False
    for line in feature_text.splitlines():
        s = line.strip()
        if s.startswith('"""'):
            in_doc = not in_doc  # a doc string belongs to the step above it
        elif in_doc:
            continue
        elif s.startswith("Background:"):
            section = "bg"
        elif s.startswith("Scenario:"):
            section = "sc"
            n_scen += 1
            own.append(0)
        elif s and not s.startswith(("@", "#", "Feature:")):
            # any other line under a Background or Scenario is meant as a step;
            # one the runner does not recognise is skipped, and the counts differ
            if section == "bg":
                background += 1
            elif section == "sc":
                own[-1] += 1
    return sum(own) + background * n_scen


def extract(outdir):
    files, n_scen = [], 0
    for f in sorted(glob.glob(os.path.join(ROOT, "docs", "01-requirements", "0[2-9]-*.md"))):
        blocks = re.findall(r"```gherkin\n(.*?)```", io.open(f, encoding="utf-8").read(), re.S)
        cur = None
        for b in blocks:
            if b.lstrip().startswith("Feature:"):
                cur = os.path.join(outdir, f"area{len(files) + 1:02d}.feature").replace("\\", "/")
                files.append(cur)
                io.open(cur, "w", encoding="utf-8", newline="\n").write(b + "\n")
            else:
                if cur is None:
                    sys.exit(f"{os.path.basename(f)}: scenarios before any Feature header")
                io.open(cur, "a", encoding="utf-8", newline="\n").write(b + "\n")
            n_scen += len(re.findall(r"^\s*Scenario:", b, re.M))
    n_steps = sum(count_steps(io.open(p, encoding="utf-8").read()) for p in files)
    return files, n_scen, n_steps


def main():
    keep = sys.argv[sys.argv.index("--keep") + 1] if "--keep" in sys.argv else None
    outdir = keep or tempfile.mkdtemp(prefix="dla-features-")
    os.makedirs(outdir, exist_ok=True)
    files, expected, expected_steps = extract(outdir)
    prog = os.path.join(outdir, "run_features.patlang")
    lines = [f'include "{PATLANG}/self_hosting/lib/gherkin.patlang"', "let ctx = ctx_new()"]
    lines += [f'run_feature_file(ctx, "{p}")' for p in files]
    lines.append("ctx_report(ctx)")
    io.open(prog, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    r = subprocess.run([INTERP, prog], stdin=subprocess.DEVNULL, capture_output=True,
                       encoding="utf-8", errors="replace")
    out = r.stdout + r.stderr
    run_scen = len(re.findall(r"^\s*Scenario:", out, re.M))
    undefined = len(re.findall(r"undefined step", out))
    m = re.search(r"tests: (\d+) passed, (\d+) failed", out)
    passed, failed = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    print(f"{len(files)} feature files, {expected} scenarios in the Markdown, {run_scen} reported by the runner")
    print(f"{expected_steps} steps in the Markdown (Background steps counted once per scenario); "
          f"runner: {passed} passed, {failed} failed, {undefined} of the failures 'undefined step'")
    problems = []
    if m is None:
        problems.append("the runner printed no summary line")
    if run_scen != expected:
        problems.append(f"the runner reported {run_scen} scenarios, expected {expected}")
    if failed is not None and passed is not None and passed + failed != expected_steps:
        problems.append(f"the runner ran {passed + failed} steps, expected {expected_steps}: "
                        "a line it did not recognise was skipped")
    if failed is not None and failed != undefined:
        problems.append(f"{failed - undefined} steps failed for a reason other than 'undefined step'")
    if passed:
        problems.append(f"{passed} steps passed: step definitions exist, so update this check")
    if problems:
        print("\n".join("PROBLEM: " + p for p in problems))
        print(out[-3000:])
        sys.exit(1)
    print("OK: every scenario parses; every step is undefined, as expected before step definitions exist")


if __name__ == "__main__":
    main()
