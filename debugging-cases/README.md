# Five debugging cases from simulated robot projects

All results are from simulation. None of these controllers has run on a real robot. These are notes from my work logs; most of the code behind them is not in this repository.

| # | Symptom | First guess | Cause found |
|---|---|---|---|
| 1 | A fall-recovery policy succeeds in one simulator and fails in another | Mass, friction or delay mismatch | No joint limits, and thighs passing through the body |
| 2 | A legged robot falls under large pushes | Hip joints hitting their limits | The foothold clamp was too tight |
| 3 | A walking policy forgets how to walk within 30 updates | Mismatched interface between simulators | An untrained critic was steering the updates |
| 4 | PPO fails to learn to walk | Wrong PD gains | No rotor inertia in the joint model |
| 5 | PPO seems to beat a hand-written rule, 40 to 8 of 64 | The learned policy copes better with occlusion | A bug in the image features fed to both |

## 1. The policy learned a motion the robot cannot make

**Symptom.** A PPO policy that rights a fallen ANYmal C worked on all 256 random falls in Isaac Lab. In MuJoCo it worked on 56 of 256, and on 0 of 127 falls onto the back.

**Isolation**
- I ran the same weights in Isaac Lab with MuJoCo's fall set-up, mass, friction, delay and rotor inertia: still 256 of 256. Those parameters were not the cause.
- The hip abduction joint swung to about 220 degrees. The robot description allows roughly -41 to 28 degrees (mirrored on the right side), but the training model had no joint limits.
- I then relaxed two constraints in MuJoCo, one at a time and together:

| Hip limits | Self-collision | Falls onto the back recovered |
|---|---|---|
| on | on | 0/127 |
| off | on | 0/126 |
| on | off | 0/127 |
| off | off | 126/126 |

The number of back falls differs by one between rows, because it is counted after the robot has landed in each model.

**Cause.** Two faults were needed together. The model had no joint limits, and a collision filter I had attached to the root body stopped the thighs from colliding with anything on the robot.

**Fix.** I added the limits and moved the filter to the individual collision shapes. The old policy then failed in both simulators, 50 of 256 and 56 of 256, so the two models agreed. Before retraining, a trajectory search showed that the motion was possible within the limits.

**Result.** After retraining, falls onto the back went from 0/127 to **127/127** in MuJoCo, and all random falls from 56/256 to 255/256.

**Limits.** One training seed. The retraining also started some episodes from half-rolled poses and randomised the inertia of the body, so I cannot say how much each change contributed. The run crashed halfway when the PC ran out of memory, and I resumed it from a checkpoint.

**What I check now.** Read joint limits back from the physics engine, and look at the largest joint angles a trained policy uses.

## 2. The correlated signal was not the cause

**Symptom.** My convex MPC with a whole-body controller held 1.5 m/s sideways pushes, but fell in 14 of 48 trials at 2.5 m/s.

**First guess.** Hip limits. In trials that ended in a fall, a hip sat at its limit 55% of the time just after the push, against 20% in the others.

**Isolation.** I widened the hip range and repeated the same 48 trials. Falls went up, from 14 to 23, so the limits were not what caused the falls. The foothold rule asked for a step of about 0.72 m at that speed, while a parameter I had set by hand capped it at 0.30 m.

**Fix and result**

| Foothold clamp | First set of trials | Fresh set of trials |
|---|---|---|
| 0.30 m | 14/48 falls | 20/48 falls |
| 0.45 m | 1/48 falls | **1/48 falls** |

Both rows use the real hip limits.

**Limits.** With the hip range widened, the larger clamp did not help: still 23 of 48. So the wider hips make the robot fall in some other way, and I have not found out why. I also found all this after the formal test, so the reported test score still uses the 0.30 m version.

## 3. Fine-tuning destroyed a policy that could already walk

**Symptom.** A policy that imitated the MPC walked without falling in 8 of 8 trials. After 30 PPO iterations it fell in 8 of 8.

