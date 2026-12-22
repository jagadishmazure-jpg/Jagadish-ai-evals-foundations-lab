# AI Evals Foundations Lab

By Aventure Cloud

## Recruiter summary

Executable vocabulary for AI evaluation: expectation table, metric, rubric, and benchmark objects, deterministic rubric scoring of canned support replies, and a simulated phrasing-sensitivity demo. Offline, deterministic, standard library only, fictional data. 16 tests.

## Architecture

```mermaid
flowchart LR
  Expectation[User input | Expected behaviour | System expectation] --> Benchmark[Benchmark: metrics + rubrics + cases]
  Benchmark --> Score[Deterministic rubric scoring]
  Score --> Gate[Eval gate PASS/FAIL]
```

## How it works

Core logic lives in `src/` as small dataclasses and pure functions. `demo.py` prints a worked example; `eval_gate.py` checks real behaviour including reject and bypass cases and exits non-zero on failure. Knowledge notes are in `knowledge/`.

## Real run output

`python3 demo.py`:

```text
Expectation table (user input | expected behaviour | system expectation)
- Where is my order? | Give tracking status | Answer from order data, offer tracking link
- I want a refund | Start refund flow | Ask for order number, state next step, stay polite
- Speak to a human | Escalate | Hand off with summary, do not argue

Benchmark: northharvest-support-v1  metrics=['helpfulness', 'correctness', 'tone']  cases=3
- case-01: PASS  (helpfulness=1.0, correctness=1.0, tone=1.0)
- case-02: FAIL  (helpfulness=0.5, correctness=0.0, tone=0.0)
- case-03: PASS  (helpfulness=1.0, correctness=1.0, tone=1.0)
Pass rate: 2/3 = 0.667

Same intent, different phrasing (simulated probabilistic behaviour):
- 'Please help me get a refund' -> 'I can help with your refund. Next step: share your order number and I will start it today.'  helpfulness=1.0 passed=True
- 'refund now' -> 'Refunds are handled somewhere else. Check the website.'  helpfulness=0.5 passed=False
```

`python3 eval_gate.py`:

```text
PASS: benchmark validates and runs
PASS: good canned response passes all rubrics
PASS: weak canned response fails (reject case)
PASS: forbidden phrase blocks pass even with keywords (bypass rejected)
PASS: empty rubric rejected
PASS: empty metric name rejected
PASS: expectation rows complete
PASS: phrasing variants give different outcomes
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q   # with PYTHONPATH=src, or uv run --with pytest python -m pytest -q
```

## Honest limits

Fictional, offline, shown-not-run against any live system. Canned responses stand in for model calls; rubric scoring here is simple phrase matching, a deterministic stand-in for human or judge-based scoring. Nothing is deployed.
