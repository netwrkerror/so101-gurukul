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
| Dates (evening 1, evening 2) | 2026-11-30 (runs 1 to 3); 2026-12-02 (runs 4 to 6) |
| Git commit | `f029d2f` (both evenings) |
| Camera indexes | `wrist` 0, `front` 1 (evening 1: both recorded as expected) |
| `front` view against project 01's evaluation view | Evening 1: the camera had moved since the last session (arm about 55 px right and 40 px lower at 640x480); re-aimed with a live overlay until the arm, table edge, and bowl overlapped within a few pixels, then left untouched. Evening 2: the arm appeared about 20 to 25 px right of the reference while the table edge and bowl roughly matched; after a check with the live overlay (base block and table edge as the guide) and settling the arm's rest pose, everything overlapped within a few pixels |
| Front brightness before trial 1 | Evening 1: 113.7; evening 2: 111.0 (reference frame 122.2; both slightly below the 118 to 137 target) |
| Lighting | Both evenings: blinds closed, room light, as project 01's to 03's evaluations (operator) |
| Bowl on its outline, spots taped, no recalibration | Yes, both evenings (operator) |
| Practice round at 0.25 | 2026-11-27, before the first attempt: 3 trials (`causalerror/p04_dryrun_smolvla_t025`), empty-queue steps 4.8% (pass: under about 5%), nothing unsafe; outcomes 1/3. Same config and code path as the counted runs |

## Trials (to fill)

Outcomes and notes as reported by the operator after each run; failure types assigned from those notes (timed out: never completed a grasp attempt). Success times are the trial's duration when ended with `n`, an upper bound. Recordings are under `causalerror/`, private. One table per condition, trials 1 to 20.

### SmolVLA, threshold 0.5

| Trial | Spot | Outcome | Failure type | Notes | Recording, episode |
|---|---|---|---|---|---|
| 1 | A | Failure | Grasp missed | Much jerky movement; displaced the toy | `p04_eval2_smolvla_t050_b1`, 0 |
| 2 | B | Failure | Timed out | Hesitant, jerky; could not move the arm toward the toy | `..._t050_b1`, 1 |
| 3 | C | Failure | Grasp missed | Tried grasping the toy's feet several times | `..._t050_b1`, 2 |
| 4 | A | Success (25 s) |  | Good adjustment and alignment | `..._t050_b1`, 3 |
| 5 | B | Failure | Timed out | As trial 2 | `..._t050_b1`, 4 |
| 6 | C | Failure | Grasp missed | As trial 3 | `..._t050_b1`, 5 |
| 7 | A | Failure | Other: carried the toy back toward the start and dropped it outside the bowl | Hesitated while releasing | `..._t050_b1`, 6 |
| 8 | B | Failure | Timed out | As trials 2 and 5 | `..._t050_b1`, 7 |
| 9 | C | Failure | Grasp missed | As trials 3 and 6 | `..._t050_b1`, 8 |
| 10 | A | Failure | Grasp missed | Re-run after a disconnect at the trial's start (first attempt dropped at 0.1 s). Almost grasped; displaced the toy; then rested at the start pose without lifting | `..._t050_b1_r2`, 0 |
| 11 | B | Failure | Timed out | Stayed in the same position; did not try to grasp | `p04_eval2_smolvla_t050_b2`, 0 |
| 12 | C | Failure | Other: grasped by the feet, moved toward the bowl, returned to the start pose without releasing | Much jerky movement | `..._t050_b2`, 1 |
| 13 | A | Success (25 s) |  | Slow movement | `..._t050_b2`, 2 |
| 14 | B | Failure | Timed out | As trial 11, but kept drifting toward spot A and near the start pose | `..._t050_b2`, 3 |
| 15 | C | Failure | Grasp missed | Tried grasping several times; closed on air, moved toward the bowl, came back | `..._t050_b2`, 4 |
| 16 | A | Success (31 s) |  | Hesitated to grasp and to release | `..._t050_b2`, 5 |
| 17 | B | Failure | Timed out | As trial 14 | `..._t050_b2`, 6 |
| 18 | C | Failure | Grasp missed | Tried grasping several times; much jerky movement | `..._t050_b2`, 7 |
| 19 | A | Failure | Grasp missed | Almost grasped; displaced the toy; kept adjusting, slow and jerky | `..._t050_b2`, 8 |
| 20 | B | Failure | Timed out | As trial 14 | `..._t050_b2`, 9 |

