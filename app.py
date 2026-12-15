"""SignEval research demonstrator (Streamlit, single page).

Run:  streamlit run app.py

Two clearly separated parts:
* Interactive examples: newly generated synthetic sequences using
  interactive seeds 5000-5099 only (never the protected development or
  evaluation seeds). They are illustrations, not results.
* Frozen benchmark: read-only display of the archived results in results/.

Trajectories are abstract synthetic signals, not sign language. There is
deliberately no combined "quality score".
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src import metrics
from src.degradation import CONDITIONS, degrade, injected_delay
from src.generation import CHANNEL_SLICES, COMPLEXITY_LEVELS, DEV_SEEDS, EVAL_SEEDS, generate

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
INTERACTIVE_SEEDS = range(5000, 5100)
assert not set(INTERACTIVE_SEEDS) & (set(DEV_SEEDS) | set(EVAL_SEEDS)), "protected seeds must not be reused"

REF_STYLE = {"color": "#1f4e9c", "dash": "solid"}
DEG_STYLE = {"color": "#b3480b", "dash": "dash"}
STATUS_TEXT = {
    metrics.NO_JOINT: "undefined: no landmark is observed in both sequences, so there is nothing to compare",
    metrics.FEW_FRAMES: "undefined: fewer than 50% of frames (or landmark-frames) are sufficiently observed",
    metrics.NO_PATH: "undefined: no alignment path passes only through sufficiently observed frame pairs",
}
CONDITION_LABELS = {
    "reference": "Reference (no degradation)",
    "spatial_noise": "Spatial landmark noise (σ, nu)",
    "hand_missing_random": "Missing hand landmarks at random (probability)",
    "hand_missing_block": "Missing hand landmarks in one contiguous block (fraction of frames)",
    "face_missing_random": "Missing facial landmarks at random (probability)",
    "temporal_jitter": "Temporal jitter (SD, frames)",
    "playback_delay": "Playback delay (frames)",
    "combined": "Combined degradation (step 1-4)",
    "selective_hand_missing": "Constructed: 3-frame delay + fastest hand frames removed (fraction)",
}


# ------------------------------------------------------------ data helpers


def interactive_example(complexity: str, seed: int, condition: str, severity: float):
    """Generate one interactive pair and its metrics (all channels)."""
    if seed not in INTERACTIVE_SEEDS:
        raise ValueError("interactive examples must use seeds 5000-5099")
    ref = generate(seed, complexity)
    deg = degrade(ref, condition, severity)
    rows, runtime_ms = metrics.evaluate_pair(ref, deg)
    return ref, deg, pd.DataFrame(rows), runtime_ms


def channel_warnings(row: pd.Series) -> list[str]:
    """Plain-language warnings for one channel's metric row."""
    out = []
    if row.coverage < metrics.MIN_FRAME_OVERLAP:
        out.append(f"Coverage is {row.coverage:.0%}, below 50%: spatial error is based on few observations "
                   "and may look better than the motion it describes.")
    elif row.coverage < 1:
        out.append(f"Coverage is {row.coverage:.0%}: errors are computed only on observed landmarks.")
    for col, name in (("status_unaligned", "Unaligned error"), ("status_dtw", "DTW metrics"),
                      ("status_lag", "Estimated lag")):
        if row[col] != metrics.OK:
            out.append(f"{name} {STATUS_TEXT[row[col]]}.")
    if row.status_unaligned == metrics.OK and row.status_dtw == metrics.OK and row.unaligned_error == 0 \
            and row.dtw_aligned_error > 0:
        out.append("DTW reports error and warping although the frame-by-frame error is zero. When frames are "
                   "missing, DTW must still match every reference frame, so missing data can appear as timing "
                   "distortion (see finding 3).")
    if row.status_unaligned == metrics.OK and row.status_dtw == metrics.OK and row.unaligned_error > 0:
        reduction = 1 - row.dtw_aligned_error / row.unaligned_error
        if reduction < -1e-9:
            out.append("DTW reports MORE error than the frame-by-frame comparison. When frames are missing, "
                       "DTW must still match every reference frame, so missing data can appear as timing "
                       "distortion (see finding 3).")
        if reduction > 0.5:
            out.append(f"Alignment removes {reduction:.0%} of the unaligned error: check the lag and warping "
                       "before trusting the aligned error.")
    return out


def load_frozen():
    summary = pd.read_csv(RESULTS / "summary.csv")
    sensitivity = pd.read_csv(RESULTS / "sensitivity.csv")
    manifest = json.loads((RESULTS / "manifest.json").read_text())
    return summary, sensitivity, manifest


