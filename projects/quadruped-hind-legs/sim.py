"""ANYmal C on its hind legs in MuJoCo: the robot, the walking policy and the hand-written rule for the front legs.

Joint order everywhere: hip abduction, hip flexion, knee, each for left front, left hind, right front, right hind.
"""
from collections import deque
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
LEGS = ("LF", "LH", "RF", "RH")
JOINTS = [f"{leg}_{j}" for j in ("HAA", "HFE", "KFE") for leg in LEGS]
STANCE = np.array([0, 0, 0, 0, 0.4, -0.4, 0.4, -0.4, -0.8, 0.8, -0.8, 0.8])  # on four feet [rad]
FRONT = [0, 2, 4, 6, 8, 10]  # joints of the front legs
CONTROL_DT, PHYSICS_DT = 0.02, 0.005  # [s]
KP, KD, ACTION_SCALE = 80.0, 4.0, 0.5
TORQUE_LIMIT, STALL_TORQUE, NO_LOAD_SPEED = 80.0, 120.0, 7.5  # [N m, N m, rad/s]


def rotate_inverse(quat, v):
    """World vector v in the frame of the unit quaternion (w, x, y, z)."""
    w, x, y, z = quat
    R = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
        [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
        [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
    ])
    return R.T @ v


def motor_clip(tau, qd):
    """Torque limit that shrinks with joint speed, as in a DC motor."""
    top = NO_LOAD_SPEED * (1 + TORQUE_LIMIT / STALL_TORQUE)
    v = np.clip(qd, -top, top) / NO_LOAD_SPEED
    return np.clip(tau, np.maximum(STALL_TORQUE * (-1 - v), -TORQUE_LIMIT), np.minimum(STALL_TORQUE * (1 - v), TORQUE_LIMIT))


class Robot:
    """Owns the MuJoCo state. Joint targets take effect after a delay; joint PD runs at every physics step."""

    def __init__(self, friction=0.6, delay=0.015):
        m = mujoco.MjModel.from_xml_path(str(HERE / "model" / "scene.xml"))
        m.opt.timestep = PHYSICS_DT
        jnt = [m.joint(n).id for n in JOINTS]
        self.qpos_i, self.dof_i, self.act_i = m.jnt_qposadr[jnt], m.jnt_dofadr[jnt], np.array([m.actuator(n).id for n in JOINTS])
        m.actuator_gainprm[self.act_i, 0] = 1.0  # position actuators become torque actuators
        m.actuator_biasprm[self.act_i, :3] = 0.0
        m.actuator_ctrlrange[self.act_i] = [-1e3, 1e3]
        m.actuator_forcerange[self.act_i] = [-TORQUE_LIMIT, TORQUE_LIMIT]
        m.dof_damping[self.dof_i] = m.dof_frictionloss[self.dof_i] = 0.0
        m.dof_armature[self.dof_i] = 0.05  # [kg m^2], assumed rotor inertia
        feet = np.flatnonzero(m.geom_priority == 1)  # the feet decide the contact parameters
        m.geom_friction[feet, 0], m.geom_condim[feet] = friction, 3
        m.geom_solimp[feet, :3], m.geom_solref[feet] = [0.9, 0.95, 0.001], [0.01, 1.0]  # stiffer than the original rubber feet
        self.model, self.data, self.all_feet = m, mujoco.MjData(m), feet
        self.base, self.floor = m.body("base").id, m.geom("floor").id
        self.hind_feet = [next(g for g in feet if m.geom_bodyid[g] == m.body(f"{leg}_SHANK").id) for leg in ("LH", "RH")]
        self.delay_steps = round(delay / PHYSICS_DT)

    def _reset(self, yaw):
        mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[:7] = [0, 0, 0.6, np.cos(yaw / 2), 0, 0, np.sin(yaw / 2)]
        self.last_action = np.zeros(12, np.float32)
        self.targets = deque([STANCE.copy()] * (self.delay_steps + 1), maxlen=self.delay_steps + 1)

    def _put_on_floor(self, feet):
        mujoco.mj_forward(self.model, self.data)
        self.data.qpos[2] -= min(self.data.geom_xpos[g][2] for g in feet) - 0.03  # radius of a foot
        mujoco.mj_forward(self.model, self.data)

    def reset_four_feet(self, rng):
        self._reset(rng.uniform(-np.pi, np.pi))
        self.data.qpos[self.qpos_i] = STANCE + rng.uniform(-0.1, 0.1, 12)
        self._put_on_floor(self.all_feet)

    def reset_upright(self, rng):
        rng.uniform(-np.pi, np.pi)  # an unused draw, kept so that the seeds give the trials of the scored tests
        self._reset(0.0)
        pitch, yaw = -1.42, rng.uniform(-np.pi, np.pi)
        turn, lean = np.array([np.cos(yaw / 2), 0, 0, np.sin(yaw / 2)]), np.array([np.cos(pitch / 2), 0, np.sin(pitch / 2), 0])
        quat = np.zeros(4)
        mujoco.mju_mulQuat(quat, turn, lean)
        pose = {"LF_HFE": 0.4, "RF_HFE": 0.4, "LF_KFE": -1.5, "RF_KFE": -1.5, "LH_HFE": 0.75, "RH_HFE": 0.75, "LH_KFE": 0.65, "RH_KFE": 0.65}
        self.data.qpos[2], self.data.qpos[3:7] = 0.95, quat
        self.data.qpos[self.qpos_i] = np.array([pose.get(n, 0.0) for n in JOINTS]) + rng.uniform(-0.1, 0.1, 12)
        self._put_on_floor(self.hind_feet)

    def gravity(self):
        """Direction of gravity in the body frame. x is -1 when the robot stands upright on its hind legs."""
        return rotate_inverse(self.data.qpos[3:7], np.array([0, 0, -1.0]))

    def heading(self):
        """Direction in which the belly points when upright [rad]."""
        R = np.zeros(9)
        mujoco.mju_quat2Mat(R, self.data.qpos[3:7])
        v = R.reshape(3, 3) @ np.array([1.0, 0, -1.0])
        return np.arctan2(v[1], v[0])

    def observe(self, speed, rng):
        """The 48 inputs of the policy with sensor noise. The body speed is the true one plus noise, not an estimate."""
        d, z12 = self.data, np.zeros(12)
        obs = np.concatenate([rotate_inverse(d.qpos[3:7], d.qvel[:3]), d.qvel[3:6], self.gravity(), [speed, 0, 0],
                              d.qpos[self.qpos_i] - STANCE, d.qvel[self.dof_i], self.last_action]).astype(np.float32).astype(float)
        obs[:3] += np.cross(obs[3:6], self.model.body_ipos[self.base])  # speed of the centre of mass of the base
        u = rng.uniform
        return obs + np.r_[u(-0.1, 0.1, 3), u(-0.2, 0.2, 3), u(-0.05, 0.05, 3), np.zeros(3), u(-0.01, 0.01, 12), u(-1.5, 1.5, 12), z12]

    def push(self, speed, direction):
        """Changes the horizontal speed of the body at once. direction: relative to the heading [rad]."""
        a = self.heading() + direction
        self.data.qvel[:2] += speed * np.array([np.cos(a), np.sin(a)])

    def step(self, action):
        """One control period."""
        d, self.last_action = self.data, np.asarray(action, np.float32)
        for _ in range(round(CONTROL_DT / PHYSICS_DT)):
            self.targets.append(STANCE + ACTION_SCALE * action)
            q, qd = d.qpos[self.qpos_i], d.qvel[self.dof_i]
            d.ctrl[self.act_i] = motor_clip(KP * (self.targets[0] - q) - KD * qd, qd)
            mujoco.mj_step(self.model, d)

    def ground_contact(self):
        """(something other than a hind foot touches the floor, the base touches it)."""
        other = base = False
        for c in self.data.contact[: self.data.ncon]:
            pair = {int(c.geom1), int(c.geom2)}
            if self.floor in pair:
                g = (pair - {self.floor}).pop()
                other |= g not in self.hind_feet
                base |= self.model.geom_bodyid[g] == self.base
        return bool(other), bool(base)

    def fallen(self):
        g = self.gravity()
        return self.ground_contact()[1] or g[2] > 0.77 or abs(g[1]) > 0.8

    def upright(self):
        return -self.gravity()[0] > np.sin(np.radians(58)) and self.data.qpos[2] > 0.75 and not self.ground_contact()[0]

    def forward_speed(self):
        h, v = self.heading(), self.data.qvel
        return v[0] * np.cos(h) + v[1] * np.sin(h)


