# SignEval — Trustworthy Evaluation of AI-Powered Signing Avatars

**An independent, AI-assisted research prototype about when technical
motion metrics can, and cannot, be trusted.**

> **Scope.** All data are *synthetic, abstract landmark trajectories* (body,
> hand and face channels built from sums of sinusoids). They are **not sign
> language**. No signing avatar, signer or human participant is involved.
> Technical metrics **cannot substitute** for Deaf-led linguistic and
> usability evaluation. Empirical human validation was **not performed**.

## Two-minute summary

**Problem.** Signing avatars are often assessed with motion metrics: how
far generated landmarks are from a reference. Such numbers are easy to
compute and easy to over-trust. Earlier work stresses that quality depends
on comprehension, naturalness and Deaf community acceptance (e.g. the
EASIER evaluation, Dimou et al. 2022; the WFD–WASLI statement). It also
notes that pose metrics struggle with timing and missing keypoints
(Ham2Pose, 2022).

**Question.** How do standard technical metrics behave when motion is
degraded in controlled ways? In particular, can they report good
performance when information is missing, delayed or distorted?

**Approach.** 150 synthetic sequences across 3 complexity levels. 31
predeclared degradation conditions plus an undegraded reference, all
**paired** on the same sequences (4,800 comparisons: 150 reference and
4,650 degraded). Metrics are reported per channel and never combined into
one score. The protocol was **frozen before the evaluation run** (commit
`0b23a36`), and the results are checksummed.

**Main findings (synthetic, exploratory):**

1. **Alignment conceals delay.** DTW alignment removed **91–99%** of the
   error caused by a pure playback delay (pooled means; **88–99%** within
   individual complexity levels). A separate lag estimator recovered every
   injected delay exactly.
2. **Missing observations can lower measured error.** Pure missingness left
   error at 0 even with the hand channel absent. In a constructed example,
   removing the fastest hand frames lowered overall error from **0.067 to
   0.035 nu**.
3. **Missing data can look like timing distortion under DTW.** A 30%
   missing hand block, with no motion change, produced **2.9 frames** of
   warping and 0.062 nu of aligned error. That is more than a real 3-frame
   delay (0.14 frames, 0.003 nu).

**So what.** Technical metrics are useful diagnostics only when reported
side by side with coverage and timing, with undefined cases shown
explicitly. Whether any of them relates to human perception is untested.
A Deaf-led validation study is proposed
([protocol](docs/human_validation_protocol.md)).

## Research questions

1. How sensitive are technical metrics to spatial and temporal degradation?
2. Can temporal alignment conceal timing errors?
3. How does missing hand/face information affect evaluation reliability?
4. How do metrics behave across synthetic motion-complexity levels?
5. Which aspects of avatar quality need human-centred and linguistic validation?
6. How can technical and human-centred evaluation complement each other?

## Architecture and methodology

```
src/generation.py    synthetic trajectories (seeded, independent stream per complexity level)
src/degradation.py   paired degradations: noise, random/block/selective missingness, jitter, delay, combined
src/metrics.py       coverage, unaligned error, DTW (validity rules), lag, offset, warping, runtime
src/experiments.py   paired experiment runner            ┐ frozen at 0b23a36,
src/analysis.py      paired diffs, bootstrap CIs, figures ┘ SHA-256 in results/manifest.json
app.py               Streamlit research demonstrator (interactive examples + frozen results)
scripts/             verify_frozen.py, reproduce.py, corrected_figures.py
```

* **Data.** 2D landmarks (body 6, hand 8, face 6). Duration 60–120 frames
  at a nominal 30 fps. Complexity = number and frequency range of
  sinusoidal components, a generator setting, not people or signing styles.
* **Missing data.** Boolean masks, never zero coordinates. Error is computed
  only on jointly observed landmarks, and coverage is reported separately.
  A comparison with no joint observations is *undefined*, never 0.
* **DTW.** Frames need ≥50% observed landmarks, and ≥50% of frames must be
  valid. Cells with <50% joint landmarks are forbidden. Sakoe–Chiba band
  of 25%; error normalised by path length. Thresholds are pragmatic and
  unvalidated.
