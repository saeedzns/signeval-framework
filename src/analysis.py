"""Exploratory paired analysis, figures and manifest.

Usage:
    python -m src.analysis --split dev    # reads/writes results/dev/
    python -m src.analysis --split eval   # reads/writes results/

All statistics are descriptive and exploratory. Confidence intervals are
percentile bootstrap intervals that resample whole independent sequences
(complexity, seed), never frames. "pooled" rows resample within each
complexity level (stratified) and combine.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import warnings
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from src import degradation, generation, metrics

BOOTSTRAP_SEED = 20261216  # fixed, independent of all data-generating streams
N_BOOTSTRAP = 2000
CI_LEVEL = 0.95

SUMMARY_METRICS = (
    "coverage",
    "unaligned_error",
    "dtw_aligned_error",
    "dtw_distance",
    "alignment_error_reduction",
    "estimated_lag_frames",
    "lag_error_frames",
    "dtw_mean_offset_frames",
    "dtw_warping_frames",
    "runtime_ms",
)
KEY = ["complexity", "seed"]
CELL = ["condition", "severity", "channel"]


def add_derived(df: pd.DataFrame) -> pd.DataFrame:
    """Derived per-pair quantities.

    alignment_error_reduction = (unaligned - DTW-aligned) / unaligned, the
    share of the unaligned error removed by alignment. Undefined when either
    error is undefined or the unaligned error is 0.
    lag_error_frames = estimated lag - injected delay.
    """
    df = df.copy()
    ok = (df.status_unaligned == metrics.OK) & (df.status_dtw == metrics.OK) & (df.unaligned_error > 0)
    df["alignment_error_reduction"] = np.where(
        ok, (df.unaligned_error - df.dtw_aligned_error) / df.unaligned_error, np.nan
    )
    df["lag_error_frames"] = df.estimated_lag_frames - df.injected_delay_frames
    # runtime is measured once per pair; keep it on the "all" row only
    df.loc[df.channel != "all", "runtime_ms"] = np.nan
    return df


def paired_differences(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Per-sequence difference from the undegraded (reference) condition."""
    ref = df[df.condition == "reference"][[*KEY, "channel", metric]].rename(columns={metric: "_ref"})
    out = df.merge(ref, on=[*KEY, "channel"], how="left")
    out["diff"] = out[metric] - out["_ref"]
    return out


def bootstrap_indices(n_per_stratum: list[int], seed: int = BOOTSTRAP_SEED, n_boot: int = N_BOOTSTRAP):
    """(n_boot, sum(n)) index matrix; resampling with replacement within strata."""
    rng = np.random.default_rng(seed)
    blocks, offset = [], 0
    for n in n_per_stratum:
        blocks.append(rng.integers(0, n, size=(n_boot, n)) + offset)
        offset += n
    return np.hstack(blocks)


def bootstrap_ci(values: np.ndarray, idx: np.ndarray, level: float = CI_LEVEL) -> tuple[float, float]:
    """Percentile CI of the mean; NaN (undefined) entries are excluded per resample."""
    values = np.asarray(values, dtype=float)
    if np.isnan(values).all():
        return float("nan"), float("nan")
    with warnings.catch_warnings():  # all-NaN resamples give NaN, excluded below
        warnings.simplefilter("ignore", RuntimeWarning)
        means = np.nanmean(values[idx], axis=1)
    a = (1 - level) / 2
    lo, hi = np.nanpercentile(means, [100 * a, 100 * (1 - a)])
    return float(lo), float(hi)


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    df = add_derived(df)
    levels = [c for c in generation.COMPLEXITY_LEVELS if c in set(df.complexity)]
    seeds = {lvl: sorted(df[df.complexity == lvl].seed.unique()) for lvl in levels}
    groups = {lvl: [lvl] for lvl in levels} | {"pooled": levels}
    idx = {
        g: bootstrap_indices([len(seeds[lvl]) for lvl in members], BOOTSTRAP_SEED + i)
        for i, (g, members) in enumerate(groups.items())
    }
    out = []
    for metric in SUMMARY_METRICS:
        pdf = paired_differences(df, metric)
        for g, members in groups.items():
            sub = pdf[pdf.complexity.isin(members)]
            order = pd.MultiIndex.from_tuples([(lvl, s) for lvl in members for s in seeds[lvl]], names=KEY)
            for cell, cdf in sub.groupby(CELL, sort=False):
                c = cdf.set_index(KEY).reindex(order)
                vals, diffs = c[metric].to_numpy(float), c["diff"].to_numpy(float)
                if metric == "runtime_ms" and cell[2] != "all":
                    continue
                n_valid = int(np.isfinite(vals).sum())
                lo, hi = bootstrap_ci(diffs, idx[g])
                out.append(
                    {
                        "complexity": g,
                        **dict(zip(CELL, cell, strict=True)),
                        "metric": metric,
                        "n_total": len(vals),
                        "n_valid": n_valid,
                        "n_undefined": len(vals) - n_valid,
                        "mean": np.nanmean(vals) if n_valid else np.nan,
                        "median": np.nanmedian(vals) if n_valid else np.nan,
                        "n_paired": int(np.isfinite(diffs).sum()),
                        "mean_paired_diff": np.nanmean(diffs) if np.isfinite(diffs).any() else np.nan,
                        "ci_low": lo,
                        "ci_high": hi,
                    }
                )
    return pd.DataFrame(out)


