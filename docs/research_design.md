# Research Design — SignEval

*Stage A. Drafted with AI assistance (Claude Code); reviewed and approved by
the owner on 2026-12-15 subject to the clarifications in §6. The frozen,
executable version of §3 is `docs/experiment_protocol.md`, which takes
precedence where they differ.*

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
* ~~Smoothness (dimensionless jerk)~~: **omitted** after reading
  Balasubramanian et al. (2015). See §6.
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

## 5. Definitions of "trustworthy" and "inclusive" evaluation (AI draft, accepted by the owner with the expansions in §6 Q3)

* *Trustworthy (technical):* metrics are reproducible, their failure modes
  (missingness, alignment) are visible rather than hidden, uncertainty is
  reported, and claims match the evidence.
* *Inclusive:* evaluation requirements and quality criteria are set with
  Deaf communities and sign language experts. Technical metrics support
  that work and never replace it.

## 6. Owner decisions (recorded verbatim, 2026-12-15)

The owner answered the three questions and approved Stage A "subject to
these clarifications". The text below is copied verbatim from the owner's
reply. Formatting is preserved as far as Markdown allows.

### Q1 — Primary evaluation objective

> My primary objective is to investigate the reliability and limitations of technical motion evaluation metrics rather than simply demonstrate that they detect artificially introduced errors.
>
> I am particularly interested in situations where a metric reports apparently good performance despite missing information, temporal distortion or delayed motion.
>
> I would prioritize:
>
> 1. Investigating whether temporal alignment can conceal timing errors.
> 2. Examining whether missing landmarks can produce misleadingly low spatial errors.
> 3. Comparing metric sensitivity across different degradation types and motion complexity levels.
> 4. Identifying which aspects of quality cannot be assessed without human and linguistic evaluation.
>
> I prefer reporting complementary measurements rather than combining them into a single quality score.

### Q2 — Expected relationships (stated before any results existed)

> Before observing the experimental results, my expectations are:
>
> Spatial noise: Increasing noise should generally increase both unaligned and DTW-aligned spatial errors, although alignment may partially compensate for some distortions.
>
> Playback delay: Increasing delay should generally increase unaligned error for non-static trajectories. DTW may substantially reduce the measured spatial discrepancy by aligning similar movements occurring at different times. Explicit timing measurements should therefore remain necessary.
>
> Temporal jitter: Increasing jitter should generally increase unaligned error and temporal irregularity. However, the response of DTW and jerk-based measurements may depend on the interpolation method, motion complexity and degradation severity.
>
> Missing landmarks: Coverage should decrease as missingness increases. Spatial error calculated only on observed landmarks may remain approximately unchanged or even decrease, particularly if high-error observations are removed.
>
> This would demonstrate why low observed error does not necessarily mean reliable measurement.
>
> Motion complexity: I expect some metrics to be more sensitive to timing disturbances in faster or more complex trajectories. However, I do not assume that every metric will respond monotonically.
>
> Combined degradation: I expect multiple metrics to reveal different aspects of degradation. A single metric may fail to capture the complete problem.
>
> These are hypotheses, not predetermined conclusions. Unexpected and non-monotonic results should be retained and discussed.

### Q3 — Trustworthy and inclusive evaluation

> I accept the proposed definitions with the following clarification.
>
> Trustworthy evaluation means that measurements are reproducible, interpretable and transparent about their limitations.
>
> An evaluation framework should communicate:
>
> * What each metric measures.
> * What information is missing.
> * How uncertainty affects interpretation.
> * When a measurement becomes unreliable or undefined.
> * Which conclusions are supported by the evidence.
> * Which conclusions require additional validation.
>
> Inclusive evaluation means that the people affected by a technology should have a meaningful role in defining its requirements, evaluation criteria and acceptable use.
>
> For signing avatars, this requires participation from Deaf communities and sign language experts.
>
> Technical motion metrics should support this process rather than replace linguistic expertise or human evaluation.
>
> The current prototype does not establish real-world inclusiveness, fairness, accessibility or linguistic correctness. It investigates technical measurement behaviour and proposes a future participatory validation methodology.

### Decisions on AI recommendations

> R1: Accept. Report spatial error and coverage separately.
>
> R2: Accept. Treat dimensionless jerk as a descriptive trajectory property, not an indicator of linguistic quality or naturalness.
>
> R3: Accept. Keep statistical analyses exploratory and descriptive.
>
> R4: Accept with the expanded definitions above.

### Additional methodological requirements set by the owner (summary)

The owner's reply also set requirements on missingness (random **and**
structured missingness, plus a constructed example where removing
high-error landmarks lowers observed error), DTW (explicit local
distance, constraints, normalisation, missing-data treatment, minimum
overlap, no zero score without joint observations, no exploitation of
sparsely observed paths), temporal measurements (separate injected delay,
estimated lag, warping and runtime; document boundary handling), statistics
(independent random streams across complexity levels or grouped
resampling; undefined counts and valid n for every condition), literature
(proceed without the inaccessible sources; read the smoothness reference
before finalising jerk, or omit jerk), and authorship. The full wording is
in the owner's message of 2026-12-15. Its implementation is traced in
`docs/experiment_protocol.md`.

### Consequence for §3 (decided after reading the smoothness reference)

Balasubramanian et al. (2015), now read in full, define the (log)
dimensionless jerk for **discrete** movements with defined start and end
times. They report that DLJ and LDLJ "are very sensitive to measurement
noise and have poor reliability", and conclude that "the smoothness
measures cannot be used on an entire rhythmic movement to estimate
smoothness". SignEval's trajectories are continuous and unsegmented, and
segmenting them would add complexity the owner asked to avoid. Following
the owner's instruction, **normalised jerk is omitted** from the metric
set. This is recorded as a limitation, not hidden.
