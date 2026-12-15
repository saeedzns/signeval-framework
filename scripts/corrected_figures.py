"""Corrected presentation of the frozen sensitivity heatmap (see docs/errata.md).

Usage: python scripts/corrected_figures.py

Reads the frozen results/sensitivity.csv (never modified) and writes
results/figures_corrected/fig3_sensitivity_corrected.png. The original
figure results/figures/fig3_sensitivity.png is kept unchanged.

Correction: the selective_hand_missing row is shown as "excluded". Its
frozen Spearman coefficients used the undelayed reference as severity 0, so
they mostly reflect the 3-frame delay, not the masking. No new statistic is
computed; all other cells are the frozen values.
"""

import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

ROOT = Path(__file__).resolve().parent.parent
METRICS = ["coverage", "unaligned_error", "dtw_aligned_error", "estimated_lag_frames", "dtw_warping_frames"]
CONDITIONS = ["spatial_noise", "hand_missing_random", "hand_missing_block", "face_missing_random",
              "temporal_jitter", "playback_delay", "combined", "selective_hand_missing"]
EXCLUDED = "selective_hand_missing"


def corrected_matrix(sens: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    s = sens[(sens.complexity == "pooled") & (sens.channel == "all")]
    z = s.pivot(index="condition", columns="metric", values="spearman_rho").reindex(index=CONDITIONS,
                                                                                    columns=METRICS)
    text = z.map(lambda v: "n/a" if pd.isna(v) else f"{v:+.2f}")
    z.loc[EXCLUDED] = float("nan")
    text.loc[EXCLUDED] = "excluded †"
    return z, text


def main() -> None:
    pio.defaults.mathjax = None
    os.environ.setdefault("BROWSER_PATH", "/opt/pw-browsers/chromium")
    z, text = corrected_matrix(pd.read_csv(ROOT / "results/sensitivity.csv"))
    fig = go.Figure(go.Heatmap(z=z.values, x=METRICS, y=z.index, zmin=-1, zmax=1, colorscale="RdBu",
                               text=text.values, texttemplate="%{text}", colorbar={"title": "Spearman ρ"}))
    fig.update_layout(
        title="CORRECTED PRESENTATION of frozen Figure 3: Spearman ρ of severity vs metric "
              "(all channels, pooled; descriptive)",
        width=1000, height=600, template="simple_white", yaxis={"autorange": "reversed"},
        margin={"b": 130},
        annotations=[{
            "text": "† selective_hand_missing excluded: its frozen ρ compared against the undelayed reference "
                    "(severity 0),<br>so it mainly reflects the 3-frame delay, not the masking. "
                    "See docs/errata.md. All other cells are unchanged frozen values.",
            "xref": "paper", "yref": "paper", "x": 0, "y": -0.22, "showarrow": False, "align": "left",
            "font": {"size": 12}}],
    )
    out = ROOT / "results/figures_corrected/fig3_sensitivity_corrected.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.write_image(out, scale=2)
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
