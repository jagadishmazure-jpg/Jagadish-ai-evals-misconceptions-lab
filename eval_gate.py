"""Gate: the checker must flag the bad plan, pass the corrected plan,
reject malformed plans (bypass cases), and pick the right A/B winner."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from ai_evals_misconceptions import (  # noqa: E402
    FICTIONAL_BAD_PLAN, VariantSignals, check_plan, compare_variants,
    corrected_plan,
)


def expect_reject(label, fn):
    try:
        fn()
    except ValueError:
        print(f"PASS reject: {label}")
        return True
    print(f"FAIL reject: {label} was accepted")
    return False


def main() -> int:
    ok = True
    findings = check_plan(FICTIONAL_BAD_PLAN)
    codes = {f.code for f in findings}
    expected = {"BENCHMARK_ONLY", "COVERAGE_99", "JUDGE_FOR_EVERYTHING",
                "EVERY_TRACE", "TOO_MANY_METRICS", "ONLINE_EVERYTHING",
                "FALSE_DICHOTOMY"}
    if expected <= codes and len(findings) == 10:
        print(f"PASS bad plan flagged: {len(findings)} misconceptions")
    else:
        print(f"FAIL bad plan flagged: {sorted(codes)}"); ok = False

    if check_plan(corrected_plan(FICTIONAL_BAD_PLAN)) == []:
        print("PASS corrected plan has zero findings")
    else:
        print("FAIL corrected plan still flagged"); ok = False

    ok &= expect_reject("empty plan", lambda: check_plan({}))
    ok &= expect_reject("unknown key", lambda: check_plan({"sneaky": 1}))
    ok &= expect_reject("coverage above 1",
                        lambda: check_plan({"coverage_target": 1.5}))
    ok &= expect_reject(
        "tiny A/B sample",
        lambda: compare_variants(
            VariantSignals("a", 10, 5, 1, 12, 0),
            VariantSignals("b", 1000, 300, 100, 1500, 50)))

    result = compare_variants(
        VariantSignals("warm_tone", 1000, 420, 60, 1700, 30),
        VariantSignals("formal_tone", 1000, 260, 180, 1300, 90))
    if result["winner"] == "warm_tone":
        print("PASS A/B winner is warm_tone")
    else:
        print(f"FAIL A/B winner is {result['winner']}"); ok = False

    print("GATE PASS" if ok else "GATE FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
