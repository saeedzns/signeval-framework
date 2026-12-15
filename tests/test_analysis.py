import numpy as np
import pandas as pd
import pytest

from src import analysis
from src.experiments import run


def test_bootstrap_indices_resample_whole_sequences_within_strata():
    idx = analysis.bootstrap_indices([3, 4], seed=1, n_boot=50)
    assert idx.shape == (50, 7)
    assert idx[:, :3].max() < 3 and idx[:, 3:].min() >= 3  # stratified
    np.testing.assert_array_equal(idx, analysis.bootstrap_indices([3, 4], seed=1, n_boot=50))


def test_bootstrap_ci_of_constant_and_known_values():
    idx = analysis.bootstrap_indices([5], seed=2, n_boot=200)
    assert analysis.bootstrap_ci(np.full(5, 2.5), idx) == (2.5, 2.5)
    lo, hi = analysis.bootstrap_ci(np.array([1.0, 2, 3, 4, 5]), idx)
    assert 1 <= lo <= 3 <= hi <= 5
    assert np.isnan(analysis.bootstrap_ci(np.full(5, np.nan), idx)[0])


def test_paired_differences_hand_example():
    df = pd.DataFrame({
        "complexity": ["low"] * 4, "seed": [1, 1, 2, 2], "channel": ["all"] * 4,
        "condition": ["reference", "noise", "reference", "noise"], "x": [1.0, 4.0, 2.0, 7.0],
    })
    out = analysis.paired_differences(df, "x")
    assert out[out.condition == "noise"]["diff"].tolist() == [3.0, 5.0]


@pytest.fixture(scope="module")
def small_run():
    conditions = ["reference", "playback_delay", "hand_missing_random"]
    return run(seeds=[0, 1], levels=("low",), conditions=conditions)


def test_summary_counts_undefined_and_matches_raw(small_run):
    s = analysis.summarise(small_run)
    cell = s[(s.complexity == "low") & (s.condition == "hand_missing_random") & (s.severity == 1.0)
             & (s.channel == "hand") & (s.metric == "unaligned_error")].iloc[0]
    assert cell.n_total == 2 and cell.n_valid == 0 and cell.n_undefined == 2
    raw = small_run[(small_run.condition == "playback_delay") & (small_run.severity == 3)
                    & (small_run.channel == "all")]
    cell = s[(s.complexity == "low") & (s.condition == "playback_delay") & (s.severity == 3)
             & (s.channel == "all") & (s.metric == "unaligned_error")].iloc[0]
    assert cell["mean"] == pytest.approx(raw.unaligned_error.mean())
    assert cell.mean_paired_diff == pytest.approx(raw.unaligned_error.mean())  # reference error is 0
    lag = s[(s.complexity == "low") & (s.condition == "playback_delay") & (s.channel == "all")
            & (s.metric == "lag_error_frames")]
    assert (lag["mean"] == 0).all()
