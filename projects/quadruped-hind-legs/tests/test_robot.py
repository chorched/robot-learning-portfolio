import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_tests import PUSH_SEED, WALK_SEED, push_trial, walk_trial  # noqa: E402
from sim import TORQUE_LIMIT, Robot, WalkingPolicy, motor_clip  # noqa: E402


def test_motor_gives_less_torque_when_fast():
    assert motor_clip(np.array([500.0]), np.array([0.0]))[0] == TORQUE_LIMIT
    assert motor_clip(np.array([500.0]), np.array([6.0]))[0] < TORQUE_LIMIT


def test_falls_without_a_policy():
    robot = Robot()
    robot.reset_upright(np.random.default_rng(0))
    for _ in range(300):
        robot.step(np.zeros(12))
        if robot.fallen():
            return
    raise AssertionError("still up")


def test_rule_only_changes_the_front_legs():
    obs = np.random.default_rng(0).normal(0, 0.1, 48)
    obs[6:9], obs[36:48] = [-1, 0, 0], 0
    with_rule, alone = WalkingPolicy(), WalkingPolicy(front_rule=False)
    with_rule.left, with_rule.swing = 0, 0.0
    a, b = with_rule(obs), alone(obs)
    hind = [1, 3, 5, 7, 9, 11]
    np.testing.assert_allclose(a[hind], b[hind])
    assert np.abs(a - b).max() > 1e-3


def test_walks_and_survives_a_push():
    assert walk_trial((WALK_SEED, 1, True, 0.3, 0.6))["success"]
    r = push_trial((PUSH_SEED + 8, 1, True))
    assert 1 <= r["push"] <= 2 and r["success"]
