# Robot Learning Portfolio

[![tests](https://github.com/chorched/robot-learning-portfolio/actions/workflows/tests.yml/badge.svg)](https://github.com/chorched/robot-learning-portfolio/actions/workflows/tests.yml)

**Allen (Changhao) Li** · MSc Systems and Control, TU Delft · [LinkedIn](https://www.linkedin.com/in/allen-li-767913163)

Projects in robot learning: VLA deployment, reinforcement and imitation learning, policy evaluation and
learning on deformable objects. Each one starts from a concrete failure, measures learned policies against
strong baselines under pre-stated decision rules, and reports negative results as they are.

## Projects

<table>
<tr>
<td width="50%" valign="top">
<a href="projects/vla-realtime/"><img src="projects/vla-realtime/figures/timeline.png" width="100%"></a><br>
<a href="projects/vla-realtime/"><b>Real-time execution of a VLA policy</b></a><br>
SmolVLA on LIBERO with a slow GPU policy and a 50 Hz loop: chunk executors, the stale-action bug, what governs real-time success.<br><br>
Success <b>0/24 → 15/24</b> after fixing the stale-action rule · 3 vs 10 denoising steps: <b>51/56 vs 17/56</b>
</td>
<td width="50%" valign="top">
<a href="projects/dough-manipulation/"><img src="projects/dough-manipulation/media/hero_dough_skills.gif" width="100%"></a><br>
<a href="projects/dough-manipulation/"><b>Dough manipulation in simulation</b></a><br>
Four studies on a soft, batch-varying material: PPO + system identification for pressing, PPO / behaviour cloning / flow matching for stretching, visual servoing, GPU MPM handling.<br><br>
Pressing <b>70% → 8% → 53–60%</b> after sys-ID (best scripted: 42%) · PPO cut stretching tears <b>9.6% → 1.6%</b>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="projects/policy-evaluation/"><img src="projects/policy-evaluation/figures/result_budget.png" width="100%"></a><br>
<a href="projects/policy-evaluation/"><b>Sample-efficient evaluation of robot policies</b></a><br>
Picking the best of 78 checkpoints with anytime-valid paired confidence sequences; numpy-only tool with a CLI.<br><br>
<b>32.7%</b> of the rollouts of exhaustive evaluation · offline loss picks BC checkpoints <b>26 points</b> worse
</td>
<td width="50%" valign="top">
<a href="projects/residual-rl/"><img src="projects/residual-rl/figures/demo_tracking.gif" width="100%"></a><br>
<a href="projects/residual-rl/"><b>Residual PPO on an impedance controller</b></a><br>
Torque-level end-effector tracking on a 7-DoF Fetch arm in MuJoCo under friction, mass error and force pulses.<br><br>
Beats the tuned impedance controller in <b>7 of 8</b> cells (<b>5.5 vs 34.7 mm</b> nominal) · plain PPO ends 60–80% of episodes early
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="projects/servo-compliance/"><img src="projects/servo-compliance/figures/demo_admittance.gif" width="100%"></a><br>
<a href="projects/servo-compliance/"><b>Compliant control of a low-cost servo arm</b></a><br>
Force control on an SO-101 that only accepts position commands: servo audit, actuator calibration, delayed admittance stability, learned load detection.<br><br>
Actuator model NRMSE <b>0.164 → 0.085</b> · derived stability limit confirmed in closed-loop MuJoCo
</td>
<td width="50%" valign="top">
<a href="coursework/learned-double-pendulum/"><img src="coursework/learned-double-pendulum/figures/lnn_rollout.gif" width="100%"></a><br>
<a href="coursework/learned-double-pendulum/"><b>Learned dynamics and control of a double pendulum</b></a> <i>(course project)</i><br>
Lagrangian neural networks, Gaussian-process dynamics, computed-torque control and iterative learning control.<br><br>
ILC tracking RMSE <b>0.33 → &lt;0.02 rad</b> · LNN rollout follows the chaotic motion for ~7.5 s
</td>
</tr>
</table>

## Skills shown

Robot learning: VLA deployment (SmolVLA, LeRobot, LIBERO), action chunking, PPO, residual RL, domain
randomisation, behaviour cloning, flow matching, Lagrangian neural networks, Gaussian processes ·
Evaluation: pre-registered experiments, anytime-valid confidence sequences, paired designs · Sim-to-real:
system identification, actuator calibration, latency compensation · Tools: Python, PyTorch, MuJoCo,
Genesis, Stable-Baselines3, Docker.

More control-focused work: [robotics-control-portfolio](https://github.com/chorched/robotics-control-portfolio).

```bash
git clone https://github.com/chorched/robot-learning-portfolio
cd robot-learning-portfolio/projects/<project>
pip install -r requirements.txt
```
