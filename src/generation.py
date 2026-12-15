"""Reproducible synthetic landmark trajectories.

The trajectories are abstract mathematical signals (sums of sinusoids) laid
out in three channels called "body", "hand" and "face". They are NOT sign
language and encode no linguistic content.

Coordinates are 2D, in arbitrary "normalised units" (nu); the body layout
spans about 1 nu horizontally. Missing observations are represented by a
boolean mask (False = missing); masked coordinates are stored as NaN and
must never be read as values.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

FPS = 30.0  # nominal frame rate used to convert frames to seconds
MASTER_ENTROPY = 20261215  # root of every random stream in the project

CHANNELS: dict[str, int] = {"body": 6, "hand": 8, "face": 6}
COMPLEXITY_LEVELS: tuple[str, ...] = ("low", "medium", "high")

# Generator parameters per complexity level. These are labels for
# generator settings only; they do not represent people or signing styles.
LEVEL_PARAMS: dict[str, dict] = {
    "low": {"n_components": 1, "freq_range": (0.3, 0.8)},
    "medium": {"n_components": 2, "freq_range": (0.3, 1.5)},
    "high": {"n_components": 4, "freq_range": (0.3, 2.5)},
}
CHANNEL_AMPLITUDE = {"body": 0.05, "hand": 0.30, "face": 0.02}  # nu
LOCAL_AMPLITUDE = {"body": 0.01, "hand": 0.04, "face": 0.01}  # nu
SPEED_RANGE = (0.75, 1.5)  # multiplies all frequencies
DURATION_RANGE = (60, 120)  # frames, inclusive

DEV_SEEDS: tuple[int, ...] = tuple(range(0, 10))
EVAL_SEEDS: tuple[int, ...] = tuple(range(1000, 1050))


def _channel_slices() -> dict[str, slice]:
    out, start = {}, 0
    for name, n in CHANNELS.items():
        out[name] = slice(start, start + n)
        start += n
    return out


CHANNEL_SLICES = _channel_slices()
N_LANDMARKS = sum(CHANNELS.values())


@dataclass
class Sequence:
    """A landmark sequence: coords (T, L, 2) and mask (T, L)."""

    coords: np.ndarray
    mask: np.ndarray
    meta: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.coords = np.asarray(self.coords, dtype=float)
        self.mask = np.asarray(self.mask, dtype=bool)
        if self.coords.ndim != 3 or self.coords.shape[2] != 2:
            raise ValueError("coords must have shape (T, L, 2)")
        if self.mask.shape != self.coords.shape[:2]:
            raise ValueError("mask must have shape (T, L)")
        # Enforce the invariant: missing landmarks carry no coordinate value.
        self.coords[~self.mask] = np.nan
        if not np.all(np.isfinite(self.coords[self.mask])):
            raise ValueError("observed landmarks must have finite coordinates")

    @property
    def n_frames(self) -> int:
        return self.coords.shape[0]

    def copy(self) -> Sequence:
        return Sequence(self.coords.copy(), self.mask.copy(), dict(self.meta))


def stream(*key: int) -> np.random.Generator:
    """Independent random stream identified by an integer key tuple."""
    return np.random.default_rng(np.random.SeedSequence([MASTER_ENTROPY, *key]))


def _anchors() -> np.ndarray:
    """Fixed abstract layout of landmark rest positions (L, 2)."""
    body = np.array([[-0.5, 0.0], [0.5, 0.0], [-0.25, -0.6], [0.25, -0.6], [-0.5, 0.0], [0.5, 0.0]])
    body[4:] += [[-0.1, -0.35], [0.1, -0.35]]
    ang_h = np.linspace(0, 2 * np.pi, CHANNELS["hand"], endpoint=False)
    hand = np.c_[0.35 + 0.06 * np.cos(ang_h), 0.15 + 0.06 * np.sin(ang_h)]
    ang_f = np.linspace(0, 2 * np.pi, CHANNELS["face"], endpoint=False)
    face = np.c_[0.08 * np.cos(ang_f), 0.45 + 0.1 * np.sin(ang_f)]
    return np.vstack([body, hand, face])


def _sinusoid_sum(rng, t, n_comp, freq_range, speed, amplitude) -> np.ndarray:
    """Sum of n_comp sinusoids for x and y; returns (T, 2)."""
    out = np.zeros((t.size, 2))
    weights = rng.dirichlet(np.ones(n_comp), size=2)  # (2, n_comp)
    for k in range(n_comp):
        f = rng.uniform(*freq_range, size=2) * speed
        phase = rng.uniform(0, 2 * np.pi, size=2)
        out += amplitude * weights[:, k] * np.sin(2 * np.pi * f * t[:, None] + phase)
    return out


def generate(seed: int, complexity: str) -> Sequence:
    """Deterministic synthetic reference sequence for (seed, complexity).

    Each (complexity, seed) pair has its own independent random stream, so
    sequences at different complexity levels are statistically independent.
    """
    if complexity not in LEVEL_PARAMS:
        raise ValueError(f"unknown complexity {complexity!r}")
    level = COMPLEXITY_LEVELS.index(complexity)
    rng = stream(level, seed, 0)
    params = LEVEL_PARAMS[complexity]
    speed = rng.uniform(*SPEED_RANGE)
    n_frames = int(rng.integers(DURATION_RANGE[0], DURATION_RANGE[1] + 1))
    t = np.arange(n_frames) / FPS
    coords = np.repeat(_anchors()[None], n_frames, axis=0)
    for name, sl in CHANNEL_SLICES.items():
        coords[:, sl] += _sinusoid_sum(
            rng, t, params["n_components"], params["freq_range"], speed, CHANNEL_AMPLITUDE[name]
        )[:, None, :]
        for lm in range(sl.start, sl.stop):  # small independent local motion
            coords[:, lm] += _sinusoid_sum(rng, t, 1, params["freq_range"], speed, LOCAL_AMPLITUDE[name])
    meta = {"seed": seed, "complexity": complexity, "speed": speed, "n_frames": n_frames}
    return Sequence(coords, np.ones((n_frames, N_LANDMARKS), dtype=bool), meta)
