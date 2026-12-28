# Quadruped on its hind legs (simulation)

A four-legged robot (ANYmal C) that walks on its hind legs, stays up when pushed, and gets back up after a fall.
**Everything here is MuJoCo simulation. Nothing was run on a real robot.**

![Walking on the hind legs, getting up after a fall, and staying up after a push](media/walk_getup_push.gif)

## Results

| What was tested | Result | Clip |
|---|---|---|
| Stand up from four feet and walk at 0.3 m/s | 127/128 = 99.2% | [walk](media/walk.mp4), trial #0 |
| Stay up for 8 s after a push of 1-2 m/s | 1030/1036 = 99.4% | [forward](media/push_forward.mp4) #8, [backward](media/push_backward.mp4) #4, [sideways](media/push_sideways.mp4) #3: the first trial with such a push in each direction |
| Dropped on its back, rolls over, stands on its hind legs | Demonstration, not scored | [roll over and stand](media/roll_over_and_stand.mp4), trial #0 |

These numbers and clips come from one training seed of the walking policy, with floor friction 0.6. The clips were not picked by how well they look. A second walking seed did not pass every test, see the limits below.

The label "PUSH" in the clips appears at the moment of the push and stays for 0.7 s. The arrow shows the direction in the picture. The backward push is partly away from the camera, so its arrow is short; the sideways push is directly away from the camera, so it has no arrow.

A "push" is a sudden change of the body velocity, given in m/s. "Stay up" means that the robot did not fall and nothing but its hind feet touched the floor.

### The same policies without the front-leg rule

The two policies were also tested without the hand-written front-leg rule. The network weights are the same; only the rule is switched off. All numbers are from MuJoCo simulation.

| Stayed up for 8 s after a push of 1-2 m/s | Training seed 1 | Training seed 2 |
|---|---|---|
| Without the rule, push set A | 520/524 = 99.2% | 512/524 = 97.7% |
| Without the rule, push set B | 1032/1036 = 99.6% | 1005/1036 = 97.0% |
| With the rule, push set B (the result above) | 1030/1036 = 99.4% | 1008/1036 = 97.3% |

Set A has 1024 random pushes of 0-2 m/s and set B has 2048 different ones. Only the pushes of 1-2 m/s are scored: 524 in set A and 1036 in set B. Both seeds got the same pushes. Compare rows of the same set only.

On set B the rule made no measurable difference to push survival: -0.2 points for seed 1 (95% interval -0.9 to 0.4) and +0.3 points for seed 2 (-1.1 to 1.6). Its purpose is to calm the front legs. The limits of seed 2 listed below still apply.

## How it works

- Two policies, one for walking on the hind legs and one for getting up, trained with PPO in Isaac Lab and tested in MuJoCo, a different simulator. They use body motion and joint readings only, with no camera and no terrain map.
- The learned walking policy swings its front legs hard all the time. Calm walking does not need this, but recovering from a push does. So a hand-written rule, added on top of the policy, cuts the front-leg swing to 15% while the robot walks calmly. When the horizontal body speed passes 0.9 m/s or the body tilts too far, the full swing comes back within 0.06 s and stays for 2 s. The policy did not learn this behaviour and was not retrained for it.
- With this rule, the front feet move within 0.12 m during calm walking (median of 256 trials).
- Pass limits and test seeds were fixed before each scored test, and each test was run once.

## Code

`sim.py` has the robot, the walking network and the front-leg rule. `run_tests.py` repeats the two scored tests on the CPU,
trial by trial. Both training seeds are in `policies/`, and every trial is in `results/`, except those of push set A above.

```bash
pip install -r requirements.txt
python run_tests.py push              # 2048 pushes of 0-2 m/s; the 1036 of 1-2 m/s are scored; a few minutes
python run_tests.py push --policy 2   # the second training seed
python run_tests.py push --no-front-rule   # push set B without the front-leg rule
python run_tests.py walk              # stand up and walk, 128 trials
python play.py --trial 8              # watch the forward push of the clip in the MuJoCo viewer
pytest tests
```

Not included: the training code, the policy for getting up after a fall, and the robot meshes. The viewer therefore shows
the collision shapes. The results are the same without the meshes. Another MuJoCo version can change single trials; the numbers above are from 3.15.0.

## Known limits

- **One of two walking seeds passed.** The second seed stayed up in 1008/1036 = 97.3% of the same pushes, but it failed two other tests:
  - With the front-leg rule it does not follow the speed command. At a command of 0 it walks backward at about 0.26 m/s, and at 0.3 m/s it hardly moves (0.02 m/s). Its speed error was 0.26-0.28 m/s against a limit of 0.15. Without the rule it was within the limit but also slow: 0.17 m/s at a command of 0.3, and 0.07 m/s backward at 0. Speeds are medians of 128 trials.
  - A rule that decides when to lie down and start again gave 10.7% false alarms against a limit of 10%. This was measured one training stage earlier and before the front-leg change, and was not tested again.
- **The front legs still swing hard while the robot is getting up and for about 2 s after a push.** They then reach the torque limit of 80 N m.
- **The robot falls more often, without any push, when conditions change.** Mostly it falls while standing up: 45/384 = 11.7% with 30 ms delay, 38/384 = 9.9% with 7 kg added to the body, 51/384 = 13.3% with friction 1.2. In the standard setting it was 4/384 = 1.0%.
- The front-leg rule needs the body speed. On a real robot this is an estimate. Here it only has small random noise, so estimation error and foot slip are not covered.
- The floor is flat.

## Credits

Robot model: ANYmal C from MuJoCo Menagerie, BSD 3-Clause, Copyright 2020 ANYbotics AG, used with the body inertia corrected and the meshes removed ([license](model/LICENSE)). This project is not affiliated with ANYbotics.