def sensitivity(df: pd.DataFrame) -> pd.DataFrame:
    """Spearman rank correlation between severity and metric value.

    The undegraded reference is included as severity 0. Descriptive only:
    no p-values are reported.
    """
    df = add_derived(df)
    ref = df[df.condition == "reference"]
    out = []
    for cond in degradation.CONDITIONS:
        if cond == "reference":
            continue
        d = pd.concat([df[df.condition == cond], ref.assign(condition=cond, severity=0.0)])
        for g in [*generation.COMPLEXITY_LEVELS, "pooled"]:
            dg = d if g == "pooled" else d[d.complexity == g]
            for ch, dc in dg.groupby("channel"):
                for metric in ("coverage", "unaligned_error", "dtw_aligned_error", "estimated_lag_frames",
                               "dtw_warping_frames"):
                    v = dc[["severity", metric]].dropna()
                    if v[metric].nunique() < 2 or len(v) < 3:
                        rho = np.nan
                    else:
                        rho = stats.spearmanr(v.severity, v[metric]).statistic
                    out.append({"complexity": g, "condition": cond, "channel": ch, "metric": metric,
                                "n": len(v), "spearman_rho": rho})
    return pd.DataFrame(out)


# ------------------------------------------------------------------ figures

LINE_STYLES = {"unaligned_error": ("solid", "circle"), "dtw_aligned_error": ("dash", "square")}
COLOURS = {"unaligned_error": "#1f4e9c", "dtw_aligned_error": "#b3480b", "coverage": "#1d6b42"}
LABELS = {
    "unaligned_error": "Unaligned error (nu)",
    "dtw_aligned_error": "DTW-aligned error (nu)",
    "coverage": "Coverage (fraction)",
    "estimated_lag_frames": "Estimated lag (frames)",
}


def _series(summary, condition, metric, complexity, channel="all", include_ref=True):
    s = summary[(summary.condition == condition) & (summary.metric == metric)
                & (summary.complexity == complexity) & (summary.channel == channel)]
    if include_ref:
        r = summary[(summary.condition == "reference") & (summary.metric == metric)
                    & (summary.complexity == complexity) & (summary.channel == channel)]
        s = pd.concat([r, s])
    s = s.sort_values("severity")
    ref_mean = s["mean"].to_numpy() - s["mean_paired_diff"].to_numpy()  # per-row reference mean
    # The CI is for the paired difference; shifting it by the reference mean
    # gives an interval for the condition mean (exact when the reference
    # value is constant, as for errors, coverage and lag in this design).
    lo, hi = s.ci_low.to_numpy() + ref_mean, s.ci_high.to_numpy() + ref_mean
    return s.severity.to_numpy(), s["mean"].to_numpy(), lo, hi


