"""AI evals misconceptions lab (offline, fictional data)."""
from .ab_test import VariantSignals, compare_variants
from .checker import FICTIONAL_BAD_PLAN, Finding, check_plan, corrected_plan

__all__ = [
    "FICTIONAL_BAD_PLAN", "Finding", "VariantSignals",
    "check_plan", "compare_variants", "corrected_plan",
]
