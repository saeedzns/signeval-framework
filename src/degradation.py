"""Controlled degradations of a reference sequence.

Every degraded sequence keeps the reference's frame count and landmark
order, so the reference and degraded versions stay paired. The reference is
never modified.

Common random numbers: for one (complexity, seed, condition), all random
draws are made once, independently of severity, and then scaled or
thresholded by severity. So masks are nested across severities and noise
patterns are proportional. Paired comparisons across severities therefore
differ only in severity.
"""

from __future__ import annotations

import numpy as np

from src.generation import CHANNEL_SLICES, COMPLEXITY_LEVELS, Sequence, stream

# Frozen condition/severity grid (see docs/experiment_protocol.md).
CONDITIONS: dict[str, tuple[float, ...]] = {
    "reference": (0,),
    "spatial_noise": (0.005, 0.01, 0.02, 0.04),  # Gaussian sigma, nu
    "hand_missing_random": (0.1, 0.3, 0.6, 1.0),  # P(hand landmark-frame missing)
    "hand_missing_block": (0.1, 0.3, 0.6, 1.0),  # fraction of frames, one contiguous block
    "face_missing_random": (0.1, 0.3, 0.6, 1.0),  # P(face landmark-frame missing)
    "temporal_jitter": (0.25, 0.5, 1.0, 2.0),  # SD of per-frame time perturbation, frames
    "playback_delay": (1, 3, 6, 12),  # frames
    "combined": (1, 2, 3, 4),  # step k uses the k-th severity of noise, hand-random, jitter, delay
    "selective_hand_missing": (0.1, 0.3, 0.6),  # constructed example; fraction of fastest frames
}
SELECTIVE_BASE_DELAY = 3  # frames of delay applied before selective masking
CONDITION_IDS = {name: i for i, name in enumerate(CONDITIONS)}


def injected_delay(condition: str, severity: float) -> int:
    """Playback delay (frames) injected by a condition; 0 if none."""
    if condition == "playback_delay":
        return int(severity)
    if condition == "combined":
        return int(CONDITIONS["playback_delay"][int(severity) - 1])
    if condition == "selective_hand_missing":
        return SELECTIVE_BASE_DELAY
    return 0


# ---- primitive operations (pure functions; inputs are not modified) ----


def add_noise(seq: Sequence, sigma: float, z: np.ndarray) -> Sequence:
    out = seq.copy()
    out.coords = out.coords + sigma * z  # NaN stays NaN for missing landmarks
    return Sequence(out.coords, out.mask, out.meta)


def mask_random(seq: Sequence, channel: str, p: float, u: np.ndarray) -> Sequence:
    """Mark landmark-frames of a channel missing where u < p (u ~ U[0,1))."""
    out = seq.copy()
    sl = CHANNEL_SLICES[channel]
    out.mask[:, sl] &= ~(u[:, sl] < p)
    return Sequence(out.coords, out.mask, out.meta)


def mask_block(seq: Sequence, channel: str, frac: float, start_u: float) -> Sequence:
    """Mark one contiguous block of round(frac*T) frames missing for a channel."""
    out = seq.copy()
    n_frames = seq.n_frames
    n = int(round(frac * n_frames))
    start = int(np.floor(start_u * (n_frames - n + 1)))
    out.mask[start : start + n, CHANNEL_SLICES[channel]] = False
    return Sequence(out.coords, out.mask, out.meta)


def jitter(seq: Sequence, sd: float, z: np.ndarray) -> Sequence:
    """Resample each frame at time t + sd*z_t (clipped to the sequence).

    Linear interpolation between the two neighbouring source frames. An
    output landmark is observed only if both neighbouring source landmarks
    are observed.
    """
    n_frames = seq.n_frames
    tau = np.clip(np.arange(n_frames) + sd * z, 0, n_frames - 1)
    lo = np.floor(tau).astype(int)
    hi = np.minimum(lo + 1, n_frames - 1)
    w = (tau - lo)[:, None, None]
    coords = (1 - w) * seq.coords[lo] + w * seq.coords[hi]
    mask = seq.mask[lo] & seq.mask[hi]
    return Sequence(coords, mask, dict(seq.meta))


def delay(seq: Sequence, d: int) -> Sequence:
    """Delay playback by d frames, keeping the length T.

    Boundary handling: output frame t shows source frame max(t - d, 0). The
    first d frames repeat the initial pose (a start-up stall), and the last
    d source frames are never shown.
    """
    idx = np.maximum(np.arange(seq.n_frames) - int(d), 0)
    return Sequence(seq.coords[idx], seq.mask[idx], dict(seq.meta))


def channel_speed(seq: Sequence, channel: str) -> np.ndarray:
    """Mean landmark speed per frame (nu/frame); frame 0 uses the first difference."""
    c = seq.coords[:, CHANNEL_SLICES[channel]]
    v = np.linalg.norm(np.diff(c, axis=0), axis=2).mean(axis=1)
    return np.r_[v[0], v]


def mask_fastest_frames(seq: Sequence, reference: Sequence, channel: str, frac: float) -> Sequence:
    """Mask a channel in the frac of frames where the *reference* moves fastest.

    Constructed example: under a playback delay the per-frame error grows
    with movement speed, so this removes the highest-error observations.
    Ties are broken by frame index (stable sort).
    """
    out = seq.copy()
    speed = channel_speed(reference, channel)
    n = int(round(frac * seq.n_frames))
    fastest = np.argsort(-speed, kind="stable")[:n]
    out.mask[fastest, CHANNEL_SLICES[channel]] = False
    return Sequence(out.coords, out.mask, out.meta)


# ---- condition dispatcher ----


def degrade(ref: Sequence, condition: str, severity: float) -> Sequence:
    """Return a degraded copy of `ref` for one condition and severity."""
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition {condition!r}")
    if severity not in CONDITIONS[condition]:
        raise ValueError(f"severity {severity!r} not predeclared for {condition}")
    level = COMPLEXITY_LEVELS.index(ref.meta["complexity"])
    rng = stream(level, ref.meta["seed"], 1, CONDITION_IDS[condition])
    shape = ref.coords.shape
    # Draw every base random array in a fixed order, regardless of severity.
    z_noise = rng.standard_normal(shape)
    u_miss = rng.random(shape[:2])
    start_u = rng.random()
    z_time = rng.standard_normal(shape[0])

    if condition == "reference":
        out = ref.copy()
    elif condition == "spatial_noise":
        out = add_noise(ref, severity, z_noise)
    elif condition == "hand_missing_random":
        out = mask_random(ref, "hand", severity, u_miss)
    elif condition == "face_missing_random":
        out = mask_random(ref, "face", severity, u_miss)
    elif condition == "hand_missing_block":
        out = mask_block(ref, "hand", severity, start_u)
    elif condition == "temporal_jitter":
        out = jitter(ref, severity, z_time)
    elif condition == "playback_delay":
        out = delay(ref, int(severity))
    elif condition == "combined":
        k = int(severity) - 1
        out = jitter(ref, CONDITIONS["temporal_jitter"][k], z_time)
        out = delay(out, CONDITIONS["playback_delay"][k])
        out = add_noise(out, CONDITIONS["spatial_noise"][k], z_noise)
        out = mask_random(out, "hand", CONDITIONS["hand_missing_random"][k], u_miss)
    else:  # selective_hand_missing
        out = mask_fastest_frames(delay(ref, SELECTIVE_BASE_DELAY), ref, "hand", severity)
    out.meta = {**ref.meta, "condition": condition, "severity": severity}
    return out