def frozen_cell(summary, condition, severity, metric, channel="all", complexity="pooled") -> pd.Series:
    q = summary[(summary.condition == condition) & (summary.severity == severity) & (summary.metric == metric)
                & (summary.channel == channel) & (summary.complexity == complexity)]
    if len(q) != 1:
        raise KeyError((condition, severity, metric, channel, complexity))
    return q.iloc[0]


def key_findings(summary) -> dict[str, float]:
    """Numbers shown in the three highlighted findings (all from summary.csv)."""
    f = lambda *a: float(frozen_cell(summary, *a)["mean"])  # noqa: E731
    per_level = [f("playback_delay", d, "alignment_error_reduction", "all", lvl)
                 for d in (1, 3, 6, 12) for lvl in COMPLEXITY_LEVELS]
    pooled = [f("playback_delay", d, "alignment_error_reduction") for d in (1, 3, 6, 12)]
    return {
        "delay12_unaligned": f("playback_delay", 12, "unaligned_error"),
        "delay12_aligned": f("playback_delay", 12, "dtw_aligned_error"),
        "reduction_pooled_min": min(pooled), "reduction_pooled_max": max(pooled),
        "reduction_level_min": min(per_level), "reduction_level_max": max(per_level),
        "delay3_unaligned": f("playback_delay", 3, "unaligned_error"),
        "selective60_unaligned": f("selective_hand_missing", 0.6, "unaligned_error"),
        "selective60_hand_coverage": f("selective_hand_missing", 0.6, "coverage", "hand"),
        "block30_hand_dtw": f("hand_missing_block", 0.3, "dtw_aligned_error", "hand"),
        "block30_hand_warping": f("hand_missing_block", 0.3, "dtw_warping_frames", "hand"),
        "delay3_hand_dtw": f("playback_delay", 3, "dtw_aligned_error", "hand"),
        "delay3_hand_warping": f("playback_delay", 3, "dtw_warping_frames", "hand"),
    }


def verify_outputs(manifest) -> tuple[int, int]:
    """(matching, total) SHA-256 checks of the archived output files."""
    items = manifest["output_hashes_sha256"].items()
    ok = sum((ROOT / p).exists() and hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h for p, h in items)
    return ok, len(items)


def centroid_x(seq, channel: str) -> np.ndarray:
    """Mean x-coordinate of a channel's observed landmarks per frame (NaN if none observed)."""
    sl = CHANNEL_SLICES[channel]
    x = np.where(seq.mask[:, sl], seq.coords[:, sl, 0], np.nan)
    with np.errstate(all="ignore"):
        counts = seq.mask[:, sl].sum(axis=1)
        return np.where(counts > 0, np.nansum(x, axis=1) / np.maximum(counts, 1), np.nan)


def fmt(value, status=metrics.OK, digits=4) -> str:
    return "undefined" if status != metrics.OK or pd.isna(value) else f"{value:.{digits}f}"


# ---------------------------------------------------------------------- UI


