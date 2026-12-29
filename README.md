# Robot Learning Portfolio

<img src="media/banner_v2.gif" width="100%" alt="Three simulation clips. A quadruped is dropped on its back, rolls over and stands on two legs. A quadruped is pushed sideways at 1.5 m/s and stays up. Two controllers twist the same piece of dough: a published rule ends at 2.31 turns, a depth-image policy at 2.80, target 2.8.">

<sub>Simulation only: recorded runs replayed in NVIDIA Isaac Sim, in its warehouse scene. Hind-leg walking: the better of two training seeds. The dough piece was picked because one method fails on it; a tuned hand-written rule also succeeds there (2.79 turns).</sub>

[![tests](https://github.com/chorched/robot-learning-portfolio/actions/workflows/tests.yml/badge.svg)](https://github.com/chorched/robot-learning-portfolio/actions/workflows/tests.yml)

**Allen Li** · MSc Systems and Control, TU Delft · [LinkedIn](https://www.linkedin.com/in/allen-li-767913163) · [GitHub profile](https://github.com/chorched) · control on hardware and in C++: [robotics-control-portfolio](https://github.com/chorched/robotics-control-portfolio)

Work in robot learning: VLA deployment, reinforcement and imitation learning, and learning on deformable objects.
Learned policies are measured against strong baselines, and negative results are reported as they are.

## Projects

<table>
<tr>
<td width="50%" valign="top">
<a href="projects/quadruped-hind-legs/"><img src="projects/quadruped-hind-legs/media/walk_getup_push.gif" width="100%"></a><br>
<a href="projects/quadruped-hind-legs/"><b>Quadruped on its hind legs</b></a> <i>(simulation)</i><br>
ANYmal C walks on its hind legs, stays up when pushed, and gets back up after a fall. PPO in Isaac Lab, tested in MuJoCo. With test code and policies.<br><br>
<b>1030/1036</b> pushes of 1-2 m/s survived (best of two training seeds)
</td>
<td width="50%" valign="top">
<a href="https://github.com/chorched/dough-manipulation-sim"><img src="media/hero_dough_skills.gif" width="100%"></a><br>
<a href="https://github.com/chorched/dough-manipulation-sim"><b>Dough manipulation in simulation</b></a> <i>(separate repository)</i><br>
Five studies on a soft, batch-varying material: a differentiable GPU simulator, depth-camera feedback, PPO, behaviour cloning and diffusion policy, system identification, visual servoing.<br><br>
<b>58 vs 35 of 64</b> pieces twisted correctly with camera feedback, against a tuned fixed program (idealised grip)
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="projects/vla-realtime/"><img src="projects/vla-realtime/media/moving_target.gif" width="100%"></a><br>
<a href="projects/vla-realtime/"><b>Real-time execution of a VLA policy</b></a> <i>(simulation)</i><br>
SmolVLA on LIBERO with a slow GPU policy and a 20 Hz loop: chunk executors, the stale-action bug, what governs real-time success. Clip: a moving target. Predicting its path raised success from 0.16-0.17 to 0.45-0.48 at 0.025-0.075 m/s, and lowered it from 0.40 to 0.17 at 0.10 m/s.<br><br>
Success <b>0/24 → 15/24</b> after fixing the stale-action rule · 3 vs 10 denoising steps: <b>51/56 vs 17/56</b>
</td>
<td width="50%" valign="top">
<a href="https://github.com/chorched/robotics-control-portfolio/tree/main/coursework/inverted-pendulum-hardware"><img src="https://raw.githubusercontent.com/chorched/robotics-control-portfolio/main/coursework/inverted-pendulum-hardware/figures/hardware_replay_mpc.gif" width="100%"></a><br>
<a href="https://github.com/chorched/robotics-control-portfolio/tree/main/coursework/inverted-pendulum-hardware"><b>Inverted pendulum on real hardware</b></a> <i>(course project, in the control repository)</i><br>
LQR, LQI and constrained MPC on a physical cart-pendulum at 100 Hz.<br><br>
MPC tracks with <b>24–26%</b> lower RMSE than LQR/LQI
</td>
</tr>
</table>

**Debugging notes:** [five bugs from the simulated robot projects](debugging-cases/): the symptom, my first guess, the test that found the cause, and what is still unexplained.

## Skills shown

Robot learning: VLA deployment (SmolVLA, LeRobot, LIBERO), action chunking, PPO, domain
randomisation, behaviour cloning, diffusion policy · Evaluation: pre-registered experiments, paired designs ·
Sim-to-real: system identification, latency compensation · Tools: Python, PyTorch, MuJoCo, Genesis, NVIDIA Warp,
Docker.

```bash
git clone https://github.com/chorched/robot-learning-portfolio
cd robot-learning-portfolio/projects/vla-realtime
pip install -r requirements.txt
```