def make_figures(summary: pd.DataFrame, out_dir: Path) -> list[Path]:
    import plotly.graph_objects as go
    import plotly.io as pio
    from plotly.subplots import make_subplots

    pio.defaults.mathjax = None
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    levels = list(generation.COMPLEXITY_LEVELS)

    def add_line(fig, x, y, lo, hi, metric, row, col, show):
        dash, symbol = LINE_STYLES.get(metric, ("solid", "circle"))
        fig.add_trace(go.Scatter(
            x=x, y=y, mode="lines+markers", name=LABELS[metric], legendgroup=metric, showlegend=show,
            line={"color": COLOURS[metric], "dash": dash}, marker={"symbol": symbol, "size": 8},
            error_y={"type": "data", "symmetric": False, "array": hi - y, "arrayminus": y - lo},
        ), row=row, col=col)

    # Figure 1: alignment concealment under playback delay
    fig = make_subplots(rows=2, cols=3, subplot_titles=[f"{c} complexity" for c in levels] + [""] * 3,
                        vertical_spacing=0.14)
    for j, lvl in enumerate(levels, start=1):
        for m in ("unaligned_error", "dtw_aligned_error"):
            add_line(fig, *_series(summary, "playback_delay", m, lvl), m, 1, j, j == 1)
        x, y, lo, hi = _series(summary, "playback_delay", "estimated_lag_frames", lvl)
        fig.add_trace(go.Scatter(x=x, y=y, mode="markers", name="Estimated lag (mean)", showlegend=j == 1,
                                 marker={"symbol": "diamond", "size": 9, "color": "#333333"}), row=2, col=j)
        fig.add_trace(go.Scatter(x=[0, 12], y=[0, 12], mode="lines", name="Injected delay (identity)",
                                 showlegend=j == 1, line={"color": "#777777", "dash": "dot"}), row=2, col=j)
        fig.update_xaxes(title_text="Injected playback delay (frames)", row=2, col=j)
    fig.update_yaxes(title_text="Error, all channels (nu)", row=1, col=1)
    fig.update_yaxes(title_text="Lag (frames)", row=2, col=1)
    fig.update_layout(title="Playback delay: unaligned vs DTW-aligned error, and estimated lag "
                      "(mean, 95% bootstrap CI; synthetic data)", width=1200, height=750,
                      template="simple_white", legend={"orientation": "h", "y": -0.12})
    paths.append(out_dir / "fig1_alignment_concealment.png")
    fig.write_image(paths[-1], scale=2)

    # Figure 2: missingness and observed error (pooled levels)
    conds = ["hand_missing_random", "hand_missing_block", "selective_hand_missing"]
    titles = ["Hand missing at random", "Hand missing in one block",
              "Constructed: 3-frame delay, then fastest<br>hand frames removed (0 = delay only)"]
    fig = make_subplots(rows=2, cols=3, subplot_titles=titles, vertical_spacing=0.16)
    for j, cond in enumerate(conds, start=1):
        for i, (m, ch) in enumerate([("coverage", "hand"), ("unaligned_error", "all")], start=1):
            if cond == "selective_hand_missing":
                # the 0% point is the same 3-frame delay without any masking
                x0, y0, lo0, hi0 = _series(summary, "playback_delay", m, "pooled", ch, False)
                keep = x0 == 3
                x, y, lo, hi = _series(summary, cond, m, "pooled", ch, False)
                x, y = np.r_[0.0, x], np.r_[y0[keep], y]
                lo, hi = np.r_[lo0[keep], lo], np.r_[hi0[keep], hi]
            else:
                x, y, lo, hi = _series(summary, cond, m, "pooled", ch)
            add_line(fig, x, y, lo, hi, m, i, j, j == 1)
        fig.update_yaxes(range=[0, 1.05], row=1, col=j)
        fig.update_yaxes(rangemode="tozero", matches="y4", row=2, col=j)
        fig.update_xaxes(title_text="Severity (fraction of hand frames / landmark-frames)", row=2, col=j)
    fig.update_yaxes(title_text="Hand coverage", row=1, col=1)
    fig.update_yaxes(title_text="Unaligned error, all channels (nu)", row=2, col=1)
    fig.update_layout(title="Missing hand landmarks: coverage falls while observed error does not rise "
                      "(pooled, mean, 95% bootstrap CI; synthetic data)", width=1200, height=750,
                      template="simple_white", legend={"orientation": "h", "y": -0.12})
    paths.append(out_dir / "fig2_missingness_bias.png")
    fig.write_image(paths[-1], scale=2)
    return paths


