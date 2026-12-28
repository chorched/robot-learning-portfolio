# Robot Learning Portfolio

<img src="media/banner.gif" width="100%" alt="Two simulation clips. A quadruped walking on its hind legs is pushed at 1.9 m/s and stays up. A machine twists two dough strands into a rope.">

<sub>Simulation only: recorded runs replayed in NVIDIA Isaac Sim, in its warehouse scene.</sub>

[![tests](https://github.com/chorched/robot-learning-portfolio/actions/workflows/tests.yml/badge.svg)](https://github.com/chorched/robot-learning-portfolio/actions/workflows/tests.yml)

**Allen Li** · MSc Systems and Control, TU Delft · [LinkedIn](https://www.linkedin.com/in/allen-li-767913163)

Work in robot learning: VLA deployment, reinforcement and imitation learning, and learning on deformable objects.
Learned policies are measured against strong baselines, and negative results are reported as they are.

## Projects

<table>
<tr>
<td width="50%" valign="top">
<a href="projects/vla-realtime/"><img src="projects/vla-realtime/figures/timeline.png" width="100%"></a><br>
<a href="projects/vla-realtime/"><b>Real-time execution of a VLA policy</b></a><br>
SmolVLA on LIBERO with a slow GPU policy and a 20 Hz loop: chunk executors, the stale-action bug, what governs real-time success.<br><br>
Success <b>0/24 → 15/24</b> after fixing the stale-action rule · 3 vs 10 denoising steps: <b>51/56 vs 17/56</b>
</td>
<td width="50%" valign="top">
<a href="https://github.com/chorched/dough-manipulation-sim"><img src="media/hero_dough_skills.gif" width="100%"></a><br>
<a href="https://github.com/chorched/dough-manipulation-sim"><b>Dough manipulation in simulation</b></a> <i>(separate repository)</i><br>
Five studies on a soft, batch-varying material: a differentiable GPU simulator, depth-camera feedback, PPO, behaviour cloning and diffusion policy, system identification, visual servoing.<br><br>
Pressing <b>70% → 8% → 53–60%</b> after sys-ID (best scripted: 42%) · <b>1.7 mm</b> grasp error at 0–300 ms camera latency
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="projects/quadruped-hind-legs/"><img src="projects/quadruped-hind-legs/media/walk_getup_push.gif" width="100%"></a><br>
<a href="projects/quadruped-hind-legs/"><b>Quadruped on its hind legs</b></a> <i>(simulation only)</i><br>
ANYmal C walks on its hind legs, stays up when pushed, and gets back up after a fall. PPO in Isaac Lab, tested in MuJoCo.<br><br>
<b>1030/1036</b> pushes of 1-2 m/s survived (one training seed; a second seed failed two other tests)
</td>
</tr>
</table>

## Skills shown

Robot learning: VLA deployment (SmolVLA, LeRobot, LIBERO), action chunking, PPO, domain
randomisation, behaviour cloning, diffusion policy · Evaluation: pre-registered experiments, paired designs ·
Sim-to-real: system identification, latency compensation · Tools: Python, PyTorch, MuJoCo, Genesis, NVIDIA Warp,
Docker.

More control-focused work: [robotics-control-portfolio](https://github.com/chorched/robotics-control-portfolio).

```bash
git clone https://github.com/chorched/robot-learning-portfolio
cd robot-learning-portfolio/projects/vla-realtime
pip install -r requirements.txt
```