* **Timing.** Kept as separate quantities: injected delay (a parameter),
  estimated constant lag, DTW mean offset and non-uniform warping, and
  metric-computation runtime (software, not avatar latency).
* **Statistics.** Mean, median and paired difference from the reference
  per sequence. Exploratory 95% percentile bootstrap CIs resampling whole
  sequences (stratified for pooled results; 2,000 resamples, fixed seed).
  Spearman ρ is descriptive. No significance tests.
* **Omitted.** Normalised jerk, which is unsuitable for unsegmented
  rhythmic motion (Balasubramanian et al. 2015).

Full details: [frozen experiment protocol](docs/experiment_protocol.md).

## Findings

Pooled means over 150 sequences, with the 95% bootstrap CI of the paired
difference from the reference in brackets; nu = normalised units.

| Observation | Value |
|---|---|
| 12-frame delay: unaligned error | 0.153 nu [0.149, 0.158] |
| 12-frame delay: DTW-aligned error | 0.0135 nu [0.0128, 0.0142] |
| Alignment-error reduction, delays 1–12 frames | 91–99% pooled; 88–99% per complexity level |
| Injected delay recovered by lag estimator | 2,400 / 2,400 channel-level comparisons |
| DTW mean offset at 12-frame delay | 10.3 frames (boundary effect) |
| Constructed selective missingness (60% fastest hand frames removed), overall unaligned error | 0.035 nu [0.034, 0.037], vs 0.067 nu for the delay alone |
| Combined degradation, step 4 vs step 3 overall unaligned error | 0.065 vs 0.082 nu (step 4 removes the hand channel) |
| 30% hand block missing, hand DTW error / warping | 0.062 nu / 2.9 frames (no motion change) |
| Hand DTW undefined at 60% random / block hand missingness | 141/150, 150/150 |
| Spatial noise σ = 0.04: unaligned = DTW-aligned error | 0.050 nu; alignment reduction 0% |
| Jitter SD 2 frames: unaligned error, warping | 0.036 nu, 0.82 frames; alignment removes 0–33% |
| High complexity: error lower at 12 than at 6 frames delay | 62% of sequences (non-monotonic) |
| Metric runtime per pair (all channels) | mean 25 ms, median 23 ms (one cloud container) |

![Figure 1](results/figures/fig1_alignment_concealment.png)

*Figure 1 (frozen). Unaligned error (solid line, circles) rises with
injected delay, while DTW-aligned error (dashed line, squares) stays near
zero. The estimated lag (diamonds) lies on the identity line.*

![Figure 2](results/figures/fig2_missingness_bias.png)

*Figure 2 (frozen). Hand coverage falls with missingness. Overall
unaligned error stays at 0 under pure missingness, and falls in the
constructed selective example (0 on its x-axis = delay only).*

![Figure 3 corrected](results/figures_corrected/fig3_sensitivity_corrected.png)

*Figure 3, corrected presentation. Spearman ρ between severity and each
metric; every cell is labelled with its value. The selective-missingness
row is excluded because its frozen ρ compared against the undelayed
reference. The original frozen figure is unchanged at
[results/figures/fig3_sensitivity.png](results/figures/fig3_sensitivity.png);
see [errata](docs/errata.md).*

### Interpretation

* **Established methods:** DTW alignment and landmark-error measures are
  standard in sign language production research. They were used here, not
  invented.
* **Observed (synthetic only):** alignment hides delay; missingness can
  hide or lower error; DTW converts missing data into apparent warping.
  Different metrics captured different degradations. Noise gave no
  alignment benefit, which contradicted the owner's prior expectation.
* **Plausible explanations:** error scales with local speed, so removing
  fast frames removes large errors. Near-periodic motion makes the delay
  effect non-monotonic.
* **Untested hypotheses:** that any metric here predicts comprehension,
  naturalness or acceptance of real signing.
* **Future human validation:** a Deaf-led, counterbalanced repeated-measures
  study with ordinal mixed-effects models
  ([protocol](docs/human_validation_protocol.md)).

## Dashboard

