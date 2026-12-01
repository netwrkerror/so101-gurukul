# Decisions

Dated log of real choices and the reasons for them. Newest entry last.

## 2026-10-11: uv environment, LeRobot pinned to LeLab's commit

**Decision:** The repo environment is a uv project on Python 3.12 (`>=3.12,<3.13`). LeRobot is pinned to git commit `30da8e687a6dfc617fcd94afc367ac7071c376ce` (tag v0.6.0) with extras `core-scripts`, `feetech`, `training`. `pyproject.toml` and `uv.lock` are committed.

**Why:**

- LeLab was installed as a uv tool and resolved LeRobot to this commit with these extras. The arms were set up and calibrated through LeLab, so matching it keeps calibration and motor code identical between the two environments.
- A commit hash cannot move; a tag can.
- uv is already on the machine and writes a lockfile with hashes.
- Python is capped below 3.13 to match LeLab's interpreter (3.12.13).

**Locked versions:** torch 2.11.0, torchvision 0.26.0, torchcodec 0.11.1 on macOS arm64, identical to LeLab's. No extra constraints were needed. The lock also carries a Linux fork with torch 2.11.0+cu128 and torchvision 0.26.0+cu128 from the PyTorch cu128 index, which has not been installed or tested.

**Dropped:** conda and plain pip with a requirements file (no lock with hashes, a second tool to maintain).

**Notes:** This machine had an x86_64 Homebrew uv (0.11.21) ahead of the arm64 uv (0.12.0) on PATH, because Homebrew here is the Intel install under `/usr/local`. The Homebrew uv was uninstalled. `required-version = ">=0.12.0"` stays as a guard against an older uv building the environment.

**Known warning:** On macOS, `opencv-python-headless` and `av` each bundle `libavdevice`, so every LeRobot CLI call prints an `objc` duplicate-class warning. LeLab's environment has the same duplicate. Left as is to stay matched to LeLab; to be checked at the first camera test.

## 2026-10-17: Project 01 task, cameras, and the first dataset

**Decision:** Project 01's task is picking up a stuffed toy and dropping it into a bowl at a fixed position. The toy starts from one of three spots (A, B, C). The dataset is `causalerror/so101-toy-to-bowl` (private; LeLab named it `so101-toy-to-bowl_20261017_130943`, renamed on the Hub the same day): 45 episodes, 15 per spot, recorded in LeLab with two cameras, `wrist` (Seeed, on the gripper) and `front` (Logitech, fixed in front, raised and angled down), both 640x480 at 30 fps.

**Why:**

- A puzzle cube was the planned object, but it was hard to grasp reliably during practice. The soft toy is more forgiving of a slightly off grasp. Dropped: the puzzle cube.
- The bowl stays fixed so the policy only has to handle where the toy starts, not where to drop it. Varying the bowl is left for later.
- Three spots with 15 episodes each give even coverage, and evaluation uses the same spots.
- Two views: the wrist camera sees the grasp up close, and the fixed front camera sees where the toy, bowl, and arm are. The front camera was first at table height, seeing the table almost edge-on; it was raised and angled down, and a laptop screen and a framed photo were moved out of its view.
- Cameras are named by viewpoint, not device, because the names become the dataset's image keys (`observation.images.wrist`, `observation.images.front`).

**Deviation from plan:** The brief planned to record from this repo with a committed config. The dataset was recorded in LeLab instead, so its settings have to be written down separately (project 01, step 3).

## 2026-10-17: FFmpeg 8 from Apple Silicon Homebrew for torchcodec

**Decision:** Install the Apple Silicon Homebrew in `/opt/homebrew` and `ffmpeg@8` from it, and set `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/opt/ffmpeg@8/lib` in the shell profile. Homebrew's default `ffmpeg` (9.0.2) stays installed.

**Why:**

- Opening the dataset with `lerobot-dataset-viz` failed with "Could not load libtorchcodec". LeRobot decodes videos with torchcodec, which does not bundle FFmpeg and loads it from the system. There was no FFmpeg on the machine.
- The only Homebrew was the Intel one under `/usr/local`, running under Rosetta. Its libraries are x86_64 and cannot be loaded by the arm64 Python, and Rosetta is being phased out. torchcodec's library is built to look in `/opt/homebrew/opt/ffmpeg/lib`, the Apple Silicon Homebrew location.
- Homebrew's default `ffmpeg` is now 9 (`libavutil.61`). torchcodec 0.11.1 supports FFmpeg 4 to 8 (up to `libavutil.60`), so FFmpeg 9 still failed to load.
- `ffmpeg@8` (8.1.3) is keg-only, so it does not replace FFmpeg 9 and is not in torchcodec's search path. The fallback library path points torchcodec at it without overriding any library that is otherwise found.

**Result:** `import torchcodec.decoders` succeeds with the variable set.

**Dropped:**

- Upgrading torchcodec: LeRobot 0.6.0 requires `torchcodec<0.12`, so it would break the pin.
- PyAV as the decoding backend: training accepts `--dataset.video_backend=pyav`, but `lerobot-dataset-viz` has no such option.
- `brew link --force ffmpeg@8`: it would conflict with the linked FFmpeg 9, and torchcodec does not search the linked location anyway.

**Notes:** This is a system dependency outside `uv.lock`; the README setup lists it.

## 2026-10-17: Project 01 workspace marks

**Decision:** The three toy start spots (A, B, C) and the bowl's outline are taped on the table. The spots were checked against the first `front` frame of episodes 0, 14, and 29 in `lerobot-dataset-viz`.

**Why:** Evaluation has to start the toy where it started in the recorded episodes, with the bowl where it was, or the result is not comparable with the training data. The bowl was pushed by `shishya` during some recording attempts and put back on its outline each time, so the outline is the reference for evaluation too.

## 2026-10-17: Project 01 evaluation time limit raised to 45 seconds

**Decision:** An evaluation trial succeeds if the toy is in the bowl and released within 45 seconds, up from the 30 seconds in the approved brief.

**Why:** The recorded demonstrations last 11.6 to 30.1 seconds (mean 19.2, median 18.3). The longest, episode 39, is over 30 seconds, and four more are between 26 and 28.5. A 30-second limit would fail a policy for being as slow as the demonstrations, which measures speed rather than whether the task was learned. 45 seconds is the recording episode limit and about 1.5 times the slowest demonstration.

**Notes:** Decided from the demonstration lengths only, before any training or evaluation.

## 2026-10-17: Train project 01 on all 45 episodes

**Decision:** The ACT policy is trained on all 45 episodes of `causalerror/so101-toy-to-bowl` at revision `c6319da870f16f94db98e029ca0f4f654d585970`. No episode is excluded.

**Why:** Every episode was reviewed in `lerobot-dataset-viz` and marked `ok`: correct start spot, bowl on its outline, toy ends in the bowl, no hand in the `front` view, both feeds smooth, no failed attempt kept. Replaying episode 0 on `shishya` reproduced the demonstrated motion. See `projects/01-baseline-act/results/dataset_inspection.md`.

## 2026-10-17: No W&B logging for project 01 training

