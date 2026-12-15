# Experiment Protocol — SignEval (FROZEN)

*Version 1.0 — frozen on 2026-12-15, before any evaluation seed was run.
Prepared by an AI assistant (Claude Code) from the owner-approved research
design (`docs/research_design.md` §6). The freeze commit hash is recorded in
`docs/progress.md`. SHA-256 hashes of this file and of all source files
used for the final run are stored in `results/manifest.json`.*

After the freeze, conditions, severities, seeds, metrics, constants and the
analysis plan **must not change** because of evaluation results. Any
post-freeze deviation will be listed in §9 with its reason.

## 1. Purpose and claim boundary

The experiment characterises how technical motion metrics behave under
controlled degradation of **synthetic, abstract landmark trajectories**.
Detecting artificially injected errors shows that a metric *behaves as
designed*. It is **not** validation against human perception, and says
nothing about linguistic correctness, comprehensibility, naturalness or
acceptance of any signing avatar. No human data are collected.

## 2. Synthetic data (`src/generation.py`)

| Item | Value |
|---|---|
| Channels (landmarks) | body (6), hand (8), face (6); 20 landmarks, 2D |
| Units | "normalised units" (nu); the body layout spans ≈1 nu |
| Frame rate | nominal 30 fps (only used to convert frames to seconds) |
| Duration | uniform integer 60–120 frames per sequence |
| Speed | multiplier ~ U(0.75, 1.5) applied to all frequencies |
| Trajectory | fixed anchor layout + per-channel sum of sinusoids (amplitudes: body 0.05, hand 0.30, face 0.02 nu) + per-landmark local sinusoid (0.01 / 0.04 / 0.01 nu) |
| Complexity levels | low: 1 component, 0.3–0.8 Hz; medium: 2 components, 0.3–1.5 Hz; high: 4 components, 0.3–2.5 Hz |

Complexity levels are generator settings. They do **not** represent people,
signing styles or demographic groups.

## 3. Seeds and random streams

* Master entropy `20261215`. Every stream is
  `SeedSequence([20261215, level_index, seed, purpose, ...])`.
* Generation stream: `(level, seed, 0)`. Degradation stream:
  `(level, seed, 1, condition_index)`.
* Because `level_index` is part of every key, sequences at different
  complexity levels are **independent**, even though they share seed
  numbers. Pooled analyses still use stratified resampling (§7).
* Development seeds: 0–9 (per level, 30 sequences). These are used only to
  check the pipeline. Their outputs are in `results/dev/` and are **not**
  reported as findings.
* Evaluation seeds: 1000–1049 (per level, **150 sequences in total**).
* Bootstrap: seed `20261216` (+0/1/2/3 for low/medium/high/pooled),
  2000 resamples, kept separate from all data-generating streams.

## 4. Conditions and severities (`src/degradation.py`)

All degradations act on a copy of the reference, keep length and landmark
order (pairing), and never modify the reference. Random draws are made once
per (sequence, condition), independently of severity, so masks are nested
and noise is proportional across severities (common random numbers).

| Condition | Severities | Definition |
|---|---|---|
| reference | 0 | Unmodified copy (paired baseline) |
| spatial_noise | σ = 0.005, 0.01, 0.02, 0.04 nu | i.i.d. Gaussian noise on each observed coordinate |
| hand_missing_random | p = 0.1, 0.3, 0.6, 1.0 | Each hand landmark-frame missing independently with prob. p (1.0 = channel absent) |
| hand_missing_block | f = 0.1, 0.3, 0.6, 1.0 | One contiguous block of round(f·T) frames with all hand landmarks missing; random start (**structured missingness**) |
| face_missing_random | p = 0.1, 0.3, 0.6, 1.0 | As for hand, on the face channel |
| temporal_jitter | s = 0.25, 0.5, 1.0, 2.0 frames | Frame t is resampled at τ_t = clip(t + s·z_t, 0, T−1), z_t ~ N(0,1), with linear interpolation; observed only if both neighbouring source frames are observed |
| playback_delay | d = 1, 3, 6, 12 frames | Output frame t shows source frame max(t − d, 0) |
| combined | k = 1, 2, 3, 4 | Jitter s_k, then delay d_k, then noise σ_k, then hand missing at random p_k, where each is the k-th severity above |
| selective_hand_missing | q = 0.1, 0.3, 0.6 | **Constructed example.** 3-frame delay, then hand landmarks masked in the fraction q of frames where the *reference* hand moves fastest |

**Delay boundary handling.** Length T is preserved. The first d frames
repeat the initial pose (a start-up stall), and the last d reference frames
are never shown.

**About the constructed example.** Under a delay, per-frame error grows
with movement speed, so masking the fastest frames deliberately removes
high-error observations. It illustrates a measurement bias mechanism. It
does **not** claim that real tracking failures behave the same way.

## 5. Metrics (`src/metrics.py`)

Computed for channels `all`, `body`, `hand`, `face`. Notation: R, D are
the reference and degraded sequences, and J(t, l) is true when landmark l
is observed in both at frame t.