### ACT S1, threshold 0.5

| Trial | Spot | Outcome | Failure type | Notes | Recording, episode |
|---|---|---|---|---|---|
| 1 | A | Success (16 s) |  | Good | `p04_eval2_act_t050_b1`, 0 |
| 2 | B | Success (20 s) |  | Good | `..._act_t050_b1`, 1 |
| 3 | C | Failure | Missed the bowl | Grasped; hesitated to release; dropped the toy outside, near its spot | `..._act_t050_b1`, 2 |
| 4 | A | Success (16 s) |  | Good | `..._act_t050_b1`, 3 |
| 5 | B | Success (19 s) |  | Good | `..._act_t050_b1`, 4 |
| 6 | C | Failure | Missed the bowl | Hesitated at the bowl; tried releasing twice; the toy ended outside with its feet inside (not fully inside) | `..._act_t050_b1`, 5 |
| 7 | A | Failure | Grasp missed | Almost grasped; displaced the toy; readjusted to grasp | `..._act_t050_b1`, 6 |
| 8 | B | Success (19 s) |  | Good | `..._act_t050_b1`, 7 |
| 9 | C | Failure | Other: grasped, released early, displaced the toy |  | `..._act_t050_b1`, 8 |
| 10 | A | Failure | Grasp missed | Displaced the toy while grasping; much jerky movement at the start pose afterwards | `..._act_t050_b1`, 9 |
| 11 | B | Success (19 s) |  | Adjusted the wrist and arm precisely | `p04_eval2_act_t050_b2`, 0 |
| 12 | C | Failure | Grasp missed | Displaced the toy while grasping; retried several times | `..._act_t050_b2`, 1 |
| 13 | A | Success (25 s) |  | Hesitated to release | `..._act_t050_b2`, 2 |
| 14 | B | Success (20 s) |  | Good | `..._act_t050_b2`, 3 |
| 15 | C | Failure | Grasp missed | As trial 12, with much shaky, jerky movement | `..._act_t050_b2`, 4 |
| 16 | A | Success (19 s) |  | Good | `..._act_t050_b2`, 5 |
| 17 | B | Failure | Other: released the toy between the spot and the bowl | Grasped by the feet; almost placed it in the bowl; brought it back toward the middle, tried again, released it on the way | `..._act_t050_b2`, 6 |
| 18 | C | Failure | Dropped during carry | Grasped by the feet; dropped in flight; tried again; returned to the start pose and stalled while rising | `..._act_t050_b2`, 7 |
| 19 | A | Success (22 s) |  |  | `..._act_t050_b2`, 8 |
| 20 | B | Failure | Grasp missed | Displaced the toy while lifting, three times, readjusting each time; moved toward the bowl without it | `..._act_t050_b2`, 9 |

### SmolVLA, threshold 0.25

