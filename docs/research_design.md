# Research Design — SignEval

*Stage A draft. Prepared with AI assistance (Claude Code). Status:
**awaiting owner answers** (see §6). Nothing in §2–§5 is approved until the
owner records a decision in §6 and `docs/owner_contributions.md`.*

## 1. Scope statement

SignEval studies how **technical motion metrics** behave when synthetic
landmark trajectories are degraded in controlled ways. The trajectories are
**abstract mathematical signals** grouped into three channels: "body",
"hand" and "face". **They are not sign language**, they encode no
linguistic content, and the results say nothing about any sign language,
signer or avatar product.

The project characterises **metric behaviour**. It does not validate the
metrics against human perception. Human validation is proposed in
`docs/human_validation_protocol.md` (Stage B/C) and is **not performed**.

## 2. Research questions → evidence produced

| RQ | Question | Evidence SignEval can produce | Evidence it cannot produce |
|---|---|---|---|
| RQ1 | How sensitive are technical metrics to spatial and temporal degradation? | Paired metric differences vs. undegraded condition, across severities | Whether the differences are perceptible or meaningful to signers |
| RQ2 | Can temporal alignment conceal meaningful timing errors? | Aligned (DTW) vs. unaligned error under injected delay and jitter | Whether a given delay is "meaningful" in real signing (needs human study) |
| RQ3 | How does missing hand/face information affect evaluation reliability? | Coverage, undefined-metric counts, and how error on observed points changes when channels are masked | Effects of real tracking failures (synthetic masks only) |
| RQ4 | How do metrics behave across synthetic motion conditions? | Results stratified by three complexity levels | Any statement about signing styles or demographic groups. Complexity levels are **not** proxies for people. |
| RQ5 | Which aspects of quality need human-centred and linguistic validation? | Argued from the literature and from the observed limits of the metrics | Empirical answer (needs Deaf-led study) |
| RQ6 | How can technical and human-centred evaluation complement each other? | Proposed protocol linking metric logs to future human ratings | Observed associations (not collected) |

## 3. Proposed technical design (AI recommendation, pending approval)

### 3.1 Synthetic data

* Landmarks: 2D coordinates. Channels: body (B), hand (H), face (F), each
  with a small fixed number of landmarks.
* Trajectories: sums of smooth periodic and polynomial components. The
  generator controls speed (frequency), duration (frames at a fixed nominal
  frame rate), complexity (number of components and their amplitude), and
  the movement amplitude per channel.
* Three complexity levels: *low*, *medium*, *high*. These are labels for
  generator parameters only.
* Reproducibility: every sequence is a deterministic function of
  `(seed, complexity)`. Seeds are split into 10 development seeds and 50
  evaluation seeds per complexity level, with a separate fixed bootstrap
  seed.

### 3.2 Degradations

Each degradation is applied to a copy of a reference sequence, so pairs
stay linked by `(seed, complexity)`.

| Code | Degradation | Severity parameter (indicative; frozen in Stage B protocol) |
|---|---|---|
| D1 | Spatial landmark noise | Gaussian σ as a fraction of the sequence's spatial scale |
| D2 | Missing hand landmarks | Fraction of hand-landmark frames masked (up to 100% = channel absent) |
| D3 | Missing facial landmarks | Fraction of face-landmark frames masked (up to 100%) |
| D4 | Temporal jitter | Random per-frame time perturbation (frames), resampled by interpolation |
| D5 | Playback delay | Integer frame shift of the degraded sequence relative to the reference |
| D6 | Combined | Fixed combination of D1, D2/D3, D4 and D5 at matched severity steps |

Missing observations are represented by a **boolean mask**, never by zero
or other filler coordinates.

### 3.3 Metrics (definitions to be finalised in Stage B)

* **Unaligned spatial error**: mean Euclidean distance over frame-aligned,
  jointly observed landmarks (overall and per channel).
* **Coverage**: fraction of reference landmark-frames that are also
  observed in the degraded sequence (overall and per channel).
* **Undefined status**: when a channel has no jointly observed points, its
  error is reported as *undefined* (NaN with an explicit reason code), not
  as 0.
* **DTW distance and DTW-aligned error**: error after optimal monotone
  alignment (Sakoe & Chiba 1978), restricted to jointly observed landmarks.
* **Temporal alignment error**: deviation of the DTW warping path from the
  diagonal, and an estimated lag compared with the injected delay.
* **Smoothness**: a dimensionless jerk measure. It is interpreted only as a
  property of the trajectory, **not as quality** (see literature review
  §2.2, modulation example).
* **Injected delay** (a parameter we set) is reported separately from
  **measured runtime** of metric computation (wall-clock, a property of the
  software).

### 3.4 Statistical analysis (exploratory)

* Unit of analysis: one independent synthetic sequence (seed × complexity).
* For each metric, condition and severity: mean, median, and the paired
  difference from the undegraded condition for the same sequence.
* 95% percentile bootstrap CIs, resampling **whole sequences** (not frames)
  with the fixed bootstrap seed. Intervals are labelled exploratory.
* Sensitivity: the paired difference as a function of severity. This is
  summarised descriptively (for example, the slope or the per-sequence
  Spearman correlation between severity and metric), with no claim of
  significance.
* Undefined counts are reported for every cell. No silent dropping.
* The protocol, seeds, severities and metrics are frozen in
  `docs/experiment_protocol.md` (with file hashes) before the final run.
  Negative and inconclusive results are reported.

## 4. Threats to validity (anticipated)

* **Construct validity:** motion similarity ≠ linguistic correctness,
  comprehensibility or acceptance. Every result is phrased as "metric X
  responds to synthetic perturbation Y".
* **External validity:** synthetic trajectories lack the structure of real
  signing (handshapes, non-manual markers, prosody, use of signing space).
* **Circularity:** perturbations and metrics are designed by the same
  team. Detecting an injected error shows that the metric behaves as
  designed, not that it is valid.
* **Parameter dependence:** results depend on chosen scales and severities.
  These are predeclared and reported.

## 5. Proposed definitions of "trustworthy" and "inclusive" evaluation (AI draft — owner to confirm or replace in §6)

* *Trustworthy (technical):* metrics are reproducible, their failure modes
  (missingness, alignment) are visible rather than hidden, uncertainty is
  reported, and claims match the evidence.
* *Inclusive:* evaluation requirements and quality criteria are set with
  Deaf communities and sign language experts. Technical metrics support
  that work and never replace it.

## 6. Owner decisions (to be recorded verbatim)

The three questions below were asked of the owner on 2026-12-15. Answers
are recorded **exactly as given**. Until then, these fields stay empty.

**Q1 — Primary evaluation objective.**
*Answer:* _pending_

**Q2 — Expected relationships between degradation and metric behaviour.**
*Answer:* _pending_

**Q3 — Interpretation of trustworthy and inclusive evaluation.**
*Answer:* _pending_
