"""Step 7: where does the arm go at each spot? From the recorded joint angles only (no video).

In the training demonstrations the three spots differ mainly in two joints at the moment of grasping:
the base rotation (shoulder_pan: about -10 degrees at A, -27 at B, 0 at C) and how far the arm reaches
out (shoulder_lift: about -7 degrees at A, +14 at B and C). The bowl is at a pan of about -65 to -80.

For every trial of the step 6 evaluation (and every training episode), this script finds the "reach":
the frames where the gripper is open (above OPEN) before the arm first swings toward the bowl (pan below
BOWL_PAN), and reports the median pan and the largest shoulder lift over them, whether the gripper then
closed (a grasp attempt), and whether the arm swung toward the bowl. A reach pan near the wrong spot's
value, or no reach at all, shows where a policy went, independently of the operator's notes.

Run from the repo root (does not touch the arm; reads local recordings):
    uv run python projects/04-smolvla/src/spot_analysis.py
Outputs:
    projects/04-smolvla/results/spot_analysis.md           (committed)
    projects/04-smolvla/results/spot_analysis_by_trial.csv (committed)
"""

import glob
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = os.path.expanduser("~/.cache/huggingface/lerobot/causalerror/")
TRAINING = "so101-toy-to-bowl_20261017_130943"  # causalerror/so101-toy-to-bowl, the 45 episodes
TRAINING_SPOT = {e: ("A" if e <= 13 or e == 44 else "B" if e <= 28 else "C") for e in range(45)}  # project 01
TRIALS_LOG = Path("outputs/p04_eval2_trials.jsonl")
RESULTS = Path("projects/04-smolvla/results")
OPEN = 20.0  # gripper above this (0 to 100 scale) counts as open
CLOSED = 15.0  # and below this after being open, as closed: a grasp attempt
BOWL_PAN = -45.0  # pan below this: the arm has swung toward the bowl
CONDITIONS = {"smolvla_t050": "SmolVLA 0.5", "act_t050": "ACT 0.5", "smolvla_t025": "SmolVLA 0.25"}


def reach(state: np.ndarray) -> dict:
    pan, lift, grip = state[:, 0], state[:, 1], state[:, 5]
    to_bowl = np.where(pan < BOWL_PAN)[0]
    end = int(to_bowl[0]) if len(to_bowl) else len(state)
    open_idx = np.where(grip[:end] > OPEN)[0]
    attempt = bool(len(open_idx)) and bool((grip[open_idx[0]:end] < CLOSED).any())
    return {
        "opened": bool(len(open_idx)),
        "reach_pan": float(np.median(pan[open_idx])) if len(open_idx) else np.nan,
        "reach_lift": float(lift[open_idx].max()) if len(open_idx) else np.nan,
        "grasp_attempt": attempt,
        "to_bowl": bool(len(to_bowl)),
    }


def load(dataset: str) -> pd.DataFrame:
    return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(ROOT + dataset + "/data/*/*.parquet"))])


def main() -> None:
    rows = []
    tr = load(TRAINING)
    for ep, g in tr.groupby("episode_index"):
        rows.append({"source": "Training demonstrations", "spot": TRAINING_SPOT[int(ep)], "trial": None, "success": True,
                     **reach(np.stack(g["observation.state"].values))})

    cache: dict[str, pd.DataFrame] = {}
    for line in TRIALS_LOG.read_text().splitlines():
        t = json.loads(line)
        if t["episode_index"] is None:  # a trial cut short by a disconnect, re-run in another recording
            continue
        name = t["recording"].split("/")[1]
        cond = next(v for k, v in CONDITIONS.items() if k in name)
        if name not in cache:
            cache[name] = load(name)
        g = cache[name][cache[name].episode_index == t["episode_index"]]
        # In the restarted evaluation every trial ended early was a success (results/evaluation.md).
        rows.append({"source": cond, "spot": t["spot"], "trial": t["trial"], "success": t["ended_by"] == "ended_early",
                     **reach(np.stack(g["observation.state"].values))})
    df = pd.DataFrame(rows)
    RESULTS.mkdir(parents=True, exist_ok=True)
    df.to_csv(RESULTS / "spot_analysis_by_trial.csv", index=False, float_format="%.1f")

    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    if subprocess.run(["git", "status", "--porcelain", "projects/04-smolvla/src"], capture_output=True, text=True).stdout.strip():
        commit += " plus uncommitted changes to the code"
    order = ["Training demonstrations", "ACT 0.5", "SmolVLA 0.5", "SmolVLA 0.25"]
    lines = [
        "# Where the arm goes at each spot (step 7)",
        "",
        f"Built by `src/spot_analysis.py` (git commit `{commit}`) from recorded joint angles only: the 45 training "
        "demonstrations and the 60 counted trials of step 6 (`results/evaluation.md`). The \"reach\" is the part of a "
        f"trial where the gripper is open (above {OPEN:.0f} on its 0 to 100 scale) before the arm first swings toward the "
        f"bowl (base rotation below {BOWL_PAN:.0f} degrees). Reach pan: the median base rotation over the reach, in degrees "
        "(it separates the spots). Reach lift: the largest shoulder lift over the reach (higher reaches further out). "
        f"A grasp attempt: the gripper closed (below {CLOSED:.0f}) after opening, before swinging to the bowl.",
        "",
        "| Source | Spot | Trials | Successes | Opened the gripper | Reach pan, median [range] | Reach lift, median | Grasp attempts | Swung toward the bowl |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for src in order:
        for spot in "ABC":
            d = df[(df.source == src) & (df.spot == spot)]
            if d.empty:
                continue
            o = d[d.opened]
            pan = f"{o.reach_pan.median():.0f} [{o.reach_pan.min():.0f} to {o.reach_pan.max():.0f}]" if len(o) else "none"
            lift = f"{o.reach_lift.median():.0f}" if len(o) else "none"
            lines.append(f"| {src} | {spot} | {len(d)} | {int(d.success.sum())} | {int(d.opened.sum())} | {pan} | {lift} | "
                         f"{int(d.grasp_attempt.sum())} | {int(d.to_bowl.sum())} |")
    lines += ["", "Per trial: `results/spot_analysis_by_trial.csv`.", "", "## Notes", "",
              "- Joint angles only: this shows where the arm went, not what the cameras saw or why. The recordings' video shows the rest.",
              "- The thresholds are fixed from the training demonstrations' traces; a trial that never opened the gripper has no reach.",
              "- Spot labels and outcomes come from the trial log; every trial ended early with `n` was a success."]
    (RESULTS / "spot_analysis.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[8:]))


if __name__ == "__main__":
    main()