`streamlit run app.py` opens a single page with three parts:
* the three highlighted findings;
* an **interactive example**, generated from seeds 5000–5099 and kept
  separate from the protected development and evaluation seeds, with
  channel metrics and explicit warnings for low coverage, undefined
  metrics and DTW artifacts;
* the **frozen results**, read-only, with a live SHA-256 check.

![Dashboard: findings](docs/img/dashboard_findings.png)

*Screenshot 1. Scope warning and the three findings, with values read from
`results/summary.csv`.*

![Dashboard: interactive example](docs/img/dashboard_interactive.png)

*Screenshot 2. Interactive example: a 30% contiguous hand block is
missing. The hand trace (dashed orange line with x markers) has a gap
where data are missing; the reference is a solid blue line.*

![Dashboard: metrics and warnings](docs/img/dashboard_metrics_warnings.png)

*Screenshot 3. Channel metrics for that example. Unaligned error is 0,
but DTW reports 0.039 nu and 2.81 frames of warping, and the page warns
that missing data appear as timing distortion. Below that: the frozen
results with 6/6 archived files verified.*

The dashboard uses descriptive labels, keyboard-operable standard widgets,
text descriptions and non-colour cues. It has not been audited, and no
accessibility conformance is claimed.

## Reproduce

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt            # exact tested versions, Python 3.13
ruff check . && pytest -q                  # lint and tests (includes dashboard smoke test)
python scripts/verify_frozen.py            # SHA-256 check of frozen inputs and outputs
python scripts/reproduce.py --split dev    # re-run in a temporary copy and compare (~30 s)
python scripts/reproduce.py --split eval   # same for the frozen benchmark (~2–3 min)
streamlit run app.py                       # dashboard
```

`scripts/reproduce.py` copies the code to a temporary directory, runs the
experiment and analysis there, and compares every value with the archive.
Only wall-clock runtime is excluded. It never writes to `results/`.
Running `python -m src.experiments --split eval` directly **would overwrite
the archived results**; use the script instead. Figure export needs
Kaleido with a Chrome/Chromium binary (`BROWSER_PATH`).

## Limitations

* Synthetic, 2D, single-generator data. No handshapes, non-manual grammar,
  signing space or prosody, so the results cannot be generalised to real
  signing.
* Detecting injected errors shows that the metrics behave as designed, not
  that they are valid measures of perceived quality.
* Severities and validity thresholds are pragmatic modelling choices and
  were not validated.
* No smoothness metric.
* CIs describe variation in a synthetic generator. There is no correction
  for multiplicity.
* One specified literature source (DFKI) was inaccessible, and one
  (Springer UAIS 2026) was abstract-only.
* No claims of demographic fairness, linguistic correctness, real-world
  accessibility or regulatory compliance.

More: [limitations](docs/limitations.md) ·
[responsible AI](docs/responsible_ai.md) · [errata](docs/errata.md).

## Future research

* Run the co-designed, Deaf-led human study and estimate associations
  between technical metrics and human outcomes, with uncertainty.
* Test the identified failure modes on real pose-tracking data with
  genuine occlusion and tracking loss.
* Develop timing measures that remain valid under incomplete coverage.

## AI-assistance disclosure and authorship

* **Project owner:** wrote the project brief, research questions and
  constraints. Answered the research-design questions, including
  expectations stated before any results existed. Approved recommendations,
  the frozen design and each stage. Set the presentation corrections.
* **AI assistant (Claude Code):** did the literature retrieval and
  summaries, and wrote all code, tests, the experiment runs, figures,
  dashboard and documentation drafts.

The owner did not independently implement the software or verify the
literature. Details are in
[owner_contributions.md](docs/owner_contributions.md).

## Documentation

[Literature review](docs/literature_review.md) ·
[Research design and owner decisions](docs/research_design.md) ·
[Experiment protocol (frozen)](docs/experiment_protocol.md) ·
[Human-validation protocol](docs/human_validation_protocol.md) ·
[Responsible AI](docs/responsible_ai.md) ·
[Limitations](docs/limitations.md) · [Errata](docs/errata.md) ·
[Interview guide](docs/interview_guide.md) ·
[Progress log](docs/progress.md) · [Licence (MIT)](LICENSE)
