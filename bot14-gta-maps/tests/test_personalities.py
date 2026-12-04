"""Personality registry + picker contract tests."""
from __future__ import annotations

import random
from collections import Counter

import pytest

from src.generator.personalities import CHASE, FACE_TO_FACE, REGISTRY, TROLL, by_name
from src.generator.pick_personality import pick


def test_registry_has_three_presets():
    names = {p.name for p in REGISTRY}
    assert names == {"troll", "face_to_face", "chase"}


def test_weights_sum_to_one():
    total = sum(p.weight for p in REGISTRY)
    assert abs(total - 1.0) < 1e-6, f"weights must sum to 1, got {total}"


def test_by_name_round_trip():
    for p in REGISTRY:
        assert by_name(p.name) is p
    with pytest.raises(KeyError):
        by_name("not_a_preset")


def test_each_preset_has_vehicle_and_prop_pool():
    for p in REGISTRY:
        assert p.vehicle_pool, f"{p.name} has empty vehicle_pool"
        assert p.prop_pool, f"{p.name} has empty prop_pool"
        lo, hi = p.checkpoint_count_range
        assert 1 <= lo <= hi <= 30, f"{p.name} checkpoint range {lo}..{hi}"


def test_personality_distinct_signatures():
    # The whole point is that they generate different maps.
    assert TROLL.path_style == "single"
    assert FACE_TO_FACE.path_style == "parallel"
    assert CHASE.path_style == "hunter_runner"


def test_picker_respects_weights_in_bulk():
    rng = random.Random(0xB018)
    draws = [pick(rng=rng).name for _ in range(2000)]
    counts = Counter(draws)
    # With 2000 draws and seeded rng, each preset should land within 5pp of
    # its weight. If this starts flaking, widen the tolerance rather than
    # dropping the test — the weights are the whole picker spec.
    for p in REGISTRY:
        actual = counts[p.name] / 2000
        assert abs(actual - p.weight) < 0.05, (
            f"{p.name}: expected ~{p.weight}, got {actual:.3f}"
        )


def test_picker_env_force(monkeypatch):
    monkeypatch.setenv("BOT14_FORCE_PERSONALITY", "troll")
    # Picker reads env via shared.config.get which is cached via load_env; the
    # value is read fresh from os.environ each call, so this works.
    for _ in range(20):
        assert pick().name == "troll"
