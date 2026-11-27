# Evaluation on the arm: SmolVLA and ACT S1 (step 6)

The protocol, conditions, and schedule below were written before any counted trial (design: `DECISIONS.md`, 2026-11-26). Results are filled in after the session.

## What is evaluated

| Condition | Model (private) | Local copy | Config |
|---|---|---|---|
| SmolVLA, threshold 0.5 (main) | `causalerror/smolvla-so101-toy-to-bowl` @ `a299de1f` | `outputs/smolvla_final/` (`src/fetch_model.py`) | `configs/runner_smolvla.json` |
| SmolVLA, threshold 0.25 | the same model | the same | `configs/runner_smolvla_t025.json` |
| ACT S1, threshold 0.5 | `causalerror/act-so101-toy-to-bowl` @ `2ecffdd4` (project 01's run 4) | `outputs/act_final/` | `configs/runner_act.json` |

- **Served** through project 02's policy server (`src/server.py`, with the image-size fix) and trial runner (`src/runner.py`), on `mps`, LeRobot 0.6.0, with early chunk requests and `latest_only` aggregation. Threshold (`chunk_size_threshold`): the next chunk is requested when this fraction of the current chunk is left.
- **Comparisons:** SmolVLA 0.5 against ACT 0.5 is the main, like-for-like comparison. SmolVLA 0.25 against SmolVLA 0.5 is like for like (only the setting differs). SmolVLA 0.25 against ACT 0.5 is not like for like (ACT is not run at 0.25) and is labeled so.
- **Every trial is recorded** (private), one dataset per run, and each trial's dataset and episode index are in the trial log, `outputs/p04_eval_trials.jsonl`.

## Protocol (project 01's, unchanged)

- **Task string:** `Pick up the stuffed toy and place it in the bowl`.
- **20 trials per condition,** 7 at spot A, 7 at B, 6 at C, in project 01's fixed order: trials 1 to 10 are A, B, C, A, B, C, A, B, C, A; trials 11 to 20 are B, C, A, B, C, A, B, C, A, B.
- **Start of each trial:** the follower in its starting position, and the toy placed by hand on the marked spot, as close as possible to how it was placed during recording.
- **Success:** the toy fully inside the bowl and released within 45 seconds, with no human contact with either arm.
- **Failure types:** grasp missed, dropped during carry, missed the bowl, timed out, or other (with a note). A trial stopped for safety is "other: safety stop".
- **Keys (runner):** `n` ends a trial early only after a success, or when a failure is certain (logged as `ended_early`; the outcome is the operator's). `r` (void and re-run) only for a setup mistake, such as the toy on the wrong spot; the voided attempt is still listed with its reason. A policy failure is never voided. `q` stops the run; the arm returns to its start pose first.
- **Held fixed:** both camera positions (the `front` view matched to project 01's evaluation view, `results/serving_dry_run.md`), the evening lighting with the blinds closed, the bowl on its outline, the three spots, the toy, the calibration files, and the speed cap.

## Before the session

1. **Camera indexes:** `uv run lerobot-find-cameras opencv`; expected `wrist` 0, `front` 1.
2. **Front view and lighting:** one capture (command below), compared with project 01's evaluation view (`outputs/p04_reference_front_eval.png`, local). Target brightness: within the earlier evaluations' range, about 118 to 137 (project 01: 122 to 137; project 03: 118 to 121). The practice trials measured 87 to 97, too dark.
3. **Practice round at threshold 0.25** (not counted): 3 SmolVLA trials, one per spot, recorded as `causalerror/p04_dryrun_smolvla_t025`. Pass: empty-queue steps under about 5% of steps, and nothing unsafe. If it fails, the 0.25 condition is reconsidered before any counted trial.

## Schedule: six runs of 10, one session

Each condition has one block in each half of the session, so none is concentrated at the start or end (light, operator fatigue, and motor warmth drift over an evening).

| Run | Condition | Block | Trials | Recording (private) |
|---|---|---|---|---|
| 1 | SmolVLA 0.5 | 1 | 1 to 10 | `causalerror/p04_eval_smolvla_t050_b1` |
| 2 | ACT 0.5 | 1 | 1 to 10 | `causalerror/p04_eval_act_t050_b1` |
| 3 | SmolVLA 0.25 | 1 | 1 to 10 | `causalerror/p04_eval_smolvla_t025_b1` |
| 4 | SmolVLA 0.25 | 2 | 11 to 20 | `causalerror/p04_eval_smolvla_t025_b2` |
| 5 | ACT 0.5 | 2 | 11 to 20 | `causalerror/p04_eval_act_t050_b2` |
| 6 | SmolVLA 0.5 | 2 | 11 to 20 | `causalerror/p04_eval_smolvla_t050_b2` |

**If the follower disconnects mid-run:** the trials already finished count; the interrupted trial is voided as a hardware disconnect; the run's remaining trials are re-run with `--start_trial=<next trial>` into a new recording with `_r2` added to its name. Every recording is listed below.

## Commands

From the repo root. Keep the policy server running in terminal 1 for the whole session:

```
uv run python projects/02-serving-observability/src/server.py --config_path=projects/02-serving-observability/configs/policy_server.json
```

In terminal 2, set the follower port, cameras, and a `runner` shortcut once (they last for that terminal):

```
PORT="$(uv run python -c "import yaml; print(yaml.safe_load(open('common/hardware.local.yaml'))['follower']['port'])")"
CAMS='{wrist: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30}, front: {type: opencv, index_or_path: 1, width: 640, height: 480, fps: 30}}'
CFG=projects/04-smolvla/configs
runner() { uv run python projects/02-serving-observability/src/runner.py --robot.port="$PORT" --robot.cameras="$CAMS" "$@"; }
```

Front view and brightness (opens the `front` camera only; the arm does not move):

```
uv run python -c "
import time, cv2
from lerobot.cameras.opencv import OpenCVCamera, OpenCVCameraConfig
c = OpenCVCamera(OpenCVCameraConfig(index_or_path=1, width=640, height=480, fps=30)); c.connect()
end = time.time() + 3
while time.time() < end: f = c.async_read()
c.disconnect()
cv2.imwrite('outputs/front_check.png', cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
print('front brightness: %.1f' % (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]).mean())
"
```

Practice round at 0.25 (the arm moves; not counted):

```
runner --config_path=$CFG/runner_smolvla_t025.json --schedule='[A, B, C]' --record_repo_id=causalerror/p04_dryrun_smolvla_t025
```

The six runs (the arm moves), in this order, one command at a time (not pasted together), with a check between runs. Block 1 runs trials 1 to 10; block 2 runs trials 11 to 20 of the config's full schedule:

```
runner --config_path=$CFG/runner_smolvla.json      --trials_log=outputs/p04_eval_trials.jsonl --schedule='[A, B, C, A, B, C, A, B, C, A]' --record_repo_id=causalerror/p04_eval_smolvla_t050_b1
runner --config_path=$CFG/runner_act.json          --trials_log=outputs/p04_eval_trials.jsonl --schedule='[A, B, C, A, B, C, A, B, C, A]' --record_repo_id=causalerror/p04_eval_act_t050_b1
runner --config_path=$CFG/runner_smolvla_t025.json --trials_log=outputs/p04_eval_trials.jsonl --schedule='[A, B, C, A, B, C, A, B, C, A]' --record_repo_id=causalerror/p04_eval_smolvla_t025_b1
runner --config_path=$CFG/runner_smolvla_t025.json --trials_log=outputs/p04_eval_trials.jsonl --start_trial=11 --record_repo_id=causalerror/p04_eval_smolvla_t025_b2
runner --config_path=$CFG/runner_act.json          --trials_log=outputs/p04_eval_trials.jsonl --start_trial=11 --record_repo_id=causalerror/p04_eval_act_t050_b2
runner --config_path=$CFG/runner_smolvla.json      --trials_log=outputs/p04_eval_trials.jsonl --start_trial=11 --record_repo_id=causalerror/p04_eval_smolvla_t050_b2
```

## Session conditions (to fill)

| Check | Value |
|---|---|
| Date | TO FILL |
| Git commit | TO FILL |
| Camera indexes | TO FILL |
| `front` view against project 01's evaluation view | TO FILL |
| Front brightness before trial 1 | TO FILL |
| Lighting | TO FILL (target: evening, blinds closed, room light) |
| Bowl on its outline, spots taped, no recalibration | TO FILL |
| Practice round at 0.25 | TO FILL |

## Trials (to fill)

Outcomes and notes as reported by the operator after each run. One table per condition, trials 1 to 20.

### SmolVLA, threshold 0.5

| Trial | Spot | Outcome | Failure type | Notes | Recording, episode |
|---|---|---|---|---|---|

### ACT S1, threshold 0.5

| Trial | Spot | Outcome | Failure type | Notes | Recording, episode |
|---|---|---|---|---|---|

### SmolVLA, threshold 0.25

| Trial | Spot | Outcome | Failure type | Notes | Recording, episode |
|---|---|---|---|---|---|

## Voided, interrupted, and practice recordings (not counted)

| Recording | Episodes | Reason |
|---|---|---|

## Results (to fill)

Successes out of 20 per condition with 95% intervals, by spot, the comparisons above with exact tests, and serving metrics per run.