**Decision:** Project 01 trains with Weights & Biases logging off (LeRobot's default). Training metrics come from LeRobot's own log, saved to a gitignored file per run, and the key numbers go into `projects/01-baseline-act/results/training_runs.md`.

**Why:**

- W&B sends training metrics to an outside service and needs another account. Nothing in project 01 needs that: there is one run at a time, on one machine.
- LeRobot already prints the loss, gradient norm, and timing at a fixed interval, which is enough to plot a loss curve afterwards.
- Project 02 is about observability. Choosing a metrics stack belongs there, where it can cover training and serving together, rather than adopting one now by default.

**Revisit:** in project 02, or earlier if comparing several training runs side by side becomes painful from logs alone.

## 2026-10-17: Project 01 full training on Hugging Face Jobs, pending a cloud check

**Decision:** The full ACT training run moves from the Mac to Hugging Face Jobs, flavor `a10g-large` (1x A10G 24 GB, 12 vCPU, $1.50/hour), using LeRobot's built-in job support. The container image is pinned by digest: `huggingface/lerobot-gpu@sha256:fc48db80c040cfbc33e0a481e351b042a77422c527e5150138c354e4774e471f`. This holds only if a 50-step cloud check passes, including loading its checkpoint with local LeRobot 0.6.0.

**Why:**

- On the Mac, batch 8 runs at 0.95 s per step, so LeRobot's default 100,000 steps would take about 26 hours. Batch 32 does not fit in 24 GB of unified memory (run 2).
- A cloud GPU frees the Mac and rehearses the cloud workflow already planned for SmolVLA.
- `a10g-large` over `a10g-small`: the same GPU with 12 vCPUs instead of 4, because video decoding for each sample runs on the CPU.
- LeRobot creates the job's model repo as private.

**Version mismatch:** The image's only tags are `latest` and a pull-request build. Its build metadata shows it is built from LeRobot's source at build time; the `pyproject.toml` in the image says LeRobot 0.6.2, with torch 2.11.0, torchvision 0.26.0, and torchcodec 0.11.1, the same as this repo. This repo pins LeRobot 0.6.0, which is what evaluation uses. Pinning the digest keeps the check and the full run on identical code; the cloud check tests whether a 0.6.2 checkpoint loads in 0.6.0.

**If the check fails:** train locally on the Mac (batch 8, 100,000 steps, about 26 hours), or plan a LeRobot upgrade as its own decision.

**Check result (same day):** passed (run 3 in `projects/01-baseline-act/results/training_runs.md`). 0.16 s per step on `a10g-large`, loss within 1% of the Mac's at every logged step. The checkpoint loads in local 0.6.0 and predicts an action, with one conversion: remove `"dtype": null` from the downloaded `config.json`, a field 0.6.2 adds and 0.6.0 does not know. The decision stands, and evaluation will use a local copy of the final model converted this way.

## 2026-10-18: Project 01 evaluation settings

**Decision:** Evaluate with `lerobot-rollout` in episodic mode (`configs/eval_act.json`): 20 trials of up to 45 seconds, 30-second resets with the arm returning to its starting position, every trial recorded to the private dataset `causalerror/rollout_act_so101_toy_to_bowl_eval`, and a per-joint speed cap on the follower (`max_relative_target`). A 2-trial dry run (`configs/eval_act_dryrun.json`, private dataset `..._dryrun`) comes first and is not counted.

**Speed cap:** the cap limits, at each control step, how far the commanded position may be from the joint's current position, in degrees (gripper: its 0 to 100 scale). The values are about 1.5 times the largest leader-to-follower gap in the 25,876 recorded frames, rounded up to a multiple of 5, so no demonstrated motion would be clipped:

| Joint | Recorded median | p99 | max | Cap |
|---|---|---|---|---|
| shoulder_pan | 0.48 | 11.47 | 20.62 | 35 |
| shoulder_lift | 2.02 | 19.69 | 26.99 | 45 |
| elbow_flex | 2.20 | 20.31 | 29.98 | 45 |
| wrist_flex | 1.05 | 8.35 | 17.14 | 30 |
| wrist_roll | 0.44 | 5.71 | 15.03 | 25 |
| gripper | 0.64 | 20.10 | 45.43 | 70 |

**Why:**

- This is the first time the arm moves under a policy, and LeRobot sets no cap by default. The cap stops a sudden jump far outside anything demonstrated, without changing normal behavior.
- Recording every trial keeps video evidence for each outcome next to the model and dataset, private like them.
- 30 seconds of reset is enough to note the outcome and place the toy on the next spot.

**Notes:** The gripper's large gap comes from grasping: the leader closes further than the follower can while the toy is between its fingers.

## 2026-10-18: Evaluate project 01 in the current lighting

**Decision:** The 20 counted trials run in the current lighting (blinds closed, evening or room light), not the recording's (open blinds, daylight around 1 pm). This departs from the brief, which lists lighting among the conditions held fixed between recording and evaluation.

**Why:** Chosen to evaluate now rather than wait for matching daylight. Both dry-run trials at spot A in this lighting succeeded, so the policy is not obviously broken by it.

**Consequence:** The evaluation is not fully like for like with the training data. The result is reported with this condition stated, and a lower success rate than the policy would get in recording-matched light cannot be ruled out. Two dry-run successes at one spot are too few to show the lighting has no effect. Evaluating again in matched light remains an option for later.

**Also changed since recording:** tape marks for the three spots and the bowl outline are now visible in the `front` view. The Intel Homebrew is still installed and should be retired separately.

## 2026-10-19: Project 02 metrics with prometheus_client, traces later

**Decision:** Project 02 instruments the policy server and robot client with `prometheus_client`, scraped by Prometheus and shown in Grafana. OpenTelemetry traces are deferred to a later step.

**Why:** A deliberate choice for simplicity. `prometheus_client` is the smallest dependency that gives Prometheus metrics, and metrics alone answer project 02's questions: loop rate, deadline misses, queue depth, and latency.

**Dropped, for now:** instrumenting through the OpenTelemetry metrics API with a Prometheus exporter. That would let traces be added later without touching the metric code. The accepted cost of choosing `prometheus_client` is that adding traces later means adding OpenTelemetry instrumentation then, and possibly moving the metrics onto it.

## 2026-10-19: Project 02 evaluates in project 01's evaluation lighting

**Decision:** Project 02's 20-trial evaluation runs in the same lighting as project 01's evaluation (blinds closed, evening or room light), not the recording's daylight.

**Why:** Project 02 measures what serving costs. Keeping the lighting the same as the 10/20 run makes serving the main change between the two evaluations.

## 2026-10-19: Project 02 async inference setup and client settings

**Decision:** Add LeRobot's `async` extra to the environment (`lerobot[core-scripts,feetech,training,async]`), which brings in `grpcio` and `matplotlib`, and serve the project 01 policy with LeRobot's own `policy_server` and `robot_client` from `lerobot.async_inference`, launched from committed configs in `projects/02-serving-observability/configs/`. Client settings:

| Setting | Value |
|---|---|
| `actions_per_chunk` | 100 |
| `chunk_size_threshold` | 0.0 |
| `aggregate_fn_name` | `latest_only` |
| `policy_device` | `mps` |
| `fps` | 30 |
| `robot.max_relative_target` | Project 01's per-joint cap |

**Why:**

- The client asks for a new chunk when its action queue falls to `chunk_size_threshold` of a chunk, and blends overlapping chunks with `aggregate_fn_name`. A threshold of 0 means a new chunk is requested only once the queue is empty, so chunks never overlap and are played out whole. That matches project 01's synchronous rollout, which keeps serving as the main difference between the two evaluations.
- The cost is a short pause at the end of each chunk while the next one is computed, as in project 01, where one step per chunk took about 51 ms. Project 02's metrics will measure it.
- The server binds to `localhost` only: it deserializes incoming data with `pickle`, which is unsafe for anything untrusted.

**Found in the source:** the stock `robot_client` has no trials, time limit, return to start, or recording, and it switches the motors off immediately when stopped. Project 02's step 3 adds a runner in `src/` for these, wrapping `RobotClient` without editing LeRobot.

## 2026-10-19: Project 02 client runner design

**Decision:** Evaluation through the server uses our own runner (`projects/02-serving-observability/src/runner.py`), which subclasses LeRobot's `RobotClient` instead of editing it, with an instrumented server (`src/server.py`) that subclasses `PolicyServer`. Metrics use `prometheus_client` (added to the environment), on localhost ports 9101 (client) and 9102 (server). The runner step now comes before the container step.

**What the runner adds:**

- **Trials:** a fixed A, B, C schedule; each trial has a 45-second limit and starts with the operator's key press.
- **Fresh starts:** before each trial, both sides are reset. The server's `Ready` call clears its state without reloading the model, and the client's queue and step counter are cleared.
- **The policy paused between trials,** so the toy is reset next to a still arm.
- **Safe stops:** after every trial, and on quit or Ctrl+C, the arm moves back to the session's start pose in a straight line over 3 seconds, under the speed cap. Only then does the client disconnect.
- **Trial log:** one JSON line per trial in `outputs/p02_trials.jsonl`. Outcomes follow the arrow-key rules: `n` after a success, `r` voids a setup mistake, a timeout is a failure. Failure types are added afterwards, as in project 01.

**Behavior kept from the stock client:** the control loop sends queued actions and asks for a chunk under the same rule. The one change is that the observation is read once at the start of every step, to measure tracking error, and reused if a chunk is due; the stock client reads it only when sending.

**Added after the first real trials:** the runner waits between steps with LeRobot's `precise_sleep`, as `lerobot-rollout` does, instead of the stock client's `time.sleep`. With `time.sleep` the measured loop ran at about 27 Hz (mean period 36.9 ms; 2.7 ms of work per step), because sleeps overshoot by a few milliseconds on macOS. Project 01 ran at 30 Hz, so this keeps the control rate the same between the two evaluations.

**Why:**

- The stock client has no trials, time limit, or reset phase, and cuts motor power on Ctrl+C.
- In project 02's step 1 dry run, a stuck policy repeated the same motion about six times, and the toy had to be reset next to a moving arm.
- Running the runner before the container means every later arm run gets these safe stops.

**Dropped, for now:**

- **Recording trials to a dataset:** it needs an observation read and a saved frame every step, which may change loop timing; deferred until it can be measured.
- **Camera frame age:** LeRobot's camera interface does not expose frame timestamps.

## 2026-10-20: Project 02 evaluates with the native policy server

**Decision:** The counted evaluation through the served setup uses the native policy server (`src/server.py` with `uv`, policy on `mps`). The container (`projects/02-serving-observability/Dockerfile`) is kept as a validated deliverable, not used for evaluation.

**Why:** In shadow-mode measurements (`projects/02-serving-observability/results/latency_native_vs_container.md`), the containerized server took a mean of 344 ms per chunk against 88 ms natively, so the arm would wait about 0.36 s at every chunk boundary instead of about 0.09 s. Project 01 waited about 0.05 s. Using the container would add a large second difference from project 01, on top of serving itself. Docker on macOS cannot use the Apple GPU, so the container runs ACT on the CPU, inside Docker Desktop's virtual machine.

**Container details:**

- Built from the repo's `uv.lock` in two stages; the build stage has the compiler `evdev` needs.
- 7.69 GB, mostly torch's CUDA build and NVIDIA's libraries. On Linux the lock resolves torch to CUDA 12.8, so the same image would use an NVIDIA GPU on a Linux GPU machine. That is untested.
- Runs as a non-root user, with ports published on the host's loopback only and the model mounted read-only.
- `.dockerignore` is an allowlist, so `.env`, `outputs/`, and private files never reach the build.

**Dropped:** a separate CPU-only lock for a smaller image. It would be a second environment definition, and a torch build that differs from the one used everywhere else.

## 2026-10-20: Project 02 metrics stack

**Decision:** Prometheus (`prom/prometheus:v3.5.0`) and Grafana (`grafana/grafana:12.1.0`) run with Docker Compose from `projects/02-serving-observability/observability/`.

- **Scraping:** Prometheus scrapes the runner (9101) and the policy server (9102) every 2 seconds, through `host.docker.internal`, because the runner and server run natively on the Mac.
- **Ports:** both tools are published on `127.0.0.1` only.
- **Grafana setup:** the data source and the dashboard (`grafana/dashboards/gurukul.json`) are provisioned from files. The admin password comes from `GRAFANA_ADMIN_PASSWORD` in `.env`. Anonymous access and sign-up are off.
- **Alert rules:**
  - `ControlRateLow`: under 28 Hz for 10 seconds during a trial.
  - `ChunkRoundTripHigh`: the 90th percentile of the chunk round trip over 300 ms for 10 seconds.
- **Finer histogram buckets:** the latency buckets now step every 10 ms from 10 to 100 ms, then 125, 150, 200, 250, 300, 350, 400, 500 ms, and up, so percentiles in the measured range are reported more precisely.

**Why:**

- **The 2-second scrape interval:** a 45-second trial needs more than three samples; Prometheus's default is 15 seconds.
- **28 Hz:** training and project 01 ran at 30 Hz, and the `time.sleep` problem in step 2 showed up as about 27 Hz.
- **300 ms:** the native server's round trip averaged 103 ms and the containerized server's 379 ms (step 3), so the threshold separates the two.
- **Pinned versions:** reproducible, and released long enough ago to be stable.
- **Localhost only, and the password kept out of git,** following the repo's rules.

**Changed after the first dashboard sessions (2026-10-24):**

- **`ControlRateLow` false alarm.** It went pending at the start of every trial: the 10-second rate window still covered idle time, and the rate read as low as 1.0 Hz. It now applies only once the trial has been active for the last 12 seconds.
- **`ChunkRoundTripHigh` false alarm.** It fired early in a native session, because the session's first chunk was slow (the median briefly read 0.45 s) while the window held only one to three chunks. It now also requires at least 5 chunks in the window.
- **A warm-up request.** The runner now sends one throwaway observation before the first trial, so no trial pays the first-inference cost. The warm-up chunk is kept out of the round-trip metrics and reported separately as `gurukul_client_warmup_seconds`.
- **Finer loop-period buckets.** Prometheus estimates percentiles by interpolating within a bucket, so with edges at 33.3 and 36 ms, a true mean of 33.4 ms was shown as a p50 of about 34.7 ms. The buckets now step at 32, 33, 33.3, 33.5, 34, 35, and 36 ms, and the dashboard also plots the exact mean.

## 2026-10-24: Project 02 evaluation setup, fixed before the session

**Decision:** Project 02's counted evaluation runs project 01's final checkpoint through the native policy server and the trial runner, under project 01's protocol: 20 trials, the same spots, order, time limit, success rule, and failure types. Its result is reported next to project 01's 10/20, with the differences listed in `projects/02-serving-observability/results/evaluation.md`.

**Differences accepted, and why:**

- **Pause per chunk:** about 65 ms (about 2 steps) at each chunk boundary, against about 51 ms in project 01. Serving cannot avoid it without asking for chunks early, which changes chunk handling (step 5, part B).
- **A warm-up chunk** before trial 1, so no trial pays the cold-start cost.
- **Reset between trials** ends on the operator's key, not after a fixed 30 seconds. This affects only the time between trials, not the trials themselves.
- **No trial recordings:** recording is deferred until its cost to the control loop is measured. The trial log and metrics snapshots are the record.

**Keys:** the runner logs `n` as a success and a timeout as a failure. So unlike project 01, where two failed trials were ended early with the right arrow, every failure runs to the 45-second limit.

## 2026-10-24: Project 03 experimental design

**Decision:** Project 03 compares three training sets with ACT, using run 4's settings (100,000 steps, batch 8, seed 1000):

- **S1:** our 45 episodes, which is project 01's existing policy.
- **S2:** ours plus public SO-100/SO-101 episodes chosen with the Ray pipeline's scores.
- **S3:** ours plus the same number of public episodes chosen at random from the same compatible pool.

The S2 and S3 policies each get a 20-trial arm evaluation under project 01's protocol, with `lerobot-rollout`. All three are evaluated offline on about 9 new held-out test episodes (3 per spot). There is no success target.

**Why:**

- **The S3 control:** comparing S2 only with S1 would mix two effects, more data and better-chosen data. S3 holds the amount of extra data fixed, so S2 against S3 isolates the curation.
- **New test episodes:** taking test episodes from the existing 45 would shrink every training set and break the comparison with project 01.
- **Equal training compute:** the same step count is used for every set. It means fewer passes per episode on the larger sets, which is accepted and noted.
- **No success target:** with 20 trials per evaluation, only a large difference would be meaningful.

**Constraint found while planning:** LeRobot 0.6.0 cannot train on several datasets at once (`LeRobotMultiDataset is not currently implemented`), so S2 and S3 are each built as one merged dataset with `lerobot-edit-dataset`, which needs matching features.

## 2026-10-25: Ray for project 03

**Decision:** Add `ray[default,data]==2.59.0` to the environment. Ray's usage statistics are switched off in this repo's code with `RAY_USAGE_STATS_ENABLED=0`, and the Ray dashboard binds to `127.0.0.1` only.

**Why:**

- **The version:** 2.59.0 (released 2026-10-02) is the newest Ray release with a Python 3.12 wheel for Apple Silicon that is at least two weeks old. Two later point releases from 2026-10-21 were too new.
- **`data`:** Ray Data reads episodes, applies scoring functions to them in parallel, and writes the results table.
- **`default`:** the dashboard and Ray's metrics, so the pipeline's tasks, workers, and memory can be watched; the metrics can later be scraped by project 02's Prometheus.
- **The usage statistics:** Ray sends anonymous usage data to its developers by default. That is off here, in keeping with the repo's privacy rules.

**Open question, tested in step 1:** whether Ray's worker processes inherit `DYLD_FALLBACK_LIBRARY_PATH`, which torchcodec needs on this Mac to decode video (`src/ray_check.py`).

**Found in the first check:**

- **Under `uv run`, Ray 2.59's uv integration** (`RAY_ENABLE_UV_RUN_RUNTIME_ENV`, on by default) copies the repo into `/tmp/ray`, builds a second virtual environment there, and starts workers through `uv run`.
  - **It cost** 1.8 GB per session.
  - **Different environment:** the workers ran in a different environment from the locked `.venv`.
  - **Decoding failed:** they did not have `DYLD_FALLBACK_LIBRARY_PATH`, so video decoding failed in all four.
  - **Privacy:** the copy respected `.gitignore` (`.env`, `outputs/`, `blog/`, `notes.local.md`, and the hardware file were not copied).

  The integration is switched off in this repo's Ray code, so workers use the `.venv` Python directly. With it off, all four test workers inherited `DYLD_FALLBACK_LIBRARY_PATH` and decoded the first frame of their episode (both cameras, 3 x 480 x 640), each in its own process. Passing the variable explicitly (`--pass-dyld`) was not needed.

## 2026-10-25: Project 03 catalog rules

**Decision:** A public dataset is in the compatible pool only if it passes every one of these checks, in this order: LeRobot format v3.0, or v2.1 (convertible with LeRobot's own script); a real robot, not simulation (no simulation words in its name or tags); at least 10 episodes; an SO-100/SO-101 robot type; the same six joints in the same order; 30 fps; at least two 640x480 cameras; a license that allows reuse. Non-commercial licenses are allowed (this is a non-commercial portfolio project); datasets with no license are excluded.

**Why:**

- **v2.1 included:** most public SO-100/SO-101 datasets are v2.1, and LeRobot 0.6.0 ships a v2.1-to-v3.0 converter. v2.0 is excluded.
- **Real robots only, at least 10 episodes:** simulated data and tiny test uploads are not comparable with our demonstrations.
- **No license, no use:** without a license there is no permission to reuse.

**Result:** 6,790 tagged datasets (not about 3,800 as first estimated: that listing was capped at 2,000 per tag). 1,006 compatible (93,336 episodes); 807 task-relevant (78,847 episodes).

**Not retried:** 758 metadata fetches failed (mostly `HfHubHTTPError` without a status code, likely rate limiting). They are recorded as failures and not retried; the compatible pool is already far larger than step 3 can download.

**Committed:** only the compatible rows (`results/catalog_compatible.csv`); the table of every dataset stays local.

## 2026-10-25: Project 03 step 3 in two stages, and the trajectory scores

**Decision:** Step 3 is split in two PRs. Stage 1 (`p03/scoring`) scores every task-relevant episode from its joint data only. Stage 2 (`p03/scoring-video`) downloads video only for a shortlist chosen from stage 1, within about 50 GB. The full per-episode table goes privately to the Hub; only our 45 episode rows and per-dataset summaries are committed.

**Why:**

- **Size:** the relevant pool's videos would be about 867 GB; its joint data is about 25 KB per episode at our size (our 45 episodes: 1.1 MB), so about 2 GB for all 78,847 episodes.
- **Separate concepts:** stage 2 adds decoding of untrusted video, which needs the deferred download-security measures decided first.
- **Table size:** about 79,000 rows is a run output, not a summary.

**Stage 1 scores** (settings in `projects/03-ray-curation/configs/scoring_stage1.yaml`):

- **Scaling:** joints are scaled to 0 to 1 per dataset, from its own 0.5th to 99.5th action percentiles, because units differ between datasets (ours are in degrees) and most v2.1 datasets (559 of 807) have no `stats.json`.
- **Scores:** length, idle fraction, hesitations (idle runs of at least 0.3 s between the first and last motion), jerk (median while moving, body joints only), gripper open events, the gap between commanded and measured joints (body joints only), and a fingerprint of the whole episode's raw actions to find exact copies.
- **Gripper band 0.15 to 0.30, not 0.25 to 0.50:** on our data the release opens the gripper to only 0.34 to 0.50, so the first band counted one opening in 17 of 45 episodes. With 0.15 to 0.30: two openings in 41, one in 3, three in 1. The grasp holds at about 0.08.
- **Added beyond the brief's list:** the commanded-to-measured gap, as a cheap check for miscalibrated or overloaded arms, and the copy fingerprint.

**Safety of downloads in stage 1:** only `meta/info.json` and `data/*.parquet`, at the commit seen when planning, into `outputs/p03_public/` (not the normal Hugging Face cache); a 200 MB cap per file and a 5 GB cap in total, checked before any download; parsed only as data (pyarrow and json).

**Added after the first plan pass:** datasets whose cameras are not stored as video are skipped. The plan found 10.5 GB of parquet (about 133 KB per episode, against our 24 KB; largest file 111 MB), likely because some datasets keep camera frames as images inside the parquet. LeRobot 0.6.0 merges only datasets whose features have the same `dtype` (`features_equal_for_merge`), and ours stores cameras as video, so such datasets could never join S2 or S3. The catalog did not check this.

**Changed after the first full run:** the copy fingerprint first hashed only the first 30 actions. It marked 28,692 episodes as copies, and 6,711 of the 9,032 shared fingerprints were shared only within one uploader's datasets. I guessed these were episodes that merely start from the same resting pose, and changed the fingerprint to hash the whole episode. That guess was wrong: with whole episodes, 28,684 of 77,441 public episodes (37%) still have an exact copy in another dataset. They are real duplicates, mostly aggregated re-uploads (for example `aailabkaist/so101_coffee_all*` and `merged_all7` under two owners). The whole-episode hash is kept because it is the stricter test.

**Consequence for step 5:** duplicates are removed before S2 is curated and before S3 is drawn at random; otherwise S3 would over-sample copied episodes.

## 2026-10-25: Project 03 step 3b: whole-dataset shortlist, container decoding, and S3 from the same datasets

**Decision:**

- **Shortlist of whole datasets:** public datasets with a wrist camera plus a fixed camera, at most 20% copies of other datasets, at least 10 copy-free episodes, at most 300 episodes, and not named as policy rollouts (`eval`, `rollout`, `inference`). They are ranked by the share of plausible episodes from 3a (at least one gripper opening, 3 to 60 s long), with ties in a seeded random order (seed 1000), and taken in that order within a 50 GB download budget.
- **Container decoding:** video is decoded only in a container (Debian 13, FFmpeg 7.1) with no network, a read-only root filesystem, the videos, our dataset, and the ResNet-18 weights mounted read-only, and one writable output folder. Nothing else from the Mac is visible.
- **S3 from the same datasets:** S3's random episodes come from the shortlisted datasets, not from the whole pool.
- **Videos kept until step 5,** then deleted.

**Why:**

- **Whole datasets:** LeRobot 0.6.0's `lerobot-edit-dataset` merges only whole datasets; episodes are chosen by deleting the rest from a full local copy (`delete_episodes`, `split`). An episode-level sample spread over hundreds of datasets would make step 5 download all of them.
- **The 300-episode cap and random tie-break:** most datasets tie at a plausible share of 1.0. Breaking ties by size would spend the budget on a few large datasets (the largest eligible had 961 episodes, about 10 GB), so S2 and S3 would come from few scenes.
- **Rollouts excluded:** 35 eligible datasets are named as recorded policy runs (LeRobot's `eval_` convention, used for project 01's own trials). They are not demonstrations and often contain failures. The 3a distributions include them; the shortlist does not.
- **The container:** FFmpeg's demuxers and decoders parse untrusted input and have had memory-safety bugs. In the container, a malicious file could reach only the mounted folders and no network. The cost is CPU-only decoding (no MPS in Docker on a Mac) and no Ray dashboard (no network means no published ports).
- **S3:** drawing it from the whole pool would need nearly every dataset downloaded (hundreds of GB). The cost is in what the comparison measures: S2 against S3 tests the choice of episodes within the shortlist, not the choice of datasets, which the shortlist's ranking already applies to both.
- **Keeping the videos:** step 5 needs exactly these whole datasets; deleting them after scoring would mean downloading the same 50 GB again.

## 2026-10-26: Match torchcodec to torch's CUDA build on Linux

**Decision:** On Linux, install `torchcodec` from PyTorch's CUDA 12.8 index (`0.11.1+cu128`), the same index LeRobot uses for `torch` and `torchvision`. It is added to `pyproject.toml` as a Linux-only dependency with that source. macOS is unchanged (`0.11.1` from PyPI). Linux also gets `nvidia-npp-cu12==12.3.3.65` (NVIDIA's NPP for CUDA 12.8), and the step 3b image sets `LD_LIBRARY_PATH` to its folder.

**Why:**

- **The failure:** in the step 3b container, torchcodec could not load: `libnvrtc.so.13: cannot open shared object file`. LeRobot 0.6.0's `pyproject.toml` routes `torch` and `torchvision` on Linux to `https://download.pytorch.org/whl/cu128`, but leaves `torchcodec` on PyPI, whose Linux build is made for CUDA 13. Each installs on its own; they fail when loaded together. Project 02's image had the same mismatch but never decoded video.
- **NPP:** with the matching build, torchcodec then failed on `libnppicc.so.12`. Its CUDA build needs NVIDIA's NPP and NVRTC (its README); torch installs NVRTC but not NPP. 12.3.3.65 is the NPP release of CUDA 12.8. It installs under `site-packages/nvidia/npp/lib`, which torch does not preload, so the image adds that folder to `LD_LIBRARY_PATH`.
- **The change is small:** re-locking changed only torchcodec's Linux entries and added `nvidia-npp-cu12` on Linux (about 40 lines of `uv.lock`, about 213 MB in the Linux image); every other package version is identical, and the Mac environment does not change.
- **Rather than PyAV in the container:** PyAV (already in the lock) would have unblocked step 3b alone, but left the Linux environment broken for any later Linux use, such as a cloud training or serving image built from this lock.

**Check:** a smoke test in the container imports torchcodec and its decoder (see the step 3b PR). Project 02's image picks up the fix on its next rebuild.

## 2026-10-27: Project 03 step 3b results, and what they mean for step 5

**Result:** 75 shortlisted datasets plus ours, 11,957 episode-camera items, decoded in the isolated container in 9.0 minutes (1,323 items per minute, 6 CPUs, Debian FFmpeg 7.1.5, torchcodec 0.11.1+cu128). 11,912 scored; 45 failed.

**Findings and decisions:**

- **No public scene resembles ours** (fixed-camera embedding distance: ours to ours median 0.026; public to ours median 0.28; closest public dataset 0.20; none of 75 within our spread). Visual similarity can only rank public data from least to most different. This supports the brief's risk that public data may help, do nothing, or hurt.
- **Excluded from step 5:** `ryanpennings/so100_pegcrate_e1` (videos shorter than its episode metadata; all 45 failures) and `DorayakiLin/so100_test_Lucas3` (a portrait 640x480 wrist camera; LeRobot merges need the same shape per camera, and the catalog's check counted only its two other cameras).
- **The catalog's camera check is too loose:** it required at least two 480x640 cameras, not that every camera used in the merge is 480x640. Step 5 checks the shapes of the exact cameras it maps onto ours.

## 2026-10-27: Project 03 step 4 review design

**Decision:** One reviewer labels 60 episodes, plus 8 repeated clips:

- 36 random public episodes from the shortlisted datasets, the unbiased part that gives the headline agreement;
- 18 extremes, the 2 worst episodes for each of 9 criteria, which check that each score's worst cases are real problems;
- 6 of ours.

The labels are good, bad, or unsure, with reason tags.

- **Blind:** clips are shuffled and named by random ids; the page never sees dataset names or scores.
- **Directions fixed before labeling:** for each score, which direction counts as worse, recorded in `configs/review.yaml`. Agreement is reported in that direction only.
- **Clips made in the container:** each sampled episode is decoded in the isolated container and re-encoded as a new H.264 clip (both cameras side by side, 240 pixels high, 10 fps). Only these clips are played on the Mac. The originals stay untrusted and are never opened outside the container.
- **Clips and the sample mapping stay local** (`outputs/p03_review/`), because they show other people's rooms. Only labels, tags, and notes about the robot and the task are committed.

**Why:**

- **60, not 120:** the maintainer's choice, to start; about an hour of labeling. With 36 random episodes the confidence intervals on agreement will be wide, and the write-up says so.
- **The extremes are reported separately:** sampling from the worse end inflates any agreement measure, so only the random part gives the headline numbers.
- **Not the Hub's online visualizer:** it shows dataset names (no blinding), and it often fails to load. Its joint plots would have helped with judging hesitation and jerk, so it stays as a second look after labeling.

## 2026-11-09: Project 03 step 4 results: which scores to use in step 5

**Result:** one blind reviewer labeled 60 episodes plus 8 repeats (`results/review_findings.md`). Of 36 random public episodes, 32 were good, 2 bad, 2 unsure. Self-consistency was 6 of 8. All 6 of ours were good.

**Decision for step 5:**

- **Filters supported by the review:** drop episodes at the extremes of `idle_fraction` and `length_deviation` (their worst cases were real recording problems: 3 of 4 bad, 1 unsure), plus the two inconsistent datasets from step 3b.
- **Not used to rank episodes:** jerk, sharpness, brightness, frozen frames, hesitations, and the commanded-to-measured gap. Their worst cases were labeled good or unsure, and mostly turned out to be unusual tasks rather than poor demonstrations.
- **The step 5 plan decides task match and scene similarity** (for example, gripper openings as a single-pick-and-place signal, and `dist_to_ours`). The review showed more task variety than the catalog's keyword filter implied: 6 of 60 episodes were tagged "different task".

**Why:** with only 2 bad episodes among the random ones, no score's agreement could be measured; this is a negative result, not a failure of the review. The useful evidence is the extremes and the notes. The public pool, after the earlier filters, is mostly clean (about 6% bad, roughly 2% to 19%), so the remaining curation question is relevance, not quality.

**Noted:** the clip maker hit Ray's memory limit with 6 workers (retried, all 60 clips completed); one clip was cut short by a camera segment shorter than its metadata.

## 2026-11-09: Project 03 step 5a: how S2 and S3 are chosen and built

**Decision:**

- **Size:** 135 public episodes in S2 and in S3, plus our 45 in both (ours about a quarter of each set). Training keeps run 4's settings.
- **Pool:** the 73 usable shortlisted datasets, minus 12 whose joint units may not be ours (every body joint within +-100, which could be the older -100 to 100 scale; excluded rather than guessed), minus exact copies.
- **S3:** a seeded random draw (seed 1000) from the pool. Only the requirements for merging apply, so S2 against S3 isolates the curation.
- **S2:** the same pool, then:
  - the filters the step 4 review supported (the worst 5% by idle fraction and by length);
  - exactly 2 gripper openings, for task match;
  - ranked by similarity to our scene (front camera), with at most 10 episodes per dataset.
- **Cameras:** each source's wrist camera becomes `wrist`, and its fixed camera most like our front view becomes `front`. Other cameras are dropped. Joint names and `robot_type` are rewritten to ours.
- **Video:** every public episode is re-encoded to our settings (AV1, yuv420p, crf 30, GOP 2, preset 12) inside the isolated container, and the build stops if a file's codec, pixel format, size, or fps still differs from ours.
- **The test set (5b)** is recorded in the training recordings' lighting (daylight, blinds open), so the offline metric is not confounded by lighting.

**Why:**

- **The merge's requirements.** LeRobot 0.6.0's merge requires identical features: camera keys, joint names, `robot_type`, and video codec and size. It also concatenates video with FFmpeg's stream copy, which needs one codec; the shortlist mixes H.264 and AV1. There is no rename operation, so camera keys, joint names, and `robot_type` are rewritten in the metadata by `build_sets.py`.
- **Re-encoding also helps elsewhere:** the training data's video becomes files written by our own FFmpeg, and it removes codec differences between our footage and public footage. Exception: a public file already in our exact settings and copied whole keeps its original bitstream.
- **Joint units:** merging data in different units would teach wrong positions. Calibration still differs from arm to arm; that risk is not corrected.

**Plan as run first:**

- **Pool:** 61 datasets and 4,213 episodes after the unit check.
- **S2 filters:** 2,419 episodes in 55 datasets pass.
- **S2:** 135 episodes from 17 datasets; **S3:** 135 from 44; 3 episodes are in both.
- **Median distance to our scene:** S2 0.223, S3 0.268.

**Found while building the sets (2026-11-11):**

- **Three datasets excluded,** because LeRobot 0.6.0's own v2.1 converter fails on them:
  - `tomozooooon/so101_visual_prompt_middle_100ep` and `…_right_100ep`: joining their video files fails in the muxer;
  - `Kunalmod/so101_test_2`: its cameras disagree on the episode count, 48 and 41.

  They are listed in `configs/curation.yaml` (`exclude_build`).
- **S3's draw is now a seeded order over the whole pool,** taken before build exclusions, so a later exclusion only replaces the affected episodes. This changed S3 once, from the first plan. S2 is unaffected apart from replacing excluded datasets with the next-ranked episodes.
- **Two LeRobot 0.6.0 quirks, worked around in `build_sets.py`:**
  - `remove_feature` leaves a removed camera's columns in `meta/episodes`, so renaming another camera to that name creates duplicate columns. Stale columns are now removed first.
  - `delete_episodes` keeps a whole file's original number when it copies it, and `reencode_dataset` then reads `chunk-000/file-000` to refresh the video info. Files are now renumbered from `file-000`, with the episode metadata updated to match.
- **Fixed in `build_sets.py`:** cameras already named like ours, but not chosen, were not dropped. Temporary video files now go to the output disk instead of the in-memory `/tmp`.

## 2026-11-12: Project 03 step 6: train S2 and S3 exactly as run 4

**Decision:** Train ACT on S2 and on S3 with project 01's run 4 config, changing only the dataset (pinned to its Hub revision), the job and output names, and the model repo (new, private):

- 100,000 steps, batch 8, 8 workers, seed 1000;
- `a10g-large`, image digest `sha256:fc48db80c040…`, timeout 8 hours.

The final checkpoint of each run is the one evaluated, chosen now, before any evaluation. Both runs are started by the maintainer; they are paid jobs (about $6.75 each, estimated from run 4).

**Why:**

- **Same settings:** keeping everything but the data the same makes S1 (run 4), S2, and S3 comparable.
- **`a10g-large` kept,** although run 4 suggested `a10g-small` would do: changing hardware would add a second difference from run 4 for a saving of about $4.50.
- **Equal compute is deliberate:** S2 and S3 each see their frames about 9 times, against about 31 for S1's smaller set. The brief notes this may favor the smaller set.

**Changed the same day: `a10g-small` instead of `a10g-large`, for both runs.** Both first submissions waited in `SCHEDULING` ("Waiting for requested hardware to become available") for `a10g-large` and were cancelled (jobs `6af66f8b0f431c4f7b56b59b` and `6af670ee5f2f1b7284b91842`). `a10g-small` has the same GPU (1x A10G, 24 GB) with 4 vCPUs instead of 12, at $1.00/hour. Run 4 used about 14% of its 12 vCPUs, and data loading took about 0.002 s per step, so 4 vCPUs should keep up. That is expected, not yet measured: the first log lines confirm or refute it. This is a second difference from run 4 (the CPU count, not the GPU), applied equally to S2 and S3, so S2 against S3 is unaffected. Seconds per step are compared with run 4's 0.16 s; if they are much slower, data loading is the bottleneck, and that is recorded.

## 2026-11-13: Project 03 step 5b: how the held-out test set is recorded

**Decision:** 9 new episodes (3 per spot, interleaved A, B, C), recorded in LeLab with every setting of the training recording: task string, cameras and positions, calibration, fps, the 45-second limit, and daylight with the blinds open. Before recording, the `front` view is compared with the first frame of training episode 0. The set is private, `causalerror/so101-toy-to-bowl-test`, and used only for step 7's offline metric. It is recorded after the S2 and S3 checkpoints were fixed.

**Why:** the offline metric should measure how well each policy predicts new demonstrations of the same setup. So the test set differs from training only in being new: same operator, same scene, same light. Interleaving the spots avoids tying a spot to the start or end of the session (fatigue, drifting light).

## 2026-11-13: Project 03 step 7: how the three policies are evaluated

**Decision:**

- **Offline:** S1, S2, and S3 are scored on the 9-episode test set by action prediction error, for the first action and for the first second of the predicted chunk, with bootstrap intervals over episodes (`src/offline_eval.py`).
- **On the arm:** 20 trials per policy under project 01's protocol, unchanged. **S1 is re-run in the same session** as S2 and S3 (60 trials in all), in balanced blocks of 10 (S1, S2, S3, S3, S2, S1), so each policy has one early and one late block. Every trial is recorded with `lerobot-rollout`, privately.

**Why:**

- **S1 re-run:** its 10/20 is from October. Tape, light, wear, and the toy's placement drift over weeks, so comparing new results with an old session is not like for like. Re-running S1 alongside removes that; October's 10/20 is reported for reference only.
- **Balanced blocks:** running each policy's 20 trials in one stretch would tie it to one part of the evening (fading light, operator fatigue, motor warmth).
- **Recording every trial:** part 2's evaluation had none, so its re-runs and failure types rested on notes. With recordings, every call can be checked.

**Known limits:** the operator knows which policy runs, so the evaluation is not blind; the objective success rule and the recordings are the mitigation.

**Changed before the session (same day): S1 is not re-run.** The maintainer judged the conditions unchanged since project 01's evaluation: no recalibration, the same taped spots and bowl outline, the same evening lighting, and a matching camera view. The arm evaluation is therefore 40 trials, in balanced blocks of 10 (S2, S3, S3, S2). S1's result stays project 01's 10/20 from 2026-10-18. S1 against S2 and S3 is across sessions and is reported as not like for like; S2 against S3 remains the like-for-like comparison. The offline metric still covers all three on the same test set.

## 2026-11-20: Two project 03 figures recorded for the write-up

- **Step 3a's download:** the first full run downloaded 1.59 GB of joint data for 761 datasets in 17.6 minutes; the rerun added 0.03 GB for 33 datasets in 0.7 minutes (the committed `scoring_stage1.md` shows only the rerun, which overwrote the first summary). In all, about 1.6 GB in about 18 minutes.
- **Step 3a's skipped image datasets:** the second plan pass listed the three datasets whose cameras are stored as images at 23.11 GB together, more than the 1.63 GB of joint data for the other 804. The 10.5 GB in the entry above was the first pass's total, before two of the three were counted (they were excluded earlier by the 200 MB file cap).

## 2026-11-22: Project 04 environment: SmolVLA, and a release-age limit for dependencies

**Decision:** Add LeRobot's `smolvla` extra, which brings Hugging Face `transformers` 5.5.4, `tokenizers` 0.22.2, `num2words` 0.5.14, and 9 small helper packages (12 in all). The lock changed only by adding these; no existing package changed version (LeRobot, torch, torchvision, torchcodec, Ray included). `pyproject.toml` also gets `[tool.uv] exclude-newer = "2026-11-08T00:00:00Z"`: resolution only considers releases at least two weeks old at the time of this change.

**Why:**

- **SmolVLA:** LeRobot 0.6.0 ships the policy (`lerobot/policies/smolvla/`), but its model code needs the `smolvla` extra.
- **The date limit:** the first resolution picked `regex` 2026.11.19, released 3 days earlier. The repo's rule (from Ray's pin) is releases at least two weeks old. Passing `--exclude-newer` on the command line alone is recorded in the lock and then makes `uv lock --check` fail, so the limit is declared in `pyproject.toml`, where it is visible and checked. Move the date forward deliberately when dependencies change.
- **Untested so far:** whether `transformers` 5.5.4 loads `lerobot/smolvla_base` with LeRobot 0.6.0 (step 2 checks).

## 2026-11-22: Project 04: serve both policies with early chunk requests

**Decision:** SmolVLA and ACT S1 are both evaluated through project 02's policy server and client on this Mac (`mps`), with early chunk requests (`chunk_size_threshold` 0.5), not in-process. SmolVLA uses our two cameras only (the base's third camera slot left out, `empty_cameras=0`). Project 02's trial runner gains trial recording first, and each policy gets a short dry run on the arm.

