"""A/B test simulator: variant signals that no dataset can test.

Upvotes, regeneration, usage depth and stop-using behaviour only appear
when real user groups are served different variants. This module compares
two fictional variants deterministically and refuses tiny samples.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VariantSignals:
    name: str
    users: int
    upvotes: int
    regenerations: int
    sessions: int
    stopped_using: int

    def validate(self) -> None:
        if self.users <= 0:
            raise ValueError("users must be positive")
        for label, value in (
            ("upvotes", self.upvotes), ("regenerations", self.regenerations),
            ("sessions", self.sessions), ("stopped_using", self.stopped_using),
        ):
            if value < 0:
                raise ValueError(f"{label} must be non-negative")
        if self.stopped_using > self.users:
            raise ValueError("stopped_using cannot exceed users")

    @property
    def upvote_rate(self) -> float:
        return self.upvotes / self.users

    @property
    def regeneration_rate(self) -> float:
        return self.regenerations / self.users

    @property
    def sessions_per_user(self) -> float:
        return self.sessions / self.users

    @property
    def stop_rate(self) -> float:
        return self.stopped_using / self.users

    @property
    def composite(self) -> float:
        """Simple transparent score: reward love and usage, punish friction."""
        return round(
            self.upvote_rate
            + 0.25 * self.sessions_per_user
            - 0.5 * self.regeneration_rate
            - self.stop_rate,
            4,
        )


def compare_variants(a: VariantSignals, b: VariantSignals,
                     min_users: int = 200) -> dict:
    """Compare two variants; reject samples too small to learn from."""
    a.validate(); b.validate()
    if a.users < min_users or b.users < min_users:
        raise ValueError(
            f"each variant needs at least {min_users} users to compare")
    if a.name == b.name:
        raise ValueError("variants must have different names")
    winner = a if a.composite > b.composite else b
    if a.composite == b.composite:
        winner_name = "tie"
    else:
        winner_name = winner.name
    return {
        "winner": winner_name,
        "scores": {a.name: a.composite, b.name: b.composite},
        "signals": {
            v.name: {
                "upvote_rate": round(v.upvote_rate, 4),
                "regeneration_rate": round(v.regeneration_rate, 4),
                "sessions_per_user": round(v.sessions_per_user, 4),
                "stop_rate": round(v.stop_rate, 4),
            } for v in (a, b)
        },
        "note": "Signals observed from user groups; not dataset-testable.",
    }
