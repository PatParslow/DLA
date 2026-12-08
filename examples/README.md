# PatLang examples

The PatLang programs whose code and output appear in the documentation, organised by volume:

| Folder | Volume |
|--------|--------|
| `vol03/` | Volume 3, Rationale: opinions, confidence, methods as planner actions, self-prediction, an event-driven projection |
| `vol06/` | Volume 6, PatLang mapping: the language tour of chapter 1, the service skeleton, canonical JSON, the sequencer, opinions and trust, rule stores, investigations, self-predictions and the model broker |
| `vol07/` | Volume 7, Federation and communities: installation seeds, identity records, secret sharing, re-weighing, community detection, concentration monitoring, pseudonyms, collusion |
| `vol09/` | The ADRs: round robin (ADR-005), opinions (ADR-012), gating (ADR-014), identifiers (ADR-015), exact rationals (ADR-018) |

Some files in `vol06/` are libraries that other examples include: `cj.patlang` (canonical JSON), `sl.patlang` (subjective logic), `svc.patlang` (the service skeleton), `seq.patlang` (the sequencer) and `stores.patlang` (rule stores).

## Checking them

```
python tools/check_examples.py            # every example except the slow one and the benchmarks
python tools/check_examples.py --slow     # adds ch4_decay.patlang (about 30 s)
python tools/check_examples.py --bench    # also runs seq_bench.patlang and bench_rules.patlang, printing timings
python tools/check_examples.py seq_demo   # only examples whose path contains "seq_demo"
```

`manifest.json` records, for each program, the doc section it belongs to and the output blocks that section shows. The checker runs the program with PatLang's v2 interpreter in a temporary copy of its folder, then requires each documented block to appear in the output, in order and as consecutive lines. Lines that depend on the machine, such as timings and the number of time slices, are matched by a pattern. It also requires the documented exit code: three examples stop on purpose, to show a syntax error (exit code 1), a contract failure (3) and the rule-depth limit (89). It reports an example whose documented output block has changed since the manifest was made.

The programs include PatLang's libraries by absolute path, as `include "D:/PatLang/..."`, as the docs show them. Set `PATLANG_ROOT` to run them against a checkout elsewhere; the checker rewrites the paths in its temporary copy.

`broker.patlang` runs in replay mode. It reads the recorded model output in `model-call-completed.json` and never calls a model. `broker.patlang live` calls a local Ollama server with the model named in the contract and records a new `model-call-completed.json`. That output differs from run to run, so the checker does not run it.
