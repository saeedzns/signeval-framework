import numpy as np
import pytest

from src import metrics
from src.degradation import degrade
from src.generation import CHANNEL_SLICES, N_LANDMARKS, Sequence, generate


def full(coords):
    coords = np.asarray(coords, float)
    return Sequence(coords, np.ones(coords.shape[:2], bool))


def line_seq(xs, n_landmarks=1):
    """Sequence whose landmarks all sit at (x, 0) for x in xs."""
    c = np.zeros((len(xs), n_landmarks, 2))
    c[:, :, 0] = np.asarray(xs, float)[:, None]
    return full(c)


def test_identical_inputs_give_zero_error():
    ref = generate(0, "high")
    rows, _ = metrics.evaluate_pair(ref, ref.copy())
    for r in rows:
        assert r["unaligned_error"] == 0
        assert r["dtw_aligned_error"] == 0
        assert r["coverage"] == 1
        assert r["estimated_lag_frames"] == 0
        assert r["dtw_warping_frames"] == 0


def test_hand_calculated_unaligned_error_and_coverage():
    # Two landmarks; degraded shifted by (3, 4) -> distance 5 everywhere.
    ref = full(np.zeros((2, 2, 2)))
    deg_c = np.zeros((2, 2, 2)) + [3.0, 4.0]
    mask = np.array([[True, False], [True, True]])  # one landmark-frame missing
    deg = Sequence(deg_c, mask)
    sl = slice(0, 2)
    old = metrics.channel_slice
    metrics.channel_slice = lambda ch: sl
    try:
        assert metrics.unaligned_error(ref, deg).value == pytest.approx(5.0)
        assert metrics.unaligned_error(ref, deg).n == 3
        assert metrics.coverage(ref, deg).value == pytest.approx(3 / 4)
    finally:
        metrics.channel_slice = old


def test_hand_calculated_dtw():
    # ref x = 0,1,2,3 ; deg x = 0,0,1,2 (deg lags by one frame).
    # Unaligned: |0|,|1|,|1|,|1| -> mean 0.75.
    # Optimal path (0,0),(0,1),(1,2),(2,3),(3,3): costs 0,0,0,0,1 -> sum 1, length 5.
    ref, deg = line_seq([0, 1, 2, 3]), line_seq([0, 0, 1, 2])
    old = metrics.channel_slice
    metrics.channel_slice = lambda ch: slice(0, 1)
    try:
        assert metrics.unaligned_error(ref, deg).value == pytest.approx(0.75)
        res = metrics.dtw(ref, deg, band=1.0)
        assert res.status == metrics.OK
        assert res.distance == pytest.approx(1.0)
        assert res.path_length == 5
        assert res.aligned_error == pytest.approx(0.2)
    finally:
        metrics.channel_slice = old


@pytest.mark.parametrize("d", [1, 3, 6, 12])
def test_known_injected_delay_is_recovered(d):
    ref = generate(7, "medium")
    deg = degrade(ref, "playback_delay", d)
    assert metrics.estimate_lag(ref, deg).value == d
    une = metrics.unaligned_error(ref, deg).value
    dt = metrics.dtw(ref, deg)
    assert une > 0
    assert dt.aligned_error < une  # alignment hides most of the timing error
    assert dt.mean_offset > 0


def test_completely_missing_channel_is_undefined_not_zero():
    ref = generate(8, "low")
    deg = degrade(ref, "hand_missing_random", 1.0)
    assert metrics.coverage(ref, deg, "hand").value == 0
    une = metrics.unaligned_error(ref, deg, "hand")
    assert np.isnan(une.value) and une.status == metrics.NO_JOINT
    assert metrics.dtw(ref, deg, "hand").status == metrics.FEW_FRAMES
    assert np.isnan(metrics.estimate_lag(ref, deg, "hand").value)
    # other channels and the overall metric remain defined
    assert metrics.unaligned_error(ref, deg, "body").status == metrics.OK
    assert metrics.coverage(ref, deg, "all").value == pytest.approx(1 - 8 / N_LANDMARKS)


def test_dtw_refuses_sparse_paths():
    # Only 30% of degraded frames observed: DTW must be undefined, not low.
    ref = generate(9, "low")
    deg = ref.copy()
    deg.mask[: int(0.7 * ref.n_frames)] = False
    deg = Sequence(deg.coords, deg.mask)
    res = metrics.dtw(ref, deg)
    assert res.status == metrics.FEW_FRAMES and np.isnan(res.aligned_error)


def test_channel_separation():
    ref = generate(10, "low")
    c = ref.coords.copy()
    c[:, CHANNEL_SLICES["face"]] += [0.1, 0.0]
    deg = full(c)
    assert metrics.unaligned_error(ref, deg, "face").value == pytest.approx(0.1)
    assert metrics.unaligned_error(ref, deg, "body").value == 0
    assert metrics.unaligned_error(ref, deg, "hand").value == 0


def test_removing_high_error_frames_lowers_observed_error():
    # Constructed bias example: masking the fastest hand frames after a delay.
    ref = generate(11, "high")
    base = metrics.unaligned_error(ref, degrade(ref, "playback_delay", 3), "hand").value
    sel = degrade(ref, "selective_hand_missing", 0.3)
    assert metrics.unaligned_error(ref, sel, "hand").value < base
    assert metrics.coverage(ref, sel, "hand").value == pytest.approx(0.7, abs=0.02)


def test_jitter_is_partly_absorbed_by_alignment():
    ref = generate(12, "medium")
    deg = degrade(ref, "temporal_jitter", 2.0)
    assert metrics.dtw(ref, deg).aligned_error <= metrics.unaligned_error(ref, deg).value
