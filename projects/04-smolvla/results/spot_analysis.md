# Where the arm goes at each spot (step 7)

Built by `src/spot_analysis.py` (git commit `5d87e99`) from recorded joint angles only: the 45 training demonstrations and the 60 counted trials of step 6 (`results/evaluation.md`). The "reach" is the part of a trial where the gripper is open (above 20 on its 0 to 100 scale) before the arm first swings toward the bowl (base rotation below -45 degrees). Reach pan: the median base rotation over the reach, in degrees (it separates the spots). Reach lift: the largest shoulder lift over the reach (higher reaches further out). A grasp attempt: the gripper closed (below 15) after opening, before swinging to the bowl.

| Source | Spot | Trials | Successes | Opened the gripper | Reach pan, median [range] | Reach lift, median | Grasp attempts | Swung toward the bowl |
|---|---|---|---|---|---|---|---|---|
| Training demonstrations | A | 15 | 15 | 15 | -11 [-17 to -6] | -4 | 15 | 15 |
| Training demonstrations | B | 15 | 15 | 15 | -26 [-31 to -19] | 25 | 15 | 15 |
| Training demonstrations | C | 15 | 15 | 15 | -1 [-6 to 3] | 17 | 15 | 15 |
| ACT 0.5 | A | 7 | 5 | 7 | -11 [-13 to -6] | 1 | 7 | 7 |
| ACT 0.5 | B | 7 | 5 | 7 | -23 [-24 to -21] | 26 | 7 | 7 |
| ACT 0.5 | C | 6 | 0 | 6 | -9 [-20 to -3] | 9 | 6 | 5 |
| SmolVLA 0.5 | A | 7 | 3 | 7 | -12 [-14 to -10] | -19 | 7 | 4 |
| SmolVLA 0.5 | B | 7 | 0 | 7 | -12 [-14 to -11] | -9 | 0 | 0 |
| SmolVLA 0.5 | C | 6 | 0 | 6 | -11 [-14 to -9] | -11 | 6 | 1 |
| SmolVLA 0.25 | A | 7 | 5 | 7 | -12 [-12 to -10] | -21 | 7 | 6 |
| SmolVLA 0.25 | B | 7 | 0 | 7 | -16 [-24 to -14] | -1 | 3 | 0 |
| SmolVLA 0.25 | C | 6 | 0 | 6 | -10 [-14 to -9] | -14 | 6 | 4 |

Per trial: `results/spot_analysis_by_trial.csv`.

## Notes

- Joint angles only: this shows where the arm went, not what the cameras saw or why. The recordings' video shows the rest.
- The thresholds are fixed from the training demonstrations' traces; a trial that never opened the gripper has no reach.
- Spot labels and outcomes come from the trial log; every trial ended early with `n` was a success.
