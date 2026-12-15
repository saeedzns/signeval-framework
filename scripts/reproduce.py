"""Reproduce the pipeline in a temporary copy and compare with the archive.

Usage:
    python scripts/reproduce.py --split dev    # ~30 s
    python scripts/reproduce.py --split eval   # ~2-3 min, the frozen benchmark

The source code, protocol and requirements are copied to a temporary
directory, and the experiment and analysis run there (without figures).
The archived files in results/ are only read, never written.

Comparison: every column of replications.csv and summary.csv, and all of
sensitivity.csv, must match the archive to the CSV precision (6 significant
digits). Wall-clock runtime is excluded because it varies between runs and
machines: the `runtime_ms` column, and summary rows whose metric is
`runtime_ms`.
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def compare(a: pd.DataFrame, b: pd.DataFrame, name: str) -> bool:
    if list(a.columns) != list(b.columns) or len(a) != len(b):
        print(f"DIFFERENT {name}: shape or columns differ")
        return False
    for col in a.columns:
        x, y = a[col], b[col]
        if pd.api.types.is_numeric_dtype(x):
            same = np.allclose(x.to_numpy(float), y.to_numpy(float), rtol=1e-5, atol=1e-9, equal_nan=True)
        else:
            same = (x.fillna("") == y.fillna("")).all()
        if not same:
            print(f"DIFFERENT {name}: column {col}")
            return False
    print(f"MATCH     {name} ({len(a)} rows)")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "eval"], default="dev")
    args = parser.parse_args()
    archive = ROOT / ("results/dev" if args.split == "dev" else "results")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(ROOT / "src", work / "src")
        (work / "docs").mkdir()
        shutil.copy(ROOT / "docs/experiment_protocol.md", work / "docs")
        shutil.copy(ROOT / "requirements.txt", work)
        for module in ("src.experiments", "src.analysis"):
            cmd = [sys.executable, "-m", module, "--split", args.split]
            if module == "src.analysis":
                cmd.append("--no-figures")
            subprocess.run(cmd, cwd=work, check=True)
        new = work / ("results/dev" if args.split == "dev" else "results")
        ok = True
        for name in ("replications.csv", "summary.csv", "sensitivity.csv"):
            old_df, new_df = pd.read_csv(archive / name), pd.read_csv(new / name)
            if "runtime_ms" in old_df.columns:
                old_df, new_df = old_df.drop(columns="runtime_ms"), new_df.drop(columns="runtime_ms")
            if "metric" in old_df.columns:
                old_df = old_df[old_df.metric != "runtime_ms"].reset_index(drop=True)
                new_df = new_df[new_df.metric != "runtime_ms"].reset_index(drop=True)
            ok &= compare(old_df, new_df, f"{args.split}/{name}")
    print("REPRODUCED" if ok else "NOT REPRODUCED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
