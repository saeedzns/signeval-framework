# Responsible AI considerations

*Drafted by an AI assistant (Claude Code) and reviewed by the project owner.
This is a research prototype about measurement. It is not a deployed
system.*

## 1. Technical verification vs empirical human validation

| | Done? | What it supports |
|---|---|---|
| **Technical verification**: unit tests, hand-calculated examples, frozen protocol, checksummed results, reproduction script | Yes | The code computes the defined metrics correctly on synthetic data, and the reported numbers are the numbers produced |
| **Empirical human validation**: Deaf participants, sign language experts | **No** (protocol proposed in `human_validation_protocol.md`) | It would be needed for any claim about comprehension, naturalness, usability, trust, acceptance or linguistic quality |

Nothing in this project demonstrates demographic fairness, linguistic
correctness, real-world accessibility, or legal or regulatory compliance.

## 2. Measurement bias and missing information

* Error computed only on observed landmarks is **biased by what is
  missing**. In the frozen experiment, removing landmarks left error
  unchanged or **lowered** it (constructed example: 0.067 → 0.035 nu). The
  same mechanism could favour systems or recordings that fail to track
  difficult, fast or occluded movements, such as hands and faces.
* **Mitigation in SignEval:** coverage is reported next to every error.
  Comparisons are *undefined*, never zero, when nothing is jointly observed.
  DTW refuses sparsely observed paths. Undefined counts are reported for
  every cell.

## 3. Limitations of alignment

* DTW alignment removed 91–99% (pooled; 88–99% per complexity level) of the
  error caused by a pure delay. An aligned metric alone would rate a
  delayed output as almost perfect. Timing must be reported separately
  (estimated lag, warping).
* DTW also produced **apparent timing distortion from missing data alone**.
  Its warping is not a reliable timing measure when coverage is incomplete.

## 4. Metric uncertainty and transparent failure reporting

* Results carry exploratory bootstrap intervals over whole sequences. The
  intervals describe variability in a synthetic generator, not real-world
  uncertainty.
* Negative, null and non-monotonic results are reported: no alignment
  benefit under noise, and non-monotonic delay error at high complexity.
* One presentation problem in a frozen figure is corrected openly in
  `errata.md`, and the original is kept.
* Validity thresholds are pragmatic and unvalidated. They are documented,
  not hidden.

## 5. Human oversight and participatory evaluation

* Technical metrics should serve as **diagnostics for developers**, not as
  pass/fail gates or as evidence that an avatar is acceptable.
* Quality criteria, acceptable uses and evaluation methods should be
  defined **with and led by Deaf communities** and sign language experts
  (see `human_validation_protocol.md`).
* There is deliberately no single "quality score". Combining metrics into
  one number would hide exactly the failure modes this project documents.

## 6. Linguistic and cultural appropriateness

Signed languages are full languages with grammar expressed through the
hands, face, body and space, and with cultural and regional variation.
Motion similarity cannot capture meaning, grammatical facial expressions,
prosody or cultural fit. Smoother motion is not necessarily better, because
movement quality itself can carry meaning. Synthetic complexity levels in
this project are not signing styles, languages or groups of people.

## 7. Risk of replacing qualified human signers and interpreters

The WFD and WASLI caution against using signing avatars as a replacement
for human signers, because avatars do not match the quality of qualified
interpreters and translators. Good technical metric values could be misused
to justify such replacement. SignEval's results argue against this: the
metrics can look good while important information is missing or delayed.
Any deployment decision must involve Deaf communities, keep human
interpretation available, and must not rely on technical scores.

## 8. Accessibility of this project's own tools

The dashboard uses:
* descriptive labels;
* keyboard-operable standard widgets;
* text descriptions of figures;
* line styles and markers in addition to colour;
* readable contrast.

It has **not** been audited and claims **no** accessibility conformance or
certification.
