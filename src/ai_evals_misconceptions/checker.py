"""Misconception checker for a fictional evaluation plan.

The checker takes a plan described as a plain dict, flags each known
misconception with evidence taken from the plan itself, and can produce a
corrected plan. Everything is offline, deterministic and fictional.
"""
from __future__ import annotations

from dataclasses import dataclass, field

KNOWN_KEYS = {
    "benchmark_only", "has_own_dataset", "has_monitoring", "collaborators",
    "one_time_setup", "coverage_target", "code_metrics_rejected",
    "judge_for_everything", "focused_judges", "evaluate_every_trace",
    "metric_count", "online_everything", "daily_traffic",
    "evals_vs_ab", "meaningful_threshold",
}
REQUIRED_COLLABORATORS = {"domain_expert", "product", "engineer"}


@dataclass(frozen=True)
class Finding:
    code: str
    misconception: str
    evidence: str
    correction: str
    severity: str = "high"


def validate_plan(plan: dict) -> None:
    """Reject malformed plans instead of silently guessing (bypass guard)."""
    if not isinstance(plan, dict) or not plan:
        raise ValueError("plan must be a non-empty dict")
    unknown = set(plan) - KNOWN_KEYS
    if unknown:
        raise ValueError(f"unknown plan keys: {sorted(unknown)}")
    cov = plan.get("coverage_target")
    if cov is not None and not (0.0 <= float(cov) <= 1.0):
        raise ValueError("coverage_target must be between 0 and 1")
    mc = plan.get("metric_count")
    if mc is not None and (not isinstance(mc, int) or mc < 0):
        raise ValueError("metric_count must be a non-negative int")
    traffic = plan.get("daily_traffic")
    if traffic is not None and traffic < 0:
        raise ValueError("daily_traffic must be non-negative")


def check_plan(plan: dict) -> list[Finding]:
    """Flag every misconception present in *plan*, with evidence."""
    validate_plan(plan)
    findings: list[Finding] = []

    if plan.get("benchmark_only") or not (
        plan.get("has_own_dataset") and plan.get("has_monitoring")
    ):
        findings.append(Finding(
            "BENCHMARK_ONLY",
            "Public benchmarks predict product success",
            f"benchmark_only={plan.get('benchmark_only')}, "
            f"has_own_dataset={plan.get('has_own_dataset')}, "
            f"has_monitoring={plan.get('has_monitoring')}",
            "Use benchmarks only as a guiding path / filter. Decide with "
            "your own datasets and production monitoring, shaped by your "
            "business context.",
        ))

    collaborators = set(plan.get("collaborators") or [])
    missing = REQUIRED_COLLABORATORS - collaborators
    if missing:
        findings.append(Finding(
            "SINGLE_PROFILE",
            "One job profile can write all the evals",
            f"collaborators={sorted(collaborators)}, missing={sorted(missing)}",
            "Write evals as a collaboration: domain experts supply right "
            "context and artifacts, product defines success, engineers "
            "build the harness.",
        ))

    if plan.get("one_time_setup"):
        findings.append(Finding(
            "ONE_TIME_SETUP",
            "Evaluation is a one-time setup",
            "one_time_setup=True",
            "Plan for evolution: user behaviour, model launches and new "
            "use cases keep changing what 'good' means.",
        ))

    cov = plan.get("coverage_target")
    if cov is not None and cov >= 0.98:
        findings.append(Finding(
            "COVERAGE_99",
            "Evals need 98-99% coverage like unit tests",
            f"coverage_target={cov:.0%}",
            "Set a meaningful threshold on the cases that matter, launch, "
            "and iterate fast with real users; that teaches more than "
            "chasing near-total coverage up front.",
        ))

    if plan.get("code_metrics_rejected"):
        findings.append(Finding(
            "CODE_METRICS_DISMISSED",
            "Simple code metrics are not sophisticated enough",
            "code_metrics_rejected=True",
            "Explore simple code metrics first; they often give real, "
            "cheap, explainable signal before any judge is needed.",
        ))

    if plan.get("judge_for_everything") or not plan.get("focused_judges"):
        findings.append(Finding(
            "JUDGE_FOR_EVERYTHING",
            "One LLM judge should evaluate everything",
            f"judge_for_everything={plan.get('judge_for_everything')}, "
            f"focused_judges={plan.get('focused_judges')}",
            "Invest human effort only where you are confident it matters. "
            "Use focused judges per aspect, take the middle ground, then "
            "learn from production.",
        ))

    if plan.get("evaluate_every_trace"):
        findings.append(Finding(
            "EVERY_TRACE",
            "Every production trace must be evaluated",
            "evaluate_every_trace=True",
            "That is control-freak evaluation. Use behaviour metrics plus "
            "log filtering to surface the right conversations.",
        ))

    mc = plan.get("metric_count")
    if mc is not None and mc > 12:
        findings.append(Finding(
            "TOO_MANY_METRICS",
            "Dozens of metrics are needed from the start",
            f"metric_count={mc}",
            "Start with 5-6 user and conversation behaviour metrics; add "
            "more only through issue discovery.",
        ))

    if plan.get("online_everything") and (plan.get("daily_traffic") or 0) >= 1000:
        findings.append(Finding(
            "ONLINE_EVERYTHING",
            "Online evaluation of everything is always better",
            f"online_everything=True, daily_traffic={plan.get('daily_traffic')}",
            "Online judging works at low traffic; a popular app must cut "
            "down. Build incrementally so you know what to cut.",
        ))

    if plan.get("evals_vs_ab") in {"evals_only", "ab_only", "either_or"}:
        findings.append(Finding(
            "FALSE_DICHOTOMY",
            "Choose evals OR A/B testing",
            f"evals_vs_ab={plan.get('evals_vs_ab')}",
            "Combine them: evals cover known patterns before and in "
            "production; A/B testing serves variants to user groups and "
            "reads upvotes, regeneration, usage and stop-using signals "
            "that no dataset can test.",
        ))
    return findings


def corrected_plan(plan: dict) -> dict:
    """Return a corrected copy of *plan* that passes the checker."""
    validate_plan(plan)
    fixed = dict(plan)
    fixed.update({
        "benchmark_only": False,
        "has_own_dataset": True,
        "has_monitoring": True,
        "collaborators": sorted(REQUIRED_COLLABORATORS),
        "one_time_setup": False,
        "coverage_target": 0.80,
        "meaningful_threshold": "pass the critical-path cases, then iterate with users",
        "code_metrics_rejected": False,
        "judge_for_everything": False,
        "focused_judges": ["groundedness", "tone", "task_completion"],
        "evaluate_every_trace": False,
        "metric_count": 6,
        "online_everything": False,
        "evals_vs_ab": "combined",
    })
    return fixed


# The fictional flawed plan used by the demo, tests and gate.
FICTIONAL_BAD_PLAN = {
    "benchmark_only": True,
    "has_own_dataset": False,
    "has_monitoring": False,
    "collaborators": ["engineer"],
    "one_time_setup": True,
    "coverage_target": 0.99,
    "code_metrics_rejected": True,
    "judge_for_everything": True,
    "focused_judges": [],
    "evaluate_every_trace": True,
    "metric_count": 36,
    "online_everything": True,
    "daily_traffic": 50000,
    "evals_vs_ab": "evals_only",
}
