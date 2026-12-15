"""Run the paired degradation experiment.

Usage:
    python -m src.experiments --split dev   # development seeds -> results/dev/
    python -m src.experiments --split eval  # frozen evaluation -> results/

Each sequence (complexity, seed) is generated once and evaluated under
every condition and severity, so all comparisons are paired.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

from src.degradation import CONDITIONS, degrade, injected_delay
from src.generation import COMPLEXITY_LEVELS, DEV_SEEDS, EVAL_SEEDS, generate
from src.metrics import evaluate_pair


def run(seeds, levels=COMPLEXITY_LEVELS, conditions=None) -> pd.DataFrame:
    conditions = conditions or CONDITIONS
    rows = []
    for complexity in levels:
        for seed in seeds:
            ref = generate(seed, complexity)
            for condition in conditions:
                for severity in CONDITIONS[condition]:
                    deg = degrade(ref, condition, severity)
                    metric_rows, runtime_ms = evaluate_pair(ref, deg)
                    for r in metric_rows:
                        rows.append(
                            {
                                "complexity": complexity,
                                "seed": seed,
                                "n_frames": ref.n_frames,
                                "condition": condition,
                                "severity": float(severity),
                                "injected_delay_frames": injected_delay(condition, severity),
                                **r,
                                "runtime_ms": runtime_ms,
                            }
                        )
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "eval"], required=True)
    args = parser.parse_args()
    seeds = DEV_SEEDS if args.split == "dev" else EVAL_SEEDS
    out_dir = Path("results/dev") if args.split == "dev" else Path("results")
    out_dir.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    df = run(seeds)
    df.to_csv(out_dir / "replications.csv", index=False, float_format="%.6g")
    print(f"{len(df)} rows, {df[['complexity', 'seed']].drop_duplicates().shape[0]} sequences, "
          f"{time.perf_counter() - start:.1f} s -> {out_dir / 'replications.csv'}")


if __name__ == "__main__":
    main()
