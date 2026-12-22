"""Demo: flag a fictional flawed eval plan, correct it, simulate an A/B test."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from ai_evals_misconceptions import (  # noqa: E402
    FICTIONAL_BAD_PLAN, VariantSignals, check_plan, compare_variants,
    corrected_plan,
)


def main() -> int:
    print("Fictional flawed eval plan - misconceptions found:")
    for finding in check_plan(FICTIONAL_BAD_PLAN):
        print(f"- [{finding.code}] {finding.misconception}")
        print(f"  evidence: {finding.evidence}")
        print(f"  correction: {finding.correction}")
    fixed = corrected_plan(FICTIONAL_BAD_PLAN)
    print(f"\nCorrected plan findings: {len(check_plan(fixed))}")
    print(f"Corrected metrics: {fixed['metric_count']}, "
          f"focused judges: {', '.join(fixed['focused_judges'])}, "
          f"evals_vs_ab: {fixed['evals_vs_ab']}")
    result = compare_variants(
        VariantSignals("warm_tone", users=1000, upvotes=420, regenerations=60,
                       sessions=1700, stopped_using=30),
        VariantSignals("formal_tone", users=1000, upvotes=260, regenerations=180,
                       sessions=1300, stopped_using=90),
    )
    print(f"\nA/B tone test winner: {result['winner']} "
          f"(scores: {result['scores']})")
    print("Signals come from user groups; no dataset can test them in advance.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