| Metric | Definition | Units | Undefined when |
|---|---|---|---|
| coverage | Σ J / Σ m_R, i.e. the share of reference-observed landmark-frames also observed in D | fraction | reference has no observations |
| unaligned_error | mean ‖R(t,l) − D(t,l)‖₂ over J (frame t vs frame t) | nu | no joint observation (status `no_joint_observations`). There is deliberately **no** minimum-coverage rule, so it must be read with coverage |
| dtw_distance | Σ of local costs along the optimal DTW path | nu (summed over path cells) | see DTW rules |
| dtw_aligned_error | dtw_distance / number of path cells | nu | see DTW rules |
| dtw_valid_frame_fraction | share of D's frames valid for DTW | fraction | — |
| estimated_lag_frames | integer k ∈ [−20, 20] minimising mean joint error between R(t) and D(t+k). Ties go to the smallest abs(k). Positive k = D later | frames | either sequence has < 50% of the channel's landmark-frames observed |
| dtw_mean_offset_frames | mean of (t_D − t_R) along the DTW path | frames | DTW undefined |
| dtw_warping_frames | mean abs(offset − median offset) along the path: non-constant warping, separate from constant lag | frames | DTW undefined |
| runtime_ms | wall-clock time to compute all metrics for one pair (all channels) | ms | — |

Derived in analysis: `alignment_error_reduction = (unaligned − aligned) /
unaligned` (undefined if either is undefined or unaligned = 0), and
`lag_error_frames = estimated lag − injected delay`.

### DTW rules (owner requirement)

1. **Frame validity:** a frame is valid if ≥ 50% of the channel's landmarks
   are observed. Invalid frames are removed; original time indices are kept.
   If < 50% of the frames of R or of D are valid → `insufficient_valid_frames`.
2. **Local distance:** c(i,j) = mean Euclidean distance over landmarks
   jointly observed in R frame i and D frame j. The cell is **forbidden**
   (infinite cost) if < 50% of the landmarks are jointly observed.
3. **Constraint:** Sakoe–Chiba band, abs(t_i − t_j) ≤ w with w = max(⌈0.25 ·
   max(T_R, T_D)⌉, abs(T_R − T_D)).
4. **Recurrence:** symmetric, unit weights: A(i,j) = c(i,j) +
   min(A(i−1,j), A(i,j−1), A(i−1,j−1)). The path runs from the first to the
   last valid frames. If no finite path exists → `no_valid_path`.
5. **Normalisation:** aligned error = path sum / path length.
6. **No zero without evidence:** a comparison with no jointly observed
   landmarks is never scored 0. Rules 1–2 stop the path from obtaining low
   error by passing through sparsely observed frames.

**Known consequence:** removing invalid D frames means every remaining R
frame must still be matched. Frames of R inside a missing block are
therefore matched to neighbouring frames of D, which can produce non-zero
aligned error and warping **without** any spatial or temporal degradation.
This was seen on development seeds and is kept as a reported property, not
fixed.

### Injected delay, estimated lag, warping and runtime

These are separate quantities. *Injected delay* is an experimental
parameter. *Estimated lag* and *DTW offset/warping* are measurements of
the synthetic sequences. *Runtime* measures this software on the machine
that ran it. None of them measures end-to-end avatar responsiveness.

### Omitted metric

Normalised (dimensionless) jerk was **omitted**. Balasubramanian et al.
(2015) define it for discrete movements, report poor reliability under
noise, and advise against applying it to entire rhythmic movements. The
synthetic trajectories here are unsegmented and continuous (owner rule,
research_design §6).

## 6. Experimental design

Full paired design: 3 complexity levels × 50 evaluation sequences ×
32 condition-severity cells (including the reference) = 4,800 evaluated
pairs, each with 4 channel rows (19,200 rows in `results/replications.csv`).

## 7. Analysis plan (`src/analysis.py`)

For every complexity level, plus "pooled", and for every condition ×
severity × channel × metric:

* n_total, n_valid, n_undefined (reported for every cell), mean and median
  over valid values;
* paired difference from the reference condition, computed for the same
  sequence and channel; its mean and n_paired;
* exploratory 95% percentile bootstrap CI of the mean paired difference.
  Resampling is over **whole sequences**, within level for "pooled"
  (stratified), with 2000 resamples. Undefined values are excluded within
  each resample;
* sensitivity: Spearman ρ between severity (reference = 0) and metric value
  across all valid sequence × severity observations. Descriptive only:
  **no p-values or significance claims**.

Outputs: `results/replications.csv`, `results/summary.csv`,
`results/sensitivity.csv`, `results/figures/fig1–3`, `results/manifest.json`.

## 8. Interpretation rules (predeclared)

* Owner expectations (research_design §6 Q2) are compared with the results
  as stated. Unexpected, non-monotonic, negative and inconclusive results
  are reported.
* CIs are exploratory. Overlapping or non-overlapping intervals are not
  used as tests.
* Results are phrased as "metric X responds to synthetic perturbation Y".

## 9. Development-phase changes (before freeze) and deviations (after freeze)

Before the freeze (development seeds only):

1. **Lag estimator:** a per-lag validity threshold produced a spurious lag
   (4.6 frames when the true lag was 0) under heavy block missingness. It
   was replaced by a single coverage precondition (§5).
2. **Figure 2:** the baseline for the constructed example was redrawn as
   its 0% point and the axes were fixed. This was presentation only.
3. A unit test had a wrong expected value (0.1 instead of 0.1·√2); the
   test was corrected, not the code.

After the freeze: *none so far.*
