# Errata and presentation corrections

This file lists corrections made **after** the frozen evaluation (commit
`0b23a36`). None of them changes a frozen number, script, seed, threshold
or file. The frozen outputs are still verifiable with
`python scripts/verify_frozen.py`.

## E1 — Selective-missingness row of the sensitivity heatmap (presentation)

**Issue.** Frozen Figure 3 (`results/figures/fig3_sensitivity.png`) and
`results/sensitivity.csv` compute Spearman ρ between severity and metric
value. Per the frozen plan, they include the **undegraded reference** as
severity 0. For `selective_hand_missing`, every non-zero severity also
contains a 3-frame playback delay, which the reference does not. The
positive ρ values in that row (for example +0.35 for unaligned error)
therefore mainly reflect the delay, **not** the effect of masking. Within
the selective condition itself, unaligned error *decreases* as more hand
frames are masked (Figure 2; 0.067 → 0.035 nu).

**Correction.** A separate artifact,
`results/figures_corrected/fig3_sensitivity_corrected.png` (made by
`scripts/corrected_figures.py`), shows the frozen values with the selective
row marked "excluded †" and an explanatory note. No new statistic was
computed. The original figure and CSV are unchanged and still listed in
the manifest. The README and dashboard show both figures, labelled.

## E2 — Counting of evaluated pairs (clarification)

The statement "4,800 evaluated pairs" (protocol §6, README) includes
**150 undegraded reference comparisons** (each sequence compared with an
identical copy, the paired baseline) and **4,650 degraded comparisons**
(150 sequences × 31 degraded condition-severity cells).

## E3 — Range of alignment-error reduction (clarification)

Under a pure playback delay, DTW alignment removed **91–99%** of the
unaligned error for the **pooled** means (1–12 frames). Across **individual
complexity levels** the range is **88–99%**; the lowest value is high
complexity at a 12-frame delay. Both figures come from
`results/summary.csv` (metric `alignment_error_reduction`, channel `all`).