def sensitivity_figure(sens: pd.DataFrame, out_dir: Path) -> Path:
    import plotly.graph_objects as go

    s = sens[(sens.complexity == "pooled") & (sens.channel == "all")]
    mets = ["coverage", "unaligned_error", "dtw_aligned_error", "estimated_lag_frames", "dtw_warping_frames"]
    conds = [c for c in degradation.CONDITIONS if c != "reference"]
    z = s.pivot(index="condition", columns="metric", values="spearman_rho").reindex(index=conds, columns=mets)
    text = z.map(lambda v: "n/a" if pd.isna(v) else f"{v:+.2f}")
    fig = go.Figure(go.Heatmap(z=z.values, x=mets, y=conds, zmin=-1, zmax=1, colorscale="RdBu",
                               text=text.values, texttemplate="%{text}", colorbar={"title": "Spearman ρ"}))
    fig.update_layout(title="Rank correlation of severity with each metric (all channels, pooled; "
                      "descriptive; n/a = constant or undefined)", width=1000, height=520,
                      template="simple_white", yaxis={"autorange": "reversed"})
    path = out_dir / "fig3_sensitivity.png"
    fig.write_image(path, scale=2)
    return path


# ----------------------------------------------------------------- manifest


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(out_dir: Path, split: str, produced: list[Path]) -> Path:
    root = Path(__file__).resolve().parent.parent
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True,
                                check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "src"], cwd=root, capture_output=True,
                                    text=True).stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        commit, dirty = "unknown", None
    files = sorted(root.glob("src/*.py")) + [root / "docs/experiment_protocol.md", root / "requirements.txt"]
    manifest = {
        "split": split,
        "created_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "code_commit": commit,
        "src_uncommitted_changes": dirty,
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "packages": {p: metadata.version(p) for p in ("numpy", "pandas", "scipy", "plotly")},
        "seeds": {"master_entropy": generation.MASTER_ENTROPY,
                  "dev": list(generation.DEV_SEEDS), "eval": list(generation.EVAL_SEEDS),
                  "bootstrap": BOOTSTRAP_SEED, "n_bootstrap": N_BOOTSTRAP},
        "complexity_levels": list(generation.COMPLEXITY_LEVELS),
        "conditions": {k: list(v) for k, v in degradation.CONDITIONS.items()},
        "metric_constants": {"MIN_FRAME_OVERLAP": metrics.MIN_FRAME_OVERLAP,
                             "MIN_VALID_FRAMES": metrics.MIN_VALID_FRAMES,
                             "DTW_BAND": metrics.DTW_BAND, "MAX_LAG": metrics.MAX_LAG},
        "input_hashes_sha256": {str(f.relative_to(root)): sha256(f) for f in files if f.exists()},
        "output_hashes_sha256": {str(p.resolve().relative_to(root)): sha256(p) for p in produced},
    }
    path = out_dir / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "eval"], required=True)
    parser.add_argument("--no-figures", action="store_true")
    args = parser.parse_args()
    out_dir = Path("results/dev") if args.split == "dev" else Path("results")
    rep = out_dir / "replications.csv"
    df = pd.read_csv(rep)
    summary = summarise(df)
    sens = sensitivity(df)
    produced = [rep]
    for name, table in (("summary.csv", summary), ("sensitivity.csv", sens)):
        table.to_csv(out_dir / name, index=False, float_format="%.6g")
        produced.append(out_dir / name)
    if not args.no_figures:
        os.environ.setdefault("BROWSER_PATH", "/opt/pw-browsers/chromium")
        produced += make_figures(summary, out_dir / "figures")
        produced.append(sensitivity_figure(sens, out_dir / "figures"))
    print("wrote", write_manifest(out_dir, args.split, produced))


if __name__ == "__main__":
    main()