| Trial | Spot | Outcome | Failure type | Notes | Recording, episode |
|---|---|---|---|---|---|
| 1 | A | Success (23 s) |  | Good; hesitated while releasing | `p04_eval2_smolvla_t025_b1`, 0 |
| 2 | B | Failure | Grasp missed | Moved first toward the middle, then turned toward the toy; displaced it while grasping | `..._t025_b1`, 1 |
| 3 | C | Failure | Grasp missed | Stiff, jerky; tried grasping several times, approaching from spot B's direction | `..._t025_b1`, 2 |
| 4 | A | Success (24 s) |  | Jerky; hesitated while releasing | `..._t025_b1`, 3 |
| 5 | B | Failure | Timed out | Moved first toward spot A, then readjusted toward the toy; spent the time adjusting, no grasp | `..._t025_b1`, 4 |
| 6 | C | Failure | Grasp missed | Jerky; tried to grasp the feet several times | `..._t025_b1`, 5 |
| 7 | A | Success (21 s) |  | Jerky at the start | `..._t025_b1`, 6 |
| 8 | B | Failure | Timed out | As trial 5 | `..._t025_b1`, 7 |
| 9 | C | Failure | Grasp missed | As trial 6; displaced the toy | `..._t025_b1`, 8 |
| 10 | A | Success (19 s) |  | Good | `..._t025_b1`, 9 |
| 11 | B | Failure | Grasp missed | Adjusted the wrist and arm several times; could not grasp | `p04_eval2_smolvla_t025_b2`, 0 |
| 12 | C | Failure | Grasp missed | Moved toward the bowl without the toy, as if it had grasped, 4 times | `..._t025_b2`, 1 |
| 13 | A | Success (23 s) |  | Much jerky movement; hesitated to lift at first | `..._t025_b2`, 2 |
| 14 | B | Failure | Timed out | Hesitated to lift for about 5 s; then stuck half-open near spot B | `..._t025_b2`, 3 |
| 15 | C | Failure | Grasp missed | Almost grasped; kept closing short of the toy and moving toward the bowl without it ("depth perception") | `..._t025_b2`, 4 |
| 16 | A | Failure | Grasp missed | Displaced the toy while lifting; readjusted; almost grasped; then jerky movements | `..._t025_b2`, 5 |
| 17 | B | Failure | Timed out | Jerky, stiff; as if stuck; stayed in place | `..._t025_b2`, 6 |
| 18 | C | Failure | Grasp missed | As trial 15 | `..._t025_b2`, 7 |
| 19 | A | Failure | Other: grasped and released the toy twice, then moved toward the bowl without it | Ended at the start pose with much jerky movement | `..._t025_b2`, 8 |
| 20 | B | Failure | Timed out | Re-run after a disconnect at the trial's start (first attempt dropped at 0.1 s). As trial 17 | `..._t025_b2_r2`, 0 |

## Voided, interrupted, and practice recordings (not counted)

| Recording | Episodes | Reason |
|---|---|---|
| `causalerror/p04_eval2_smolvla_t050_b1` | trial 10's first attempt (not saved) | Follower disconnected 0.1 s into trial 10 (`ConnectionError ... There is no status packet!`); the runner dropped the fraction of a second; trial 10 re-run in `..._b1_r2` |
| `causalerror/p04_eval2_smolvla_t025_b2` | trial 20's first attempt (not saved) | Follower disconnected 0.1 s into trial 20, the run's 10th trial; dropped by the runner; trial 20 re-run in `..._b2_r2` |

## Results

| Condition | Block 1 (evening 1) | Block 2 (evening 2) | Total | 95% interval (Wilson) |
|---|---|---|---|---|
| SmolVLA, threshold 0.5 | 1/10 | 2/10 | **3/20** | 5% to 36% |
| ACT S1, threshold 0.5 | 5/10 | 5/10 | **10/20** | 30% to 70% |
| SmolVLA, threshold 0.25 | 4/10 | 1/10 | **5/20** | 11% to 47% |

Exact tests (Fisher, two-sided):

- **SmolVLA 0.5 against ACT 0.5 (main, like for like): p = 0.041.** ACT succeeded more often. This is the one comparison declared as the main result before the session; with 20 trials each, the size of the gap is uncertain (the intervals overlap), but chance alone is unlikely to explain it.
- **SmolVLA 0.25 against SmolVLA 0.5 (like for like): p = 0.70.** No measurable difference between the two serving settings.
- **SmolVLA 0.25 against ACT 0.5 (not like for like: ACT was not run at 0.25): p = 0.19.**

By spot:

| Condition | Spot A (7) | Spot B (7) | Spot C (6) |
|---|---|---|---|
| SmolVLA 0.5 | 3/7 | 0/7 | 0/6 |
| ACT 0.5 | 5/7 | 5/7 | 0/6 |
| SmolVLA 0.25 | 5/7 | 0/7 | 0/6 |

- **Every SmolVLA success (8 of 8, both settings) was at spot A.** At B it mostly never grasped: it hesitated, stayed in place, or drifted toward spot A or the start pose (12 of its 14 B trials timed out). At C it closed short of the toy or on its feet, sometimes moving to the bowl empty-handed (the operator's "depth perception").
- **Spot C: 0/18 across all three conditions.** ACT grasped at C in several trials but released outside the bowl, dropped the toy, or lost the grasp.
- **ACT at B: 5/7,** against SmolVLA's 0/14 there.

Serving, per run (client metrics; 30 Hz held throughout, 33.4 ms per step):

| Run | Steps | Empty-queue steps | Deadline misses | Chunks received |
|---|---|---|---|---|
| 1, SmolVLA 0.5, trials 1 to 9 | 11,530 | 1.3% | 7 | 699 |
| 1, re-run of trial 10 | 1,346 | 10.3% (the arm sat still; see below) | 2 | 49 |
| 2, ACT 0.5 | 9,409 | 0.8% | 3 | 304 |
| 3, SmolVLA 0.25 | 10,698 | 2.0% | 7 | 461 |
| 4, SmolVLA 0.25, trials 11 to 19 | 11,466 | 1.6% | 3 | 486 |
| 4, re-run of trial 20 | 1,347 | 1.2% | 2 | 60 |
| 5, ACT 0.5 | 9,884 | 1.0% | 3 | 339 |
| 6, SmolVLA 0.5 | 12,444 | 1.3% | 3 | 750 |

The queue rarely ran dry, so the policies were not waiting on inference. The trial-10 re-run's 10% comes from the arm sitting at rest: the server skips observations that barely change, as in the shadow sessions.

## Notes and limitations

- **20 trials per condition:** the intervals are wide. The main comparison is measurable at the 5% level; the two SmolVLA settings are not distinguishable.
- **The offline metric did not predict this.** SmolVLA was closer to the operator's actions on the held-out test set (step 4: body error 5.79 against 7.06 degrees over the first second), yet succeeded less often on the arm. As in project 03, imitation error on recorded frames is not task success.
- **Each policy trained as recommended,** not with equal compute (SmolVLA: 20,000 steps at batch 64; ACT: project 01's run 4).
- **Served, not in-process:** both through project 02's policy server with early chunk requests. ACT's earlier results (10/20 in-process, project 01; 9/20 served without early requests, project 02) are from other sessions and settings, so they are not compared directly; this run's ACT result happens to equal project 01's.
- **Front brightness** was slightly below the target range on both evenings (113.7 and 111.0, against 118 to 137).
- **Two follower disconnects,** both at the start of a run's 10th trial, after 7 to 8 minutes of running; each trial was re-run in a separate recording. No trial was cut short while the policy was moving.
- **Not blind:** the operator knew which policy was running. Outcomes follow the written success rule; failure types were assigned from the operator's notes.
- **An abandoned first attempt** (below) is reported in full and not counted; its direction was the same (SmolVLA 0.5: 1/10 to 2/10; ACT: 6/10 to 8/10).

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

Run 3, SmolVLA 0.25 (2026-11-28 morning): trials 1 to 5 completed (trials 1 and 4 ended early at 24 and 26 s; 2, 3, and 5 timed out); the operator's outcomes are not reported, as the session was abandoned. The follower disconnected at the start of trial 6 (`ConnectionError: Failed to sync read 'Present_Position' on ids=[1, 2, 3, 4, 5, 6] ... There is no status packet!`, as in project 03). The runner saved the trial's single frame as an episode, and LeRobot 0.6.0's finalize step then failed, so the recording has no episode index and was not pushed. Its data and both videos (5,541 frames each) are complete and kept locally. The runner now drops an interrupted trial with under 1 s of frames (git commit `f029d2f`).