class WalkingPolicy:
    """The trained network (PPO, Isaac Lab), and the rule that calms the front legs.

    The rule is hand-written. While the robot walks calmly it cuts the swing of the front-leg targets to 15 % around their
    usual position. It gives the full swing back when the body is faster than 0.9 m/s or leans too far, and for 2 s after.
    """

    CALM, SPEED, HOLD, FADE_IN, FADE_OUT, SMOOTH, UPRIGHT = 0.15, 0.9, 100, 3, 15, 0.3, 0.85

    def __init__(self, seed=1, front_rule=True):
        z = np.load(HERE / "policies" / f"walk_seed{seed}.npz")
        self.mean, self.std, self.front_mean = z["mean"], z["std"], z["front_mean"]
        self.layers = [(z[f"W{i}"], z[f"b{i}"]) for i in range(4)]
        self.front_rule = front_rule
        self.reset()

    def reset(self):
        self.velocity, self.left, self.swing, self.raw = np.zeros(3), self.HOLD, 1.0, np.zeros(12)

    def network(self, obs):
        x = (obs - self.mean) / (self.std + 1e-2)
        for i, (W, b) in enumerate(self.layers):
            x = W @ x + b
            if i < 3:
                x = np.where(x > 0, x, np.expm1(np.minimum(x, 0)))  # ELU
        return x

    def __call__(self, obs):
        if not self.front_rule:
            return self.network(obs)
        obs = obs.copy()
        obs[36:48] = self.raw  # the network keeps seeing its own output
        self.raw = self.network(obs)
        down = obs[6:9] / np.linalg.norm(obs[6:9])
        level_velocity = obs[:3] - (obs[:3] @ down) * down
        self.velocity += self.SMOOTH * (level_velocity - self.velocity)
        trouble = np.linalg.norm(self.velocity) > self.SPEED or -down[0] < self.UPRIGHT
        self.left = self.HOLD if trouble else max(self.left - 1, 0)
        self.swing = float(np.clip(self.swing + (1 / self.FADE_IN if self.left else -1 / self.FADE_OUT), 0, 1))
        action = self.raw.copy()
        action[FRONT] = self.front_mean + (self.CALM + (1 - self.CALM) * self.swing) * (self.raw[FRONT] - self.front_mean)
        return action