def main() -> None:  # pragma: no cover - exercised by the AppTest smoke test
    import plotly.graph_objects as go
    import streamlit as st
    from plotly.subplots import make_subplots

    st.set_page_config(page_title="SignEval research demonstrator", layout="wide")
    st.title("SignEval — when can technical motion metrics be trusted?")
    st.warning(
        "**Synthetic data only.** All trajectories are abstract mathematical signals in three channels "
        "(body, hand, face). They are **not sign language**, and nothing here evaluates a real signing "
        "avatar. Technical metrics are shown side by side and are **never combined into a quality score**. "
        "They do not measure linguistic correctness, comprehensibility, naturalness or acceptance."
    )

    summary, sensitivity, manifest = load_frozen()
    k = key_findings(summary)

    st.header("Three findings from the frozen benchmark")
    st.caption("150 synthetic sequences, protocol frozen in commit "
               f"{manifest['code_commit'][:7]}. Pooled means. nu = normalised units.")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("1. Alignment can conceal delay")
        st.markdown(
            f"With a 12-frame playback delay, the **unaligned error was {k['delay12_unaligned']:.3f} nu** "
            f"but the **DTW-aligned error only {k['delay12_aligned']:.4f} nu**. Across delays, alignment "
            f"removed {k['reduction_pooled_min']:.0%}–{k['reduction_pooled_max']:.0%} of the error (pooled; "
            f"{k['reduction_level_min']:.0%}–{k['reduction_level_max']:.0%} within individual complexity "
            "levels). A separate lag estimate is needed to see the delay."
        )
    with c2:
        st.subheader("2. Missing data can lower measured error")
        st.markdown(
            f"In a **constructed** example (3-frame delay, then removing the fastest hand frames), "
            f"overall unaligned error fell from **{k['delay3_unaligned']:.3f} nu** to "
            f"**{k['selective60_unaligned']:.3f} nu** while hand coverage fell to "
            f"{k['selective60_hand_coverage']:.0%}. Lower error here means *less evidence*, not better motion."
        )
    with c3:
        st.subheader("3. Missing data can look like timing distortion")
        st.markdown(
            f"With 30% of hand frames missing in one block and **no** spatial or temporal change, hand-channel "
            f"DTW reported **{k['block30_hand_dtw']:.3f} nu** aligned error and "
            f"**{k['block30_hand_warping']:.1f} frames** of warping. A real 3-frame delay gave "
            f"{k['delay3_hand_dtw']:.3f} nu and {k['delay3_hand_warping']:.2f} frames."
        )

    # ------------------------------------------------------ interactive part
    st.divider()
    st.header("Interactive example")
    st.info("**Exploratory illustration, not part of the frozen benchmark.** Sequences are generated on demand "
            "from interactive seeds 5000–5099, which are separate from the protected development (0–9) and "
            "evaluation (1000–1049) seeds. Values here are single examples, not results.")
    cols = st.columns(4)
    complexity = cols[0].selectbox("Synthetic motion complexity", COMPLEXITY_LEVELS, index=1,
                                   help="Generator setting only; not a property of people or signing styles.")
    seed = cols[1].number_input("Interactive seed (5000–5099)", min_value=5000, max_value=5099, value=5000,
                                step=1, help="Selects which synthetic reference sequence is generated.")
    condition = cols[2].selectbox("Degradation type", list(CONDITIONS), index=6, key="condition",
                                  format_func=lambda c: CONDITION_LABELS[c])
    severity = cols[3].select_slider("Degradation severity (predeclared levels)",
                                     options=list(CONDITIONS[condition]), key=f"severity_{condition}",
                                     value=CONDITIONS[condition][min(1, len(CONDITIONS[condition]) - 1)])
    ref, deg, table, runtime_ms = interactive_example(complexity, int(seed), condition, severity)

    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06,
                        subplot_titles=[f"{ch} channel" for ch in CHANNEL_SLICES])
    t = np.arange(ref.n_frames)
    for i, ch in enumerate(CHANNEL_SLICES, start=1):
        fig.add_trace(go.Scatter(x=t, y=centroid_x(ref, ch), name="Reference", legendgroup="ref",
                                 showlegend=i == 1, line=REF_STYLE, mode="lines"), row=i, col=1)
        fig.add_trace(go.Scatter(x=t, y=centroid_x(deg, ch), name="Degraded (gaps = missing)",
                                 legendgroup="deg", showlegend=i == 1, line=DEG_STYLE, mode="lines+markers",
                                 marker={"symbol": "x", "size": 4}, connectgaps=False), row=i, col=1)
        fig.update_yaxes(title_text="mean x (nu)", row=i, col=1)
    fig.update_xaxes(title_text="Frame (30 frames = 1 s nominal)", row=3, col=1)
    fig.update_layout(height=620, template="simple_white", legend={"orientation": "h", "y": 1.08},
                      margin={"t": 60})
    st.plotly_chart(fig, width="stretch")
    n_missing = int((~deg.mask).sum())
    st.caption(
        f"Text description: three stacked line charts show the mean horizontal position of each channel over "
        f"{ref.n_frames} frames. The reference is a solid blue line; the degraded sequence is a dashed orange "
        f"line with x markers, broken where all of a channel's landmarks are missing. Condition: "
        f"{CONDITION_LABELS[condition]} at severity {severity}; injected delay "
        f"{injected_delay(condition, severity)} frames; {n_missing} of {deg.mask.size} landmark-frames missing."
    )

    st.subheader("Channel metrics for this example")
    shown = pd.DataFrame({
        "Channel": table.channel,
        "Coverage": [f"{v:.0%}" for v in table.coverage],
        "Unaligned error (nu)": [fmt(v, s) for v, s in zip(table.unaligned_error, table.status_unaligned,
                                                           strict=True)],
        "DTW-aligned error (nu)": [fmt(v, s) for v, s in zip(table.dtw_aligned_error, table.status_dtw,
                                                             strict=True)],
        "Estimated lag (frames)": [fmt(v, s, 0) for v, s in zip(table.estimated_lag_frames, table.status_lag,
                                                                strict=True)],
        "DTW mean offset (frames)": [fmt(v, s, 2) for v, s in zip(table.dtw_mean_offset_frames,
                                                                  table.status_dtw, strict=True)],
        "DTW warping (frames)": [fmt(v, s, 2) for v, s in zip(table.dtw_warping_frames, table.status_dtw,
                                                              strict=True)],
    })
    st.dataframe(shown, hide_index=True, width="stretch")
    st.caption(f"Injected delay: {injected_delay(condition, severity)} frames (an experimental parameter). "
               f"Metric computation runtime: {runtime_ms:.1f} ms (software on this machine; not avatar latency).")
    any_warning = False
    for _, row in table.iterrows():
        for w in channel_warnings(row):
            any_warning = True
            st.warning(f"**{row.channel}**: {w}")
    if not any_warning:
        st.success("All metrics are defined and coverage is complete for this example.")

    # ------------------------------------------------------- frozen results
    st.divider()
    st.header("Frozen benchmark results (read-only)")
    ok, total = verify_outputs(manifest)
    (st.success if ok == total else st.error)(
        f"Archived output files matching manifest SHA-256 hashes: {ok}/{total}. "
        f"Code commit {manifest['code_commit'][:7]}; {len(manifest['seeds']['eval'])} evaluation seeds per "
        "level. 4,800 evaluated pairs = 150 undegraded reference comparisons + 4,650 degraded comparisons."
    )
    fc = st.columns(3)
    f_level = fc[0].selectbox("Complexity (frozen)", ["pooled", *COMPLEXITY_LEVELS])
    f_cond = fc[1].selectbox("Condition (frozen)", [c for c in CONDITIONS if c != "reference"], index=5,
                             format_func=lambda c: CONDITION_LABELS[c])
    f_chan = fc[2].selectbox("Channel (frozen)", list(metrics.CHANNEL_NAMES))
    view = summary[(summary.complexity == f_level) & (summary.condition == f_cond) & (summary.channel == f_chan)
                   & summary.metric.isin(["coverage", "unaligned_error", "dtw_aligned_error",
                                          "estimated_lag_frames", "dtw_warping_frames"])]
    view = view[["severity", "metric", "n_valid", "n_undefined", "mean", "median", "mean_paired_diff",
                 "ci_low", "ci_high"]].rename(columns={
                     "mean_paired_diff": "mean diff vs reference", "ci_low": "95% CI low (diff)",
                     "ci_high": "95% CI high (diff)"})
    st.dataframe(view, hide_index=True, width="stretch")
    st.caption("Rows come directly from results/summary.csv. Undefined values are counted in n_undefined and "
               "excluded from means; confidence intervals are exploratory bootstrap intervals over sequences.")

    figs = [
        ("fig1_alignment_concealment.png", "Figure 1 (frozen). Playback delay: unaligned error (solid, circles) "
         "rises with delay while DTW-aligned error (dashed, squares) stays near zero; the estimated lag "
         "(diamonds) lies on the identity line."),
        ("fig2_missingness_bias.png", "Figure 2 (frozen). Hand coverage falls with missingness while overall "
         "unaligned error stays at 0 (pure missingness) or falls (constructed selective example)."),
    ]
    for name, text in figs:
        st.image(str(RESULTS / "figures" / name), caption=text, width="stretch")
    left, right = st.columns(2)
    left.image(str(RESULTS / "figures" / "fig3_sensitivity.png"), width="stretch",
               caption="Figure 3 (frozen, original). Spearman ρ of severity vs metric. Known issue: the "
                       "selective row compares with the undelayed reference (see errata).")
    right.image(str(RESULTS / "figures_corrected" / "fig3_sensitivity_corrected.png"), width="stretch",
                caption="Figure 3, corrected presentation (docs/errata.md): selective row excluded; all other "
                        "cells unchanged.")

    st.divider()
    st.header("Limitations")
    st.markdown(
        "- **Not sign language, not an avatar:** synthetic sinusoidal trajectories; complexity levels are "
        "generator settings, not people or signing styles.\n"
        "- **Implementation verification only.** Empirical human validation with Deaf participants and sign "
        "language experts has **not** been performed (see docs/human_validation_protocol.md).\n"
        "- Detecting injected errors shows that metrics behave as designed, not that they match human "
        "perception.\n"
        "- Validity thresholds (50% overlap, 50% valid frames, 25% DTW band) are pragmatic, unvalidated choices.\n"
        "- No smoothness metric: normalised jerk was omitted as unsuitable for unsegmented rhythmic motion.\n"
        "- No claim of accessibility conformance, fairness, linguistic correctness or regulatory compliance. "
        "This page follows basic accessible-design practice (labels, text descriptions, markers in addition to "
        "colour) but has not been audited or certified."
    )


if __name__ == "__main__":
    main()
