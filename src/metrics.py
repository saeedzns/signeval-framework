"""Technical motion metrics for paired reference/degraded sequences.

Full definitions, units and limitations are documented in
docs/experiment_protocol.md (Section 5). Summary of the rules:

* Errors are computed only on *jointly observed* landmarks (observed in
  both reference and degraded sequence). Missing landmarks are never filled
  in or replaced by zeros.
* Coverage is reported separately from error (owner decision R1).
* A comparison with no jointly observed landmarks is *undefined* (NaN with a
  status code), never zero.
* DTW uses only frames with enough observed landmarks, and every cell on
  the path must have enough joint observations, so alignment cannot reach
  low error by routing through sparsely observed frames.

None of these metrics measures linguistic correctness, comprehensibility,
naturalness or user acceptance.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass

import numpy as np

from src.generation import CHANNEL_SLICES, N_LANDMARKS, Sequence

OK = "ok"
NO_JOINT = "no_joint_observations"
FEW_FRAMES = "insufficient_valid_frames"
NO_PATH = "no_valid_path"

MIN_FRAME_OVERLAP = 0.5  # fraction of a channel's landmarks needed for a frame/cell to count
MIN_VALID_FRAMES = 0.5  # fraction of frames that must be valid in each sequence for DTW
DTW_BAND = 0.25  # Sakoe-Chiba half-width as a fraction of the longer sequence
MAX_LAG = 20  # frames searched by the lag estimator (both directions)

CHANNEL_NAMES = ("all", *CHANNEL_SLICES)


def channel_slice(channel: str) -> slice:
    return slice(0, N_LANDMARKS) if channel == "all" else CHANNEL_SLICES[channel]


def _min_count(n_landmarks: int) -> int:
    return max(1, math.ceil(MIN_FRAME_OVERLAP * n_landmarks))


@dataclass
class Result:
    value: float
    status: str = OK
    n: int = 0  # supporting count (e.g. joint landmark-frames, path length)


def _undefined(status: str, n: int = 0) -> Result:
    return Result(float("nan"), status, n)


# ---------------------------------------------------------------- frame-wise


def coverage(ref: Sequence, deg: Sequence, channel: str = "all") -> Result:
    """Fraction of reference-observed landmark-frames also observed in `deg`.

    Unitless, in [0, 1]. Frames are compared index by index.
    """
    sl = channel_slice(channel)
    t = min(ref.n_frames, deg.n_frames)
    m_ref = ref.mask[:t, sl]
    joint = m_ref & deg.mask[:t, sl]
    n_ref = int(m_ref.sum())
    if n_ref == 0:
        return _undefined(NO_JOINT)
    return Result(joint.sum() / n_ref, OK, int(joint.sum()))


def unaligned_error(ref: Sequence, deg: Sequence, channel: str = "all") -> Result:
    """Mean Euclidean distance (nu) over jointly observed landmark-frames.

    Frame t of `deg` is compared with frame t of `ref` (no temporal
    alignment). Undefined if there is no joint observation. Deliberately
    has no minimum-coverage rule: it is meant to show what a naive error
    reports, and must always be read together with coverage.
    """
    sl = channel_slice(channel)
    t = min(ref.n_frames, deg.n_frames)
    joint = ref.mask[:t, sl] & deg.mask[:t, sl]
    if not joint.any():
        return _undefined(NO_JOINT)
    d = np.linalg.norm(ref.coords[:t, sl] - deg.coords[:t, sl], axis=2)
    return Result(float(d[joint].mean()), OK, int(joint.sum()))


def estimate_lag(ref: Sequence, deg: Sequence, channel: str = "all", max_lag: int = MAX_LAG) -> Result:
    """Constant lag k (frames) minimising mean error between ref[t] and deg[t+k].

    Positive k means the degraded sequence is later than the reference.
    Undefined if fewer than MIN_FRAME_OVERLAP of the channel's landmark-
    frames are observed in either sequence. (A per-lag validity threshold
    was tried during development and rejected: it let the set of valid
    lags depend on where data were missing, producing spurious lags.)
    Candidate lags need at least half of the shorter sequence's frames to
    overlap and at least one joint observation. Ties go to the smallest |k|.
    """
    sl = channel_slice(channel)
    t_ref, t_deg = ref.n_frames, deg.n_frames
    if min(ref.mask[:, sl].mean(), deg.mask[:, sl].mean()) < MIN_FRAME_OVERLAP:
        return _undefined(FEW_FRAMES)
    best = None
    for k in sorted(range(-max_lag, max_lag + 1), key=abs):
        r0, r1 = max(0, -k), min(t_ref, t_deg - k)
        if r1 - r0 < 0.5 * min(t_ref, t_deg):
            continue
        r = slice(r0, r1)
        g = slice(r0 + k, r1 + k)
        joint = ref.mask[r, sl] & deg.mask[g, sl]
        if not joint.any():
            continue
        err = np.linalg.norm(ref.coords[r, sl] - deg.coords[g, sl], axis=2)[joint].mean()
        if best is None or err < best[1] - 1e-12:
            best = (k, err)
    if best is None:
        return _undefined(NO_JOINT)
    return Result(float(best[0]), OK, 0)


# ----------------------------------------------------------------------- DTW


@dataclass
class DTWResult:
    status: str
    distance: float = float("nan")  # sum of local costs along the path (nu)
    aligned_error: float = float("nan")  # distance / path length (nu)
    path_length: int = 0
    mean_offset: float = float("nan")  # mean (t_deg - t_ref) along path, frames
    warping: float = float("nan")  # mean |offset - median offset|, frames
    valid_frame_fraction: float = float("nan")  # of degraded frames used


def _valid_frames(seq: Sequence, sl: slice) -> np.ndarray:
    return seq.mask[:, sl].sum(axis=1) >= _min_count(sl.stop - sl.start)


def dtw(
    ref: Sequence,
    deg: Sequence,
    channel: str = "all",
    band: float = DTW_BAND,
) -> DTWResult:
    """Dynamic time warping between the valid frames of ref and deg.

    1. Frame validity: a frame is valid if at least MIN_FRAME_OVERLAP of
       the channel's landmarks are observed. Invalid frames are removed,
       but their original time indices are kept for the band and offsets.
       If fewer than MIN_VALID_FRAMES of either sequence's frames are
       valid, the result is undefined.
    2. Local cost c(i, j): mean Euclidean distance over landmarks jointly
       observed in ref frame i and deg frame j. The cell is forbidden
       (infinite cost) if fewer than MIN_FRAME_OVERLAP of the landmarks
       are jointly observed, or if |t_i - t_j| exceeds the Sakoe-Chiba
       half-width w = max(ceil(band * max(T_ref, T_deg)), |T_ref - T_deg|).
    3. Recurrence (symmetric, unit weights): A(i,j) = c(i,j) +
       min(A(i-1,j), A(i,j-1), A(i-1,j-1)); the path runs from the first to
       the last valid frames of both sequences.
    4. Normalisation: aligned_error = A(end) / number of path cells.
    """
    sl = channel_slice(channel)
    n_lm = sl.stop - sl.start
    v_ref, v_deg = _valid_frames(ref, sl), _valid_frames(deg, sl)
    frac_deg = v_deg.mean() if deg.n_frames else 0.0
    if v_ref.mean() < MIN_VALID_FRAMES or frac_deg < MIN_VALID_FRAMES:
        return DTWResult(FEW_FRAMES, valid_frame_fraction=float(frac_deg))
    ti, tj = np.flatnonzero(v_ref), np.flatnonzero(v_deg)
    r_xy, r_m = ref.coords[ti, sl], ref.mask[ti, sl]
    d_xy, d_m = deg.coords[tj, sl], deg.mask[tj, sl]

    joint = r_m[:, None, :] & d_m[None, :, :]  # (n, m, L)
    dist = np.linalg.norm(r_xy[:, None] - d_xy[None, :], axis=3)
    count = joint.sum(axis=2)
    with np.errstate(invalid="ignore", divide="ignore"):
        cost = np.where(joint, dist, 0.0).sum(axis=2) / count
    w = max(math.ceil(band * max(ref.n_frames, deg.n_frames)), abs(ref.n_frames - deg.n_frames))
    forbidden = (count < _min_count(n_lm)) | (np.abs(ti[:, None] - tj[None, :]) > w)
    cost[forbidden] = np.inf

    n, m = cost.shape
    acc = np.full((n + 1, m + 1), np.inf)
    acc[0, 0] = 0.0
    step = np.zeros((n + 1, m + 1), dtype=np.int8)  # 0 diag, 1 up (i-1), 2 left (j-1)
    for d in range(2, n + m + 1):  # anti-diagonals i + j = d (1-based)
        i = np.arange(max(1, d - m), min(n, d - 1) + 1)
        j = d - i
        cand = np.stack([acc[i - 1, j - 1], acc[i - 1, j], acc[i, j - 1]])
        k = np.argmin(cand, axis=0)
        acc[i, j] = cost[i - 1, j - 1] + cand[k, np.arange(i.size)]
        step[i, j] = k
    total = acc[n, m]
    if not np.isfinite(total):
        return DTWResult(NO_PATH, valid_frame_fraction=float(frac_deg))

    path_i, path_j = [], []
    i, j = n, m
    while i > 0 and j > 0:
        path_i.append(i - 1)
        path_j.append(j - 1)
        s = step[i, j]
        if s == 0:
            i, j = i - 1, j - 1
        elif s == 1:
            i -= 1
        else:
            j -= 1
    offsets = tj[np.array(path_j)] - ti[np.array(path_i)]
    length = len(offsets)
    return DTWResult(
        OK,
        distance=float(total),
        aligned_error=float(total / length),
        path_length=length,
        mean_offset=float(offsets.mean()),
        warping=float(np.abs(offsets - np.median(offsets)).mean()),
        valid_frame_fraction=float(frac_deg),
    )


# ------------------------------------------------------------------- summary

METRIC_COLUMNS = (
    "coverage",
    "unaligned_error",
    "dtw_aligned_error",
    "dtw_distance",
    "dtw_valid_frame_fraction",
    "estimated_lag_frames",
    "dtw_mean_offset_frames",
    "dtw_warping_frames",
)


def evaluate_pair(ref: Sequence, deg: Sequence) -> tuple[list[dict], float]:
    """All metrics for all channels; returns (rows, runtime in ms).

    The runtime is wall-clock time of this metric computation only. It is a
    property of this software on this machine, and is unrelated to any
    injected playback delay or to avatar responsiveness.
    """
    start = time.perf_counter()
    rows = []
    for ch in CHANNEL_NAMES:
        cov, une, lag = coverage(ref, deg, ch), unaligned_error(ref, deg, ch), estimate_lag(ref, deg, ch)
        dt = dtw(ref, deg, ch)
        rows.append(
            {
                "channel": ch,
                "coverage": cov.value,
                "n_joint": une.n,
                "unaligned_error": une.value,
                "status_unaligned": une.status,
                "dtw_aligned_error": dt.aligned_error,
                "dtw_distance": dt.distance,
                "dtw_path_length": dt.path_length,
                "dtw_valid_frame_fraction": dt.valid_frame_fraction,
                "dtw_mean_offset_frames": dt.mean_offset,
                "dtw_warping_frames": dt.warping,
                "status_dtw": dt.status,
                "estimated_lag_frames": lag.value,
                "status_lag": lag.status,
            }
        )
    return rows, (time.perf_counter() - start) * 1000.0