**Two suspects.** Either the two simulators were wired differently (joint order, gait clock), or the updates themselves did the damage.

**Isolation.** I ran the same policy in the training simulator with gradients clipped to zero. Under the training noise and disturbances it lasted about 220 steps per episode without updates and about 100 with them. The wiring was broadly right, and the updates were the problem.

**Cause.** The actor was pre-trained, but the critic started from random weights, so the first advantage estimates carried no information. The initial learning rate was probably also too high for a policy with little action noise.

**Fix.** Train only the critic for the first 50 iterations, then release the actor with a starting learning rate ten times smaller.

**Result.** 0 falls in 8 trials after 100 iterations, and 0 in 128 in each of the five conditions of the later formal test.

**Limits.** I changed the critic warm-up and the learning rate together, so I cannot say how much each contributed. The full experiment was also a negative result: PPO trained from scratch on the same budget tracked speed better than the imitated and fine-tuned policy.

## 4. The policy could not learn because the joints were too light

**Symptom.** With a simple PD actuator, PPO did not learn to walk. After 500 iterations the velocity-tracking reward was about 0.2 out of 1. The stock learned actuator model reached 0.90 in 300.

**Isolation**

| Change | Tracking reward | Iterations |
|---|---|---|
| Gains 40/5 | 0.19 | 500 |
| Gains 80/2 | 0.08 | 362 |
| Gains 50/5, a rough fit to the learned actuator | 0.21 | 500 |
| Gains 50/5, implicit integration | 0.17 | 300 |
| Gains 50/5, plus rotor inertia | **0.73** | **300** |

**Cause.** The robot model had zero rotor inertia at the joints. The lower legs are light, so PD torques acted on them almost directly, and early exploration noise shook the robot until it fell. A geared motor reflects its rotor inertia to the joint, multiplied by the gear ratio squared.

**Fix.** Add 0.05 kg m² at each joint. This value is an assumption, not a datasheet figure.

**Second check.** Later I trained with a better-identified actuator model (other gains, a delay and domain randomisation). After 500 iterations the reward was 0.18 without rotor inertia and 0.85 with it.

**Limits.** The comparison shows that rotor inertia made *training* possible. It does not show that a trained policy fails without it. The explanation through shaking is my reading of the physics; I did not test it separately. The learned actuator model trains well without added inertia. One explanation is that it already filters fast motion, but adding a low-pass filter to my PD model did not replace the inertia. Each row is one training run.

## 5. A result I had to take back

**Symptom.** In a simulated dough-twisting task, I blurred the depth image and hid 6 mm at each end. The hand-written rule succeeded on 8 of 64 pieces and PPO on 40 of 64. It looked like a clear win for learning.

**Why I doubted it.** It was not a comparison I had planned, there was one training seed, and the rule had not been tuned for occlusion.

**Isolation.** I went through the recorded inputs. The "narrowest width" feature read 1 mm throughout, while the true value was about 21 mm. The code treated image rows with no data as part of the dough. The rule used that width to predict spring-back. The turn count was also too high, by about 0.13 turns with the ends hidden.

**Fix.** Use only rows that contain data, and correct the turn count for the hidden ends.

**Result.** On 64 new pieces with 6 mm hidden at each end and no added blur:

| | Nothing hidden | Ends hidden |
|---|---|---|
| Hand-written rule | 49/64 | **47/64** |
| PPO, one seed | 55/64 | **47/64** |

I withdrew the claim that PPO handled occlusion better.

**Limits.** The first test also had blur and used different pieces, so the two tests cannot be compared piece by piece. With 64 pieces and one PPO seed, only large differences would show, so this does not prove that the two methods are equal.

## What the five have in common

1. Change one thing at a time, and test the combination too. In case 1, relaxing either constraint alone did not recover a single fall onto the back.
2. A correlation is a suspect, not a verdict. In case 2 a paired test ruled out the obvious one.
3. A control that does nothing can be the most useful run. In case 3 it was a zero-gradient run.
4. Check a surprisingly good result as hard as a bad one. That is how case 5 was found.