**Why:**

- **Measured (`projects/04-smolvla/results/inference_check.md`):** SmolVLA takes 256 ms per 50-action chunk on `mps` (282 ms at worst over 20 runs), against about 88 ms for ACT. In-process, the arm would stop about 13% of the time, so the comparison would partly measure latency, not the models.
- **Early requests:** they compute the next chunk while the current one plays out, hiding the latency. Project 02 could not test this, because shadow mode keeps the arm still and the server skips unchanged observations; this project tests it on a moving arm, in the dry run.
- **Same path for ACT:** keeps the comparison like for like. ACT's earlier results (10/20 in-process, 9/20 served without early requests) are reported for reference only.
- **Recording:** project 02's evaluation had none, and its re-runs and failure types rested on notes. Project 03's recorded trials could be checked against each recording's length.

## 2026-11-22: Project 04 step 3: SmolVLA fine-tuning settings and hardware

**Decision:** Fine-tune `lerobot/smolvla_base` (pinned revision `5e8d12a6`) on our 45 episodes with LeRobot's SmolVLA guide settings: 20,000 steps, batch 64, SmolVLA's default optimizer, action expert only, vision encoder frozen, seed 1000. Cameras: `front` to `camera1`, `wrist` to `camera2`, third slot left out. Hardware: HF Jobs `a100-large` ($2.50/hour), with the same image digest as projects 01 and 03. A 200-step cloud check runs first.

