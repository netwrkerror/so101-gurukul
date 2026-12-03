# Project 04 summary: a pretrained vision-language-action model against ACT

**Result: fine-tuned on the same 45 demonstrations, SmolVLA succeeded in 3 of 20 trials on the arm, against 10 of 20 for ACT S1, served the same way in the same two evening sessions** (Fisher's exact test, p = 0.041). At a second serving setting, SmolVLA scored 5 of 20, no measurable difference from the first. All 8 of SmolVLA's successes were at spot A: the recorded joint angles show it turned toward spot A wherever the toy was. Offline, on 9 held-out demonstrations, SmolVLA predicted the operator's actions more closely than ACT: imitation error on recorded frames again did not predict success on the arm.

This page summarizes the project. The detailed records are linked in each section, and the choices and their reasons are in [`DECISIONS.md`](../../../DECISIONS.md).

## The question

Projects 01 to 03 used ACT, trained from scratch on one task. Most robot learning now starts from a vision-language-action model (VLA), pretrained on images, language, and many robots' demonstrations, then fine-tuned on a small task dataset. Does that pretraining pay off at this scale: 45 demonstrations, one low-cost arm, one task, the same evaluation?

The model is SmolVLA (`lerobot/smolvla_base`, about 450 million parameters), the VLA that ships with LeRobot. ACT S1 is project 01's model, trained on the same 45 episodes.

## The steps

| Step | What happened | Record |
|---|---|---|
| 1. Environment | LeRobot's `smolvla` extra added; the lock changed only by adding 12 packages. A two-week release-age limit for dependencies now lives in `pyproject.toml` (`exclude-newer`) | `DECISIONS.md` (2026-11-22) |
| 2. Inference check | The pretrained base on the Mac: 256 ms per 50-action chunk on the Apple GPU with two cameras, about 10 s on the CPU. In-process, the arm would wait at every chunk boundary, so both policies are served through project 02's policy server with early chunk requests | `inference_check.md` |
| 3. Training | LeRobot's SmolVLA recipe on HF Jobs (`a100-large`): 20,000 steps at batch 64, the action expert trained (100 million parameters), the vision encoder frozen. 2 h 42 m, about $6.75; loss 0.067 at 5,000 steps to 0.019 at 20,000. The final checkpoint chosen before evaluation | `training_runs.md` |
| 4. Offline comparison | Project 03's metric on its 9 held-out episodes, two noise seeds for SmolVLA. ACT reproduced project 03's numbers exactly | `offline_eval.md` |
| 5. Serving | Two server fixes (below), checked without the arm: served chunks match the offline chunks exactly. The trial runner records every trial. A dry run showed SmolVLA reversing moves at chunk boundaries, which led to a second serving setting | `serving_check.md`, `serving_dry_run.md` |
| 6. Arm evaluation | 60 counted trials over two evenings: SmolVLA at threshold 0.5, ACT at 0.5, SmolVLA at 0.25, 20 each, two blocks of 10 per condition in a mirrored order. A first attempt was abandoned and is reported in full | `evaluation.md` |
| 7. Where the arm goes | From the recorded joint angles: the base rotation and reach at each spot, against the training demonstrations | `spot_analysis.md` |

## Numbers

**Arm evaluation** ([`evaluation.md`](evaluation.md)), 20 trials per condition, toy from three spots into a fixed bowl, 45-second limit, project 01's protocol:

| Condition | Successes | 95% interval (Wilson) | Spot A | Spot B | Spot C |
|---|---|---|---|---|---|
| SmolVLA, threshold 0.5 | **3/20** | 5% to 36% | 3/7 | 0/7 | 0/6 |
| ACT S1, threshold 0.5 | **10/20** | 30% to 70% | 5/7 | 5/7 | 0/6 |
| SmolVLA, threshold 0.25 | **5/20** | 11% to 47% | 5/7 | 0/7 | 0/6 |

- **SmolVLA 0.5 against ACT 0.5** (the main comparison, like for like): p = 0.041. ACT led in both evenings (5 against 1, then 5 against 2).
- **SmolVLA 0.25 against 0.5:** p = 0.70, no measurable difference. SmolVLA 0.25 against ACT 0.5 (not like for like; ACT was not run at 0.25): p = 0.19.
- **Spot C failed for every condition** (0/18). ACT grasped there in most trials but released outside the bowl, dropped the toy, or lost the grasp.
- **No voids** in the counted trials. Two follower disconnects, both at the start of a run's tenth trial; each trial was re-run in a separate recording.
- **Serving held:** the action queue was empty on 0.8% to 2.0% of steps per run, and the control loop ran at 30 Hz.

**Where the arm went** ([`spot_analysis.md`](spot_analysis.md)), median base rotation while the gripper was open, before swinging toward the bowl:

| | Spot A | Spot B | Spot C |
|---|---|---|---|
| Training demonstrations | -11° | -26° | -1° |
| ACT 0.5 | -11° | -23° | -9° |
| SmolVLA 0.5 | -12° | -12° | -11° |
| SmolVLA 0.25 | -12° | -16° | -10° |

SmolVLA turned toward spot A at every spot, and at B and C it did not reach out as far as the demonstrations (largest shoulder lift -1° to -14°, against +17° to +25°). At B at threshold 0.5 it never closed the gripper (0 of 7 trials).

**Offline** ([`offline_eval.md`](offline_eval.md)), mean absolute error over the first second of each predicted chunk, on the 9 held-out episodes: body joints SmolVLA 5.79° against ACT 7.06° (paired difference -1.27°, 95% interval -2.04 to -0.58); gripper 5.40 against 4.53 (no measurable difference). SmolVLA's two noise seeds differed by 0.03 or less.

**Cost and speed:** training about $6.75 (ACT's run 4 in project 01: about $6.75 on a cheaper GPU for longer). Time per chunk on the Mac's GPU: SmolVLA 274 ms median (slowest 617 ms), ACT 31 ms.

## What it showed

1. **Pretraining did not pay off here.** With the same 45 demonstrations and each model trained as its library recommends, ACT succeeded more often.
2. **SmolVLA did not find the toy.** It went toward spot A every time, so it succeeded only when the toy was there. The likely reading, not tested here: it relies on the joint angles more than on what the cameras show about the toy's position.
3. **The offline metric pointed the wrong way, and the reason is visible.** Offline, every prediction starts from a recorded frame, already moving toward the right spot; on the arm, the policy starts from rest and must choose the direction itself. Project 03 found the same gap between offline error and success.
4. **The serving setting was not the problem.** Re-deciding less often (threshold 0.25) removed SmolVLA's mid-move reversals and halved its largest action jumps, but did not change its success rate measurably.

## Lessons from building it

- **Measure inference on the target machine before training.** It decided the serving design (early chunk requests) before any GPU time was spent.
- **Test what the robot receives, not just the model.** LeRobot 0.6.0's server would have squashed SmolVLA's 640x480 images to the base model's 256x256 and dropped the camera-name mapping; with our camera names it crashed outright, and renaming the cameras led straight to the squash. After two fixes, served and offline chunks matched to four decimal places; the stock path differed by up to 54 degrees.
- **Repeat stochastic evaluations with a second seed.** SmolVLA's offline numbers barely moved between seeds, but a single recorded frame with the arm at rest split 8 to 8 between waiting and moving across 16 seeds.
- **A dry run is for finding problems, so plan to act on it.** SmolVLA's wait-or-go reversals showed up in three practice trials and led to a declared second condition, fixed before any counted trial.
- **Report abandoned attempts.** The first attempt drifted across days and had voids decided mid-trial; it was restarted for all conditions and its results are reported in full, with the same direction (SmolVLA 1/10 to 2/10, ACT 6/10 to 8/10).
- **LeRobot version details:** checkpoints from the cloud's 0.6.2 need two fixes for 0.6.0 (a `dtype` field, and a tokenizer saved under a relative folder name); the HF Jobs launcher names the model repo with a timestamp and overrides `--policy.repo_id`, yet requires it.

## Limitations

- **20 trials per condition:** the intervals are wide; the main comparison is measurable at the 5% level, the two SmolVLA settings are not distinguishable.
- **Not equal compute:** SmolVLA saw 1.28 million samples (about 49 passes over the data), ACT 800,000 (about 31), each with its library's recipe.
- **Served, not in-process:** both through project 02's policy server with early requests, so ACT's earlier results (10/20 in-process, 9/20 served without early requests) are not compared directly; this ACT result happens to equal project 01's.
- **One fine-tune, one base checkpoint, one recipe;** the vision encoder stayed frozen. A longer run, a different camera mapping, or an unfrozen encoder might change the result.
- **The spot analysis uses joint angles only:** it shows where the arm went, not why.
- **Not blind:** the operator knew which policy ran; outcomes follow the written success rule and are checkable against the recordings.
- **Front brightness** was slightly below the earlier evaluations' range on both evenings (113.7 and 111.0, against 118 to 137).
- **SmolVLA 0.25 against ACT is not like for like** (ACT was not run at 0.25).

## What would come next

- Find out why SmolVLA ignores the toy's position: run it from rest on recorded frames with the toy at each spot, check how much its actions change with the camera images, and try other camera mappings or an unfrozen vision encoder.
- SmolVLA fine-tuned on project 03's curated set (S2), tested in the same session as ACT S2.
- Fix the follower disconnects: in this project they came at the start of a run's tenth trial, after 7 to 8 minutes.
- Other VLAs in LeRobot (π0, π0.5, GR00T).

## Reproducing

Commands are in each script's header. In order:

1. `uv sync` (the `smolvla` extra is in `pyproject.toml`);
2. `src/inference_check.py`;
3. `configs/train_smolvla.sh` (HF Jobs; settings in `configs/train_smolvla.json`);
4. `src/fetch_model.py`, then `src/offline_eval.py`;
5. `src/serving_check.py`;
6. project 02's `src/server.py` and `src/runner.py` with `configs/runner_smolvla.json`, `runner_act.json`, and `runner_smolvla_t025.json` (the schedule and recording names are in `results/evaluation.md`);
7. `src/spot_analysis.py`.

The fine-tuned model (`causalerror/smolvla-so101-toy-to-bowl`), the datasets, and every trial recording are private on the Hugging Face Hub, referenced by name and revision in each record.
