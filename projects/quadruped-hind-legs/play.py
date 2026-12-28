"""Watch one push trial in the MuJoCo viewer:  python play.py [--trial 8] [--policy 1]

The robot is drawn with its collision shapes; the meshes are not part of this folder.
"""
import argparse
import time

import mujoco.viewer
import numpy as np

from run_tests import PUSH_SEED
from sim import CONTROL_DT, Robot, WalkingPolicy

ap = argparse.ArgumentParser()
ap.add_argument("--trial", type=int, default=8)
ap.add_argument("--policy", type=int, default=1, choices=(1, 2))
a = ap.parse_args()
rng, robot, policy = np.random.default_rng(PUSH_SEED + a.trial), Robot(), WalkingPolicy(a.policy)
robot.reset_upright(rng)
speed, at = rng.uniform(-0.3, 0.3), int(rng.integers(250, 300))
push, direction = rng.uniform(0, 2), rng.uniform(-np.pi, np.pi)
print(f"push of {push:.2f} m/s after {at * CONTROL_DT:.1f} s")
with mujoco.viewer.launch_passive(robot.model, robot.data) as view:
    t = 0
    while view.is_running() and t < at + 400:
        start = time.perf_counter()
        if t == at:
            robot.push(push, direction)
        robot.step(policy(robot.observe(speed, rng)))
        view.cam.lookat[:] = robot.data.qpos[:3]
        view.sync()
        t += 1
        time.sleep(max(0, CONTROL_DT - (time.perf_counter() - start)))