**Why:**

- **The guide's settings:** LeRobot's SmolVLA guide fine-tunes with `--batch_size=64 --steps=20000`, about 4 hours on one A100 (so about $10). It recommends about 50 episodes; we have 45. Its example maps its fixed camera to `camera1` and the wrist camera to `camera2`; ours follows the same mapping.
- **A100, not A10G:** batch 64 decodes 8 times more video frames per step than ACT's batch 8, which needs CPUs (12 on `a100-large`, 4 on `a10g-small`); and an A10G (24 GB) may not fit batch 64, where the A100 has 80 GB. At the A10G's lower speed, the cost would be similar or higher.
- **Not equal compute with ACT** (1.28 million samples against 800,000; different models). Each model gets LeRobot's recommended recipe; the comparison is "each trained as recommended on the same data", and the write-up says so.
- **Policy settings on the command line:** `lerobot-train` reads `--policy.path` only from the command line, and then replaces any policy fields in the config file, so `configs/train_smolvla.sh` holds them.

## 2026-11-22: Project 04 step 4: the offline comparison, and SmolVLA's noise

**Decision:** Score SmolVLA and ACT S1 with project 03's offline metric, unchanged: the same 9-episode test set and revision, every 5th frame, the error of the first action and of the first second (30 actions), and bootstrap intervals over episodes (seed 1000), with paired differences. SmolVLA's predictions start from random noise (flow matching), so each prediction's noise is drawn from a fixed seed and the frame index, and the whole SmolVLA run is repeated with a second seed (2000). Seed 1000 is the main result; the second run shows how much SmolVLA's own randomness moves the numbers. Fixed before the results were seen.

