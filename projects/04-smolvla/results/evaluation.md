# Evaluation on the arm: SmolVLA and ACT S1 (step 6)

The protocol, conditions, and schedule below were written before any counted trial (design: `DECISIONS.md`, 2026-11-26; the two-evening schedule, 2026-11-30, before the restarted session's first trial). Results are filled in after the sessions.

## What is evaluated

| Condition | Model (private) | Local copy | Config |
|---|---|---|---|
| SmolVLA, threshold 0.5 (main) | `causalerror/smolvla-so101-toy-to-bowl` @ `a299de1f` | `outputs/smolvla_final/` (`src/fetch_model.py`) | `configs/runner_smolvla.json` |
| SmolVLA, threshold 0.25 | the same model | the same | `configs/runner_smolvla_t025.json` |
| ACT S1, threshold 0.5 | `causalerror/act-so101-toy-to-bowl` @ `2ecffdd4` (project 01's run 4) | `outputs/act_final/` | `configs/runner_act.json` |

- **Served** through project 02's policy server (`src/server.py`, with the image-size fix) and trial runner (`src/runner.py`), on `mps`, LeRobot 0.6.0, with early chunk requests and `latest_only` aggregation. Threshold (`chunk_size_threshold`): the next chunk is requested when this fraction of the current chunk is left.
- **Comparisons:** SmolVLA 0.5 against ACT 0.5 is the main, like-for-like comparison. SmolVLA 0.25 against SmolVLA 0.5 is like for like (only the setting differs). SmolVLA 0.25 against ACT 0.5 is not like for like (ACT is not run at 0.25) and is labeled so.
- **Every trial is recorded** (private), one dataset per run, and each trial's dataset and episode index are in the trial log, `outputs/p04_eval2_trials.jsonl`.

## Protocol (project 01's, unchanged)

- **Task string:** `Pick up the stuffed toy and place it in the bowl`.
- **20 trials per condition,** 7 at spot A, 7 at B, 6 at C, in project 01's fixed order: trials 1 to 10 are A, B, C, A, B, C, A, B, C, A; trials 11 to 20 are B, C, A, B, C, A, B, C, A, B.
- **Start of each trial:** the follower in its starting position, and the toy placed by hand on the marked spot, as close as possible to how it was placed during recording.
- **Success:** the toy fully inside the bowl and released within 45 seconds, with no human contact with either arm.
- **Failure types:** grasp missed, dropped during carry, missed the bowl, timed out, or other (with a note). A trial stopped for safety is "other: safety stop".
- **Keys (runner):** `n` ends a trial early only after a success, or when a failure is certain (logged as `ended_early`; the outcome is the operator's). `r` (void and re-run) only for a setup mistake, such as the toy on the wrong spot; the voided attempt is still listed with its reason. A policy failure is never voided. `q` stops the run; the arm returns to its start pose first.
- **Held fixed:** both camera positions (the `front` view matched to project 01's evaluation view, `results/serving_dry_run.md`), the evening lighting with the blinds closed, the bowl on its outline, the three spots, the toy, the calibration files, and the speed cap.

## Before the session

Camera indexes confirmed, the `front` view compared with project 01's evaluation view (`outputs/p04_reference_front_eval.png`, local), front brightness within the earlier evaluations' range (about 118 to 137; the practice trials measured 87 to 97), and a 3-trial practice round for SmolVLA at threshold 0.25 (not counted; pass: empty-queue steps under about 5%, nothing unsafe). Results in the session conditions below.

## Schedule: six runs of 10, two evenings

Each condition has one block on each evening, in a mirrored order, so neither evening (light, operator fatigue, motor warmth) favors a condition. This replaces the planned single session after the first attempt was abandoned (see the end of this file, and `DECISIONS.md`, 2026-11-30).

| Evening | Run | Condition | Block | Trials | Recording (private) |
|---|---|---|---|---|---|
| 1 | 1 | SmolVLA 0.5 | 1 | 1 to 10 | `causalerror/p04_eval2_smolvla_t050_b1` |
| 1 | 2 | ACT 0.5 | 1 | 1 to 10 | `causalerror/p04_eval2_act_t050_b1` |
| 1 | 3 | SmolVLA 0.25 | 1 | 1 to 10 | `causalerror/p04_eval2_smolvla_t025_b1` |
| 2 | 4 | SmolVLA 0.25 | 2 | 11 to 20 | `causalerror/p04_eval2_smolvla_t025_b2` |
| 2 | 5 | ACT 0.5 | 2 | 11 to 20 | `causalerror/p04_eval2_act_t050_b2` |
| 2 | 6 | SmolVLA 0.5 | 2 | 11 to 20 | `causalerror/p04_eval2_smolvla_t050_b2` |

Trial log: `outputs/p04_eval2_trials.jsonl`. At the start of each evening: the follower power-cycled and its cables reseated, the `front` view and brightness checked against project 01's evaluation view.

**Voids:** `r` only for a setup mistake found before the policy moves (in practice, within the first second or two). Once the policy is moving, the trial runs to a success, a certain failure, or 45 seconds. The operator stands out of the light for the whole trial, so no shadow falls on the scene mid-trial.

**If the follower disconnects mid-run:** the trials already finished count; the interrupted trial is voided as a hardware disconnect; the run's remaining trials are re-run with `--start_trial=<next trial>` into a new recording with `_r2` added to its name. Every recording is listed below.

## Session conditions (to fill)

| Check | Value |
|---|---|
| Dates (evening 1, evening 2) | TO FILL |
| Git commit | TO FILL |
| Camera indexes | TO FILL |
| `front` view against project 01's evaluation view | TO FILL |
| Front brightness before trial 1 | TO FILL |
| Lighting | TO FILL (target: evening, blinds closed, room light) |
| Bowl on its outline, spots taped, no recalibration | TO FILL |
| Practice round at 0.25 | 2026-11-27, before the first attempt: 3 trials (`causalerror/p04_dryrun_smolvla_t025`), empty-queue steps 4.8% (pass: under about 5%), nothing unsafe; outcomes 1/3. Same config and code path as the counted runs |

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

## Abandoned first session (2026-11-27 to 2026-11-28; not counted)

The first attempt at this evaluation was abandoned and restarted from trial 1 for all three conditions (`DECISIONS.md`, 2026-11-30): runs 1 and 2 ran on the evening of 2026-11-27, run 3 the next morning, and run 3 stopped at a follower disconnect. Its results are reported here in full; they are not counted in the results above. Code: git commit `cf94b90`; settings as above; front brightness 117 to 129 over the runs.

**Voids:** five attempts were voided 21 to 43 seconds into a trial. The operator's reason: shadows on the scene. In the recordings the setup at the start of each looks correct (toy on its spot, bowl in place), each shows the policy pushing, fumbling, or dropping the toy before the void, and the `front` camera's overall brightness stays in the range of the other trials, so the shadows cannot be confirmed or ruled out from the data. Both counts are given: counting each trial's first attempt (a voided attempt as a failure), and accepting the voids.

| Run, condition | Recording | First attempts | Voids accepted |
|---|---|---|---|
| 1, SmolVLA 0.5, trials 1 to 10 | `causalerror/p04_eval_smolvla_t050_b1` (12 episodes, private) | 1/10 | 2/10 |
| 2, ACT 0.5, trials 1 to 10 | `causalerror/p04_eval_act_t050_b1` (13 episodes, private) | 6/10 | 8/10 |
| 3, SmolVLA 0.25, trials 1 to 5 | `causalerror/p04_eval_smolvla_t025_b1` (local only, see below) | not reported | not reported |

Run 1, SmolVLA 0.5 (operator's notes):

| Trial | Spot | First attempt | Voids accepted | Notes | Episodes |
|---|---|---|---|---|---|
| 1 | A | Failure | Failure | Jerky; almost grasped; displaced the toy; hesitated to grasp | 0 |
| 2 | B | Failure | Failure | Could not lift the arm for 10 s; displaced the toy while grasping | 1 |
| 3 | C | Failure | Failure | Much jerk; could not grasp, seemed to aim for the toy's feet. A first attempt voided at 0.0 s (a key press at the start; nothing recorded) | 2 |
| 4 | A | Failure (voided at 31 s, toy pushed off its spot) | Success (third attempt, 27 s) | Second attempt voided at 43 s (toy pushed back toward the arm). Third attempt: "reset position twice; grasped; hesitated while releasing" | 3, 4, 5 |
| 5 | B | Failure | Failure | Could not position the wrist to grasp; slow movements, adjustments | 6 |
| 6 | C | Failure | Failure | Much jerk; tried grasping 3 times; could not ("depth perception issue") | 7 |
| 7 | A | Failure | Failure | Displaced the toy while grasping; much jerk (wrist opening and arm position) | 8 |
| 8 | B | Failure | Failure | Slow, jerky movements; hesitated a lot while releasing; did not release | 9 |
| 9 | C | Failure | Failure | Jerky; tried grasping several times; jerky movement toward the bowl | 10 |
| 10 | A | Success (42 s) | Success | Stiff and jerky; hesitated while releasing | 11 |

Run 2, ACT 0.5 (operator's notes):

| Trial | Spot | First attempt | Voids accepted | Notes | Episodes |
|---|---|---|---|---|---|
| 1 | A | Success (18 s) | Success | "Great" | 0 |
| 2 | B | Success (22 s) | Success | Good alignment and positioning | 1 |
| 3 | C | Failure | Failure | Grasped well; hesitated three times while releasing; released outside the bowl; jerky afterwards | 2 |
| 4 | A | Failure (voided at 22 s, toy knocked off its spot) | Success (36 s) | Second attempt: tried grasping many times, then completed the task | 3, 4 |
| 5 | B | Failure (voided at 30 s, toy pushed sideways) | Success (26 s) | Second attempt: "closes itself nicely" | 5, 6 |
| 6 | C | Success (37 s) | Success | Hesitated to release; took the toy back toward the start; released it, grasped it again, and placed it | 7 |
| 7 | A | Success (31 s) | Success | Hesitated 3 to 4 times before releasing | 8 |
| 8 | B | Success (21 s) | Success | "Nice" | 9 |
| 9 | C | Failure (voided at 25 s, toy lifted then dropped near the base) | Failure | Second attempt: grasped by the feet; toy ended half inside, half outside the bowl (not a success under the rule) | 10, 11 |
| 10 | A | Success (19 s) | Success | "Nice" | 12 |

Run 3, SmolVLA 0.25 (2026-11-28 morning): trials 1 to 5 completed (trials 1 and 4 ended early at 24 and 26 s; 2, 3, and 5 timed out); the operator's outcomes are not reported, as the session was abandoned. The follower disconnected at the start of trial 6 (`ConnectionError: Failed to sync read 'Present_Position' on ids=[1, 2, 3, 4, 5, 6] ... There is no status packet!`, as in project 03). The runner saved the trial's single frame as an episode, and LeRobot 0.6.0's finalize step then failed, so the recording has no episode index and was not pushed. Its data and both videos (5,541 frames each) are complete and kept locally. The runner now drops an interrupted trial with under 1 s of frames (git commit TO FILL).
