# Limitations — SignEval

*Prepared by an AI assistant (Claude Code); reviewed by the owner at stage
approval.*

## 1. What was and was not done

| | Status |
|---|---|
| Implementation verification (unit tests, lint, deterministic pipeline) | **Performed.** See `docs/progress.md` |
| Exploratory synthetic experiment (frozen protocol, 150 evaluation sequences) | **Performed** |
| Empirical human validation (Deaf participants, sign language experts) | **Not performed.** Proposed only |
| Validation on real motion-capture or pose-tracking data | **Not performed** |

## 2. Construct validity

* The trajectories are sums of sinusoids in three abstract channels. They
  are **not sign language**. They have no handshapes, no non-manual
  grammar, no use of signing space, no prosody and no linguistic structure.
* Every result means "metric X responds to synthetic perturbation Y in
  this generator". Nothing here measures linguistic correctness,
  translation accuracy, comprehensibility, naturalness, trust or user
  acceptance.
* Detecting injected errors is partly circular: the same project designed
  the perturbations and the metrics.
* Complexity levels are generator settings. They are not proxies for
  signers, signing styles, languages or demographic groups, and no fairness
  claim follows from comparing them.

## 3. Metric-specific limitations (observed in this experiment)

* **Unaligned error** ignores missing data by design. When landmarks are
  missing it can stay unchanged (pure missingness: exactly 0) or even fall
  (constructed selective missingness; combined step 4 vs step 3). It must
  always be read together with coverage.
* **DTW-aligned error** absorbed 88–99% of the unaligned error caused by a
  pure playback delay. On its own it would hide timing failures.
* **DTW offset and warping** are distorted by boundary handling. Under a
  pure 12-frame delay, the mean DTW offset was 10.3 frames and warping was
  1.66 frames, although no non-uniform warping was injected. With missing
  blocks, DTW reported warping (2.9 frames at 30% block missingness, hand
  channel) and non-zero aligned error **without any spatial or temporal
  degradation**.
* **Lag estimator** assumes one constant lag. It recovered every injected
  pure delay exactly. It cannot describe variable delays, and it is
  undefined below 50% coverage.
* **Validity thresholds** (50% overlap, 50% valid frames, 25% band) are
  pragmatic choices fixed before the evaluation. They were not tuned and
  not validated. Different thresholds would change undefined counts.
* **Normalised jerk was omitted.** It is not appropriate for unsegmented
  rhythmic movement (Balasubramanian et al., 2015). Smoothness is therefore
  not assessed. In real signing, movement quality can also carry meaning
  (Bragg et al., 2019).
* **Runtime** (mean ≈25 ms per pair, all channels) was measured on one
  cloud container. It depends on the machine and implementation, and is
  not avatar responsiveness or end-to-end latency.

## 4. Statistical limitations

* The analysis is exploratory and descriptive. There are no significance
  tests, and the many cells are not corrected for multiplicity.
* Bootstrap CIs describe variability across *synthetic* sequences from one
  generator. They do not generalise to real data.
* Many CIs are very narrow because the perturbations are deterministic
  functions of a few random draws. Narrow intervals here indicate generator
  regularity, not strong evidence about the world.
* Spearman ρ includes the undegraded reference at severity 0. For the
  constructed selective condition this makes ρ reflect mostly the 3-frame
  delay, not the masking (see README findings). This was a property of the
  frozen plan and is reported as is.
* Paired differences are undefined where the reference value is undefined,
  e.g. alignment-error reduction when the reference error is 0.

## 5. Scope limitations

* 2D only, a single nominal frame rate, and one generator family.
* Degradations are idealised: i.i.d. Gaussian noise, independent random
  missingness and a single block, a linear-interpolation jitter model, and
  a stall-at-start delay. Real tracking errors are correlated and
  content-dependent.
* The literature review is targeted, not systematic. One specified source
  (DFKI) was inaccessible and one (Springer UAIS 2026) was abstract-only.
* No claims are made about legal compliance, accessibility conformance or
  real-world inclusiveness.