**Why:**

- **The same metric as project 03,** so S1's numbers must reproduce project 03's exactly (ACT is deterministic). That checks the code and data, and keeps S1, S2, S3, and SmolVLA on one scale.
- **The first second fits both chunks** (SmolVLA predicts 50 actions, ACT 100), so neither model is scored beyond its own chunk.
- **Fixed noise** makes the run reproducible; **a second seed** separates a real difference from SmolVLA's sampling noise. A difference from S1 smaller than SmolVLA's difference from itself is not a difference between the models.
- **Two fixes for local LeRobot 0.6.0** (`src/fetch_model.py`): the cloud image's 0.6.2 adds `dtype` to `config.json` (removed, as for ACT), and names the saved tokenizer by a relative folder, `tokenizer`, which 0.6.0 would look up on the Hub (pointed at the downloaded folder). That saved tokenizer's file is not identical to the base's: 0.6.2 stored padding and truncation (48 tokens) in it and dropped the base's digit-splitting step. It gives the same token ids for our task string (12 tokens, no digits) and has the same vocabulary, so it is used as saved; a task string with digits would need a second look.

## 2026-11-22: Project 04 step 5: two serving fixes, recording every trial, and the serving settings

**Decision:**

- **The server leaves images at the cameras' size** (`projects/02-serving-observability/src/server.py`, `policy_image_features`). LeRobot 0.6.0's server resizes each image to the size in the policy's config before the policy's own preprocessing. SmolVLA's config keeps the pretrained base's 256x256, so our 640x480 frames would be squashed to a square; in training they reached SmolVLA's preprocessing at full size, which fits them into 512x512 keeping their proportions. ACT's config declares the cameras' 480x640, so nothing changes for ACT.
- **The runner sends the camera-name mapping** (`rename_map`) to the server. The stock client never sends one, and the server then replaces the model's saved mapping with an empty one. With our camera names, the stock server fails outright (the resize looks up `front` in SmolVLA's config); renaming the cameras on the robot side instead would hit the squash above.
- **Every trial is recorded,** voided ones included, as one episode of a LeRobot dataset per session (both cameras, joint state, and the action sent to the arm; on a step with no new action, the last one sent, which the arm holds). The trial log records each trial's dataset and episode index. Each dataset is pushed to the Hub, private, when the session ends.
- **Serving settings, the same for both policies:** early chunk requests at `chunk_size_threshold` 0.5, `latest_only` aggregation (as project 02: a new chunk's actions replace the queued ones for the same steps), the same speed cap, 45-second limit, task string, and schedule. Only the policy, its chunk length (SmolVLA 50, ACT 100), and the camera mapping differ (`projects/04-smolvla/configs/runner_*.json`).

**Why:**

- **The two fixes** make the served SmolVLA see what it trained on and what the offline evaluation measured; `src/serving_check.py` compares the served and offline chunks on test-set frames, with and without the image fix, before the arm is used.
- **Recording voided trials too** keeps every attempt checkable, as project 03 listed every recording.
- **A side effect for ACT:** with early requests and `latest_only`, ACT replans when about half of its 100-action chunk remains, about twice as often as in-process. Both policies are served the same way, so the comparison stays like for like; ACT's earlier results (in-process, or served without early requests) are not directly comparable, and the write-up says so.

## 2026-11-26: Project 04 step 6: SmolVLA at two serving settings, 60 trials in one session

**Decision:** The arm evaluation runs three conditions, 20 trials each, in one session, in blocks of 10: SmolVLA at `chunk_size_threshold` 0.5, ACT S1 at 0.5, SmolVLA at 0.25, SmolVLA at 0.25, ACT S1 at 0.5, SmolVLA at 0.5. Within each condition, trials 1 to 10 and 11 to 20 follow project 01's spot order (7 A, 7 B, 6 C over the 20). Everything else is unchanged: `latest_only` aggregation, the speed cap, the 45-second limit, the task string, and project 01's success rule. Before the session: a short practice round for SmolVLA at 0.25 (not counted), and a lighting check against the earlier evaluations' front-camera brightness. Fixed before any counted trial.

**Why:**

- **The step 5 dry run** (`projects/04-smolvla/results/serving_dry_run.md`): near the rest pose, SmolVLA is unsure whether to wait or to go (for one recorded frame, 8 of 16 noise seeds moved and 8 waited), and at 0.5 it re-decides about every 0.6 s, so a new chunk can reverse a move under way. The arm jerked back toward rest mid-move (jumps of up to 71 degrees between consecutive actions; ACT's largest was 19). At 0.25 it re-decides about every 1.3 s, so it commits to more of each chunk, at the cost of occasional brief waits at chunk boundaries (its round trip, 0.3 to 0.6 s, is close to the 0.4 s of actions left when it asks).
- **0.5 stays the main result,** because it was fixed before any results (2026-11-22) and matches ACT's setting. 0.25 is a declared second condition, not a replacement chosen after the counted results.
- **One session, interleaved,** so the two SmolVLA settings and ACT share the light, the operator, and the arm's condition, and none is concentrated at the start or end.
- **ACT is not run at 0.25:** its chunks are deterministic and 100 actions long, so the setting is expected to change it little. That is an expectation, not a measurement, so SmolVLA at 0.25 against ACT at 0.5 is reported as not like for like.
- **The practice round at 0.25** checks that the queue does not run dry too often at that setting; if it does, this condition is reconsidered before the session.
- **Lighting:** the practice trials were darker (front brightness 87 to 97) than project 01's and project 03's evaluations (118 to 137); the session needs the evaluation lighting.

## 2026-11-30: Project 04 step 6: restart the arm evaluation over two evenings

**Decision:** The first attempt at the 60-trial evaluation is abandoned and restarted from trial 1 for all three conditions, over two evenings: runs 1 to 3 (SmolVLA 0.5, ACT 0.5, SmolVLA 0.25, block 1 each) on the first, runs 4 to 6 (SmolVLA 0.25, ACT 0.5, SmolVLA 0.5, block 2 each) on the second. New recording names (`causalerror/p04_eval2_...`) and a new trial log. The abandoned attempt's results and recordings are reported in full in `projects/04-smolvla/results/evaluation.md` and not counted. Two rules are made explicit: `r` (void) only for a setup mistake found before the policy moves, and the operator stands out of the light for the whole trial. The runner now drops an interrupted trial with under 1 second of frames instead of saving it.

**Why:**

- **The first attempt drifted from the design:** runs 1 and 2 ran on the evening of 2026-11-27, run 3 the next morning, and run 3 stopped at a follower disconnect, leaving three runs spread over two days and two times of day. Five attempts were voided 21 to 43 seconds into a trial for shadows on the scene, which the recordings cannot confirm or rule out.
- **The restart applies to every condition equally,** and the two-evening order gives each condition one block per evening, so neither evening favors one.
- **Reporting the abandoned attempt:** its outcomes were seen before the restart (SmolVLA 0.5: 1/10 counting first attempts, 2/10 accepting the voids; ACT 0.5: 6/10 and 8/10), so leaving them out would make the restart look like a second try for a better number.
- **The runner change:** at the disconnect, the runner saved the interrupted trial's single frame as an episode, and LeRobot 0.6.0's finalize step then failed, so the recording lost its episode index (its data and videos are intact). A trial interrupted that early is voided anyway, so its frames are not needed.
