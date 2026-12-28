"""The two scored tests of the README, on the CPU.

python run_tests.py walk            stand up from four feet and walk, 128 trials
python run_tests.py push            pushes of 1-2 m/s, 1036 trials among 2048 pushes of 0-2 m/s
python run_tests.py push --n 100    a quick look

Every random number of a trial comes from its seed, so the same trial can be repeated.
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from sim import CONTROL_DT, Robot, WalkingPolicy

WALK_SEED, PUSH_SEED = 50_000_001, 43_000_000  # used once, for the scored tests


def walk_trial(job):
    """10 s from four feet. Success: no fall, and upright without a break in the last 5 s."""
    seed, policy_seed, rule, speed, friction = job
    rng, robot, policy = np.random.default_rng(seed), Robot(friction), WalkingPolicy(policy_seed, rule)
    robot.reset_four_feet(rng)
    up, v = [], []
    for _ in range(499):
        robot.step(policy(robot.observe(speed, rng)))
        up.append(robot.upright())
        v.append(robot.forward_speed())
        if robot.fallen():
            return {"seed": seed, "success": False, "speed": None}
    ok = bool(all(up[250:]))
    return {"seed": seed, "success": ok, "speed": float(np.mean(v[250:])) if ok else None}


def push_trial(job):
    """Walks at -0.3 to 0.3 m/s, is pushed after 5-6 s. Success: 8 s on the hind feet only, without a fall."""
    seed, policy_seed, rule = job
    rng, robot, policy = np.random.default_rng(seed), Robot(), WalkingPolicy(policy_seed, rule)
    robot.reset_upright(rng)
    speed, at = rng.uniform(-0.3, 0.3), int(rng.integers(250, 300))
    push, direction = rng.uniform(0, 2), rng.uniform(-np.pi, np.pi)
    touched = False
    out = {"seed": seed, "push": push, "direction": direction}
    for t in range(at + round(8 / CONTROL_DT)):
        if t == at:
            robot.push(push, direction)
        robot.step(policy(robot.observe(speed, rng)))
        touched |= t >= at and robot.ground_contact()[0]
        if robot.fallen():
            return out | {"success": False}
    return out | {"success": not touched}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("test", choices=("walk", "push"))
    ap.add_argument("--n", type=int, help="number of trials (128 for walk, 2048 for push)")
    ap.add_argument("--policy", type=int, default=1, choices=(1, 2), help="training seed")
    ap.add_argument("--no-front-rule", action="store_true", help="the network alone")
    ap.add_argument("--speed", type=float, default=0.3, help="walk: commanded speed [m/s]")
    ap.add_argument("--friction", type=float, default=0.6, help="walk: friction of the floor")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", help="write every trial to this JSON file")
    a = ap.parse_args()
    rule, n = not a.no_front_rule, a.n or {"walk": 128, "push": 2048}[a.test]
    with ProcessPoolExecutor(a.workers) as ex:
        if a.test == "walk":
            R = list(ex.map(walk_trial, [(WALK_SEED + i, a.policy, rule, a.speed, a.friction) for i in range(n)], chunksize=2))
            scored = R
        else:
            R = list(ex.map(push_trial, [(PUSH_SEED + i, a.policy, rule) for i in range(n)], chunksize=2))
            scored = [r for r in R if r["push"] >= 1]
    good = sum(r["success"] for r in scored)
    print(f"{a.test}, training seed {a.policy}: {good}/{len(scored)} = {good / max(len(scored), 1):.1%}")
    if a.test == "walk" and good:
        print(f"mean speed of the successful trials {np.mean([r['speed'] for r in R if r['success']]):.3f} m/s, asked {a.speed} m/s")
    if a.out:
        with open(a.out, "w") as f:
            json.dump({"options": vars(a), "trials": R}, f, indent=1)
