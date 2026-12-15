import numpy as np
import pytest

from src.degradation import CONDITIONS, degrade, injected_delay
from src.generation import CHANNEL_SLICES, N_LANDMARKS, Sequence, generate


def test_generation_is_deterministic():
    a, b = generate(3, "medium"), generate(3, "medium")
    np.testing.assert_array_equal(a.coords, b.coords)
    assert a.meta == b.meta


def test_complexity_levels_use_independent_streams():
    a, b = generate(3, "low"), generate(3, "high")
    assert a.n_frames != b.n_frames or not np.allclose(a.coords, b.coords)


def test_channels_are_disjoint_and_cover_all_landmarks():
    idx = np.concatenate([np.arange(N_LANDMARKS)[s] for s in CHANNEL_SLICES.values()])
    assert sorted(idx) == list(range(N_LANDMARKS))


def test_sequence_stores_nan_not_zero_for_missing():
    coords = np.ones((2, 3, 2))
    mask = np.array([[True, False, True], [True, True, True]])
    seq = Sequence(coords, mask)
    assert np.isnan(seq.coords[0, 1]).all()
    assert not (seq.coords[~seq.mask] == 0).any()


@pytest.mark.parametrize("condition", list(CONDITIONS))
def test_degradation_keeps_pairing_and_does_not_mutate_reference(condition):
    ref = generate(1, "low")
    before = ref.coords.copy()
    for sev in CONDITIONS[condition]:
        deg = degrade(ref, condition, sev)
        assert deg.coords.shape == ref.coords.shape
        assert (deg.meta["seed"], deg.meta["complexity"]) == (1, "low")
    np.testing.assert_array_equal(ref.coords, before)


def test_degradation_is_deterministic():
    ref = generate(2, "high")
    a, b = degrade(ref, "spatial_noise", 0.02), degrade(ref, "spatial_noise", 0.02)
    np.testing.assert_array_equal(a.coords, b.coords)


def test_random_masks_are_nested_across_severities():
    ref = generate(4, "medium")
    masks = [degrade(ref, "hand_missing_random", p).mask for p in CONDITIONS["hand_missing_random"]]
    for low, high in zip(masks, masks[1:], strict=False):
        assert np.all(high <= low)  # a landmark missing at low severity stays missing


def test_missingness_only_touches_its_channel():
    ref = generate(5, "low")
    deg = degrade(ref, "hand_missing_block", 0.3)
    hand = CHANNEL_SLICES["hand"]
    assert deg.mask[:, hand].sum() < ref.mask[:, hand].sum()
    other = np.ones(N_LANDMARKS, bool)
    other[hand] = False
    assert deg.mask[:, other].all()
    # block is contiguous in time
    missing_frames = np.flatnonzero(~deg.mask[:, hand].all(axis=1))
    assert np.all(np.diff(missing_frames) == 1)


def test_delay_boundary_holds_first_frame():
    ref = generate(6, "low")
    deg = degrade(ref, "playback_delay", 3)
    for t in range(3):
        np.testing.assert_array_equal(deg.coords[t], ref.coords[0])
    np.testing.assert_array_equal(deg.coords[3:], ref.coords[:-3])
    assert injected_delay("playback_delay", 3) == 3
    assert injected_delay("spatial_noise", 0.01) == 0


def test_undeclared_severity_is_rejected():
    with pytest.raises(ValueError):
        degrade(generate(0, "low"), "spatial_noise", 0.5)
