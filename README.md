# SignEval — Trustworthy Evaluation of AI-Powered Signing Avatars

**Status: Stage B complete (framework, tests, frozen exploratory experiment).
Stage C (dashboard, human-validation protocol, final documentation) is
pending.**

SignEval is an independent, **AI-assisted** research prototype. It asks
when technical motion metrics can be trusted, and when they report
apparently good performance despite missing information, timing errors or
delay. All data are **synthetic, abstract landmark trajectories**
(body / hand / face channels built from sums of sinusoids). They are
**not sign language**. No signing avatar, signer or human participant is
involved, and technical metrics **cannot substitute** for Deaf-led
linguistic and usability evaluation.

## Research questions

1. How sensitive are technical metrics to spatial and temporal degradation?
2. Can temporal alignment conceal timing errors?
3. How does missing hand/face information affect evaluation reliability?
4. How do metrics behave across synthetic motion-complexity levels?
5. Which aspects of avatar quality need human-centred and linguistic validation?
6. How can technical and human-centred evaluation complement each other?

## Method (short)

* 3 complexity levels × 50 independent evaluation sequences (seeds
  1000–1049, an independent random stream per level). Separate development
  seeds 0–9 were used only to check the pipeline.
* 31 predeclared degradation cells plus the undegraded reference, all
  **paired** on the same sequence: spatial noise, random and block
  (structured) hand missingness, random face missingness, temporal jitter,
  playback delay, combined, and a **constructed** selective-missingness
  example. 4,800 evaluated pairs.
* Metrics per channel: coverage, unaligned error, DTW distance and
  DTW-aligned error (with explicit validity rules), estimated lag, DTW
  offset and warping, and computation runtime. Missing landmarks use
  boolean masks, never zeros. Undefined comparisons are reported, never
  scored 0.
* Exploratory 95% bootstrap CIs, resampling whole sequences. No
  significance tests.
* The protocol was frozen in commit `0b23a36` **before** the evaluation run
  ([protocol](docs/experiment_protocol.md); hashes in
  [`results/manifest.json`](results/manifest.json)).

## Findings (synthetic data; exploratory)

Values are pooled means over 150 sequences (95% bootstrap CI of the paired
difference from the undegraded reference). "nu" means normalised units.

**1. Alignment conceals delay (RQ2).** For a pure playback delay, DTW
alignment removed **91–99%** of the unaligned error (pooled; 88–99% within
each complexity level). At 12 frames, the unaligned error was 0.153 nu
[0.149, 0.158], while the DTW-aligned error was 0.0135 nu [0.0128, 0.0142]. A separate constant-lag estimator recovered
the injected delay **exactly in all 2,400 channel-level comparisons**. The
DTW path offset under-estimated it (mean 10.3 frames for a 12-frame delay)
because of the start-up stall and path boundaries.

![Figure 1](results/figures/fig1_alignment_concealment.png)

*Figure 1. Top row: unaligned error (solid line, circles) rises with
injected delay, while DTW-aligned error (dashed line, squares) stays near
zero. Bottom row: the estimated lag (diamonds) lies on the identity line.*

**2. Missing landmarks can make error look good (RQ3).**
* Pure missingness left the observed error at exactly 0, even with the
  hand channel completely absent (overall coverage 0.60, hand coverage 0).
* In the **constructed** example (3-frame delay, then masking the fastest
  hand frames), the overall unaligned error **fell** from 0.067 nu (delay
  only) to 0.035 nu [0.034, 0.037] as 60% of hand frames were removed.
  The hand-channel error fell from 0.141 to 0.101 nu.
* In the combined condition, the most severe step (4) had a **lower**
  overall unaligned error (0.065 nu) than step 3 (0.082 nu), because step 4
  removes the hand channel entirely.

![Figure 2](results/figures/fig2_missingness_bias.png)

*Figure 2. Top row: hand coverage falls linearly with severity. Bottom
row: overall unaligned error stays at 0 under pure missingness, and falls
in the constructed selective-missingness example.*

**3. DTW turns missing data into apparent timing distortion.** With 30% of
hand frames missing in one block and *no* spatial or temporal change, the
hand-channel DTW reported 0.062 nu aligned error and 2.9 frames of warping.
That is more than under a genuine 3-frame delay (0.003 nu, 0.14 frames).

**4. Undefined comparisons are frequent and reported.** DTW on the hand
channel was undefined in 141/150 sequences at 60% random hand missingness,
and in 150/150 at 60% block missingness. Face-channel DTW was undefined in
117/150 sequences at 60% face missingness. The lag estimator was undefined
whenever coverage was below 50%. None of these were scored as zero.

**5. Sensitivity across degradation types (RQ1, RQ4).**
* Spatial noise raised unaligned and DTW-aligned error identically
  (0.050 nu at σ = 0.04). Alignment reduced the error by **0%**. This did
  not match the owner's expectation that alignment might partly compensate.
* Temporal jitter raised unaligned error (0.036 nu at 2 frames SD) and
  warping (0.82 frames). Alignment removed 0–33% of the error.
* Errors under small delays and jitter increased from low to high
  complexity. Under the largest delay, error was **non-monotonic** for
  high complexity: it was lower at 12 than at 6 frames in 62% of
  high-complexity sequences, consistent with near-periodic motion
  realigning with itself.

![Figure 3](results/figures/fig3_sensitivity.png)

*Figure 3. Spearman ρ between severity and each metric (all channels,
pooled). Each cell is labelled with its value. "n/a" means the metric was
constant or undefined. The selective row includes the undelayed reference
at severity 0, so its positive ρ mainly reflects the 3-frame delay.*

**Runtime.** Computing all metrics for one pair and all channels took a
mean of 25 ms (median 23 ms) on a single cloud container. This measures the
software, not avatar latency.

### Interpretation

* **Established method:** DTW-based alignment and pose-error measures are
  common in sign language production research. This project used them;
  it did not invent them.
* **Observed (synthetic):** alignment hides delay, and missingness hides or
  even lowers error. No single metric captured every degradation:
  coverage, aligned and unaligned error, lag and warping each responded to
  different perturbations.
* **Plausible explanation:** in these generators, error scales with local
  speed, so removing fast frames removes large errors. Periodic motion
  explains the non-monotonic delay effect.
* **Untested:** whether any of these metric values relate to human
  perception of real signing. This needs a co-designed human study
  (Stage C protocol).

## Reproduce

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
ruff check . && pytest -q
python -m src.experiments --split eval   # ~2 min, writes results/replications.csv
python -m src.analysis --split eval      # summary, sensitivity, figures, manifest
```

Static figure export uses Plotly with Kaleido, which needs a Chrome or
Chromium binary (`BROWSER_PATH`). Use `--no-figures` to skip it.

## Documentation

[Literature review](docs/literature_review.md) ·
[Research design and owner decisions](docs/research_design.md) ·
[Frozen experiment protocol](docs/experiment_protocol.md) ·
[Limitations](docs/limitations.md) ·
[Contributions and AI disclosure](docs/owner_contributions.md) ·
[Progress log](docs/progress.md)

## Authorship

The project brief, research questions, research-design answers and
approvals came from the project owner. The literature retrieval, code,
tests, experiments and documentation were produced by an AI assistant
(Claude Code) under the owner's direction. See
[owner_contributions.md](docs/owner_contributions.md).
