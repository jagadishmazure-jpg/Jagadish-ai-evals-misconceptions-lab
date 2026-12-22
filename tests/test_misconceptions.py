import copy
import pytest

from ai_evals_misconceptions import (
    FICTIONAL_BAD_PLAN, VariantSignals, check_plan, compare_variants,
    corrected_plan,
)
from ai_evals_misconceptions.checker import validate_plan


def codes(plan):
    return [f.code for f in check_plan(plan)]


def test_bad_plan_flags_every_misconception():
    assert codes(FICTIONAL_BAD_PLAN) == [
        "BENCHMARK_ONLY", "SINGLE_PROFILE", "ONE_TIME_SETUP", "COVERAGE_99",
        "CODE_METRICS_DISMISSED", "JUDGE_FOR_EVERYTHING", "EVERY_TRACE",
        "TOO_MANY_METRICS", "ONLINE_EVERYTHING", "FALSE_DICHOTOMY",
    ]


def test_every_finding_has_evidence_and_correction():
    for finding in check_plan(FICTIONAL_BAD_PLAN):
        assert finding.evidence and finding.correction and finding.misconception


def test_corrected_plan_passes_clean():
    assert check_plan(corrected_plan(FICTIONAL_BAD_PLAN)) == []


def test_corrected_plan_keeps_traffic_but_stops_online_everything():
    fixed = corrected_plan(FICTIONAL_BAD_PLAN)
    assert fixed["daily_traffic"] == 50000
    assert fixed["online_everything"] is False
    assert fixed["metric_count"] == 6
    assert fixed["evals_vs_ab"] == "combined"


def test_benchmark_filter_with_own_dataset_is_fine():
    plan = corrected_plan(FICTIONAL_BAD_PLAN)
    assert "BENCHMARK_ONLY" not in codes(plan)


def test_missing_monitoring_alone_flags_benchmark_only():
    plan = corrected_plan(FICTIONAL_BAD_PLAN)
    plan["has_monitoring"] = False
    assert "BENCHMARK_ONLY" in codes(plan)


def test_coverage_boundary():
    plan = corrected_plan(FICTIONAL_BAD_PLAN)
    plan["coverage_target"] = 0.98
    assert "COVERAGE_99" in codes(plan)
    plan["coverage_target"] = 0.97
    assert "COVERAGE_99" not in codes(plan)


def test_metric_count_boundary():
    plan = corrected_plan(FICTIONAL_BAD_PLAN)
    plan["metric_count"] = 12
    assert "TOO_MANY_METRICS" not in codes(plan)
    plan["metric_count"] = 13
    assert "TOO_MANY_METRICS" in codes(plan)


def test_online_everything_ok_at_low_traffic():
    plan = corrected_plan(FICTIONAL_BAD_PLAN)
    plan["online_everything"] = True
    plan["daily_traffic"] = 50
    assert "ONLINE_EVERYTHING" not in codes(plan)
    plan["daily_traffic"] = 5000
    assert "ONLINE_EVERYTHING" in codes(plan)


def test_ab_only_is_also_false_dichotomy():
    plan = corrected_plan(FICTIONAL_BAD_PLAN)
    plan["evals_vs_ab"] = "ab_only"
    assert "FALSE_DICHOTOMY" in codes(plan)


def test_full_collaboration_not_flagged():
    plan = corrected_plan(FICTIONAL_BAD_PLAN)
    assert "SINGLE_PROFILE" not in codes(plan)


def test_unknown_keys_rejected():
    with pytest.raises(ValueError):
        validate_plan({"surprise_key": True})


def test_empty_plan_rejected():
    with pytest.raises(ValueError):
        check_plan({})


def test_invalid_coverage_rejected():
    with pytest.raises(ValueError):
        check_plan({"coverage_target": 1.5})


def test_negative_metric_count_rejected():
    with pytest.raises(ValueError):
        check_plan({"metric_count": -3})


def test_original_plan_not_mutated_by_correction():
    original = copy.deepcopy(FICTIONAL_BAD_PLAN)
    corrected_plan(FICTIONAL_BAD_PLAN)
    assert FICTIONAL_BAD_PLAN == original


def _variant(name, **kw):
    base = dict(users=1000, upvotes=300, regenerations=100,
                sessions=1500, stopped_using=50)
    base.update(kw)
    return VariantSignals(name=name, **base)


def test_ab_winner_by_composite():
    result = compare_variants(
        _variant("warm_tone", upvotes=420, regenerations=60, stopped_using=30),
        _variant("formal_tone", upvotes=260, regenerations=180, stopped_using=90),
    )
    assert result["winner"] == "warm_tone"
    assert result["scores"]["warm_tone"] > result["scores"]["formal_tone"]


def test_ab_tie_reported():
    assert compare_variants(_variant("a"), _variant("b"))["winner"] == "tie"


def test_ab_small_sample_rejected():
    with pytest.raises(ValueError):
        compare_variants(_variant("a", users=50), _variant("b"))


def test_ab_invalid_signals_rejected():
    with pytest.raises(ValueError):
        compare_variants(_variant("a", stopped_using=2000), _variant("b"))


def test_ab_signal_rates():
    v = _variant("a")
    assert v.upvote_rate == 0.3
    assert v.sessions_per_user == 1.5
    assert v.stop_rate == 0.05
