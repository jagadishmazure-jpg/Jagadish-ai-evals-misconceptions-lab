# AI Evals Misconceptions Lab

By Aventure Cloud

A misconception checker that takes a fictional evaluation plan — benchmark-only thinking, a 99% coverage target, a judge for everything, evaluating every trace, dozens of metrics, online evaluation of everything, and an evals-versus-A/B either/or choice — and flags each misconception with evidence from the plan and a corrected plan. It also includes an A/B test simulator that compares variant signals (upvotes, regeneration, usage, stop-using) that no dataset can test in advance.

## Architecture

```mermaid
flowchart LR
    P[Fictional eval plan] --> C[Misconception checker]
    C --> F[Findings: evidence + correction]
    C --> R[Corrected plan]
    R --> C
    A[Variant A signals] --> S[A/B simulator]
    B[Variant B signals] --> S
    S --> W[Winner + signal rates]
```

## How it works

- `checker.py` validates a plan dict (unknown keys and impossible values are rejected), then applies ten rules covering foundational, pre-deployment and production misconceptions. Every finding carries the evidence found in the plan and the correction.
- `corrected_plan()` rewrites the plan the simple way: own dataset plus monitoring, domain/product/engineering collaboration, a meaningful threshold instead of 99% coverage, code metrics explored first, focused judges, filtered traces, 6 behaviour metrics, sampled online judging, and evals combined with A/B testing. The corrected plan passes the checker with zero findings.
- `ab_test.py` compares two variants by a transparent composite of upvote rate, sessions per user, regeneration rate and stop rate, and refuses samples too small to learn from.

## Real run output

From `python3 demo.py` (abridged):

```text
Fictional flawed eval plan - misconceptions found:
- [BENCHMARK_ONLY] Public benchmarks predict product success
- [COVERAGE_99] Evals need 98-99% coverage like unit tests
- [JUDGE_FOR_EVERYTHING] One LLM judge should evaluate everything
- [EVERY_TRACE] Every production trace must be evaluated
- [TOO_MANY_METRICS] Dozens of metrics are needed from the start
- [ONLINE_EVERYTHING] Online evaluation of everything is always better
- [FALSE_DICHOTOMY] Choose evals OR A/B testing
Corrected plan findings: 0
A/B tone test winner: warm_tone (scores: {'warm_tone': 0.785, 'formal_tone': 0.405})
```

The full demo prints all ten findings with evidence and corrections. The gate (`python3 eval_gate.py`) checks the bad plan, the corrected plan, malformed-plan rejection, and the A/B winner, ending in `GATE PASS`.

## How to run

```bash
python3 demo.py
python3 eval_gate.py
~/.local/bin/uv run --with pytest python -m pytest -q
```

Standard library only. No network, no live model, no API keys.

## Honest limits

- The plan is a simplified fictional dict, not a real evaluation programme; the checker teaches the misconceptions, it does not audit a real system.
- The A/B composite score is a transparent teaching formula, not a statistical significance test.
- All data is fictional and offline.

Knowledge notes live in [knowledge/](knowledge/README.md).
