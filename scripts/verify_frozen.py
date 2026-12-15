"""Verify the SHA-256 hashes recorded in a results manifest.

Usage: python scripts/verify_frozen.py [results/manifest.json]

Checks every input (source, protocol, requirements) and output (results,
figures) listed in the manifest against the files in the working tree.
Exit status 0 only if every file exists and matches.
"""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def verify(manifest_path: Path) -> list[tuple[str, str]]:
    manifest = json.loads(manifest_path.read_text())
    report = []
    for group in ("input_hashes_sha256", "output_hashes_sha256"):
        for rel, expected in manifest[group].items():
            path = ROOT / rel
            if not path.exists():
                report.append((rel, "MISSING"))
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            report.append((rel, "OK" if actual == expected else "MISMATCH"))
    return report


def main() -> int:
    manifest_path = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "results/manifest.json")
    report = verify(manifest_path)
    for rel, status in report:
        print(f"{status:8s} {rel}")
    bad = [r for r in report if r[1] != "OK"]
    print(f"{len(report) - len(bad)}/{len(report)} files verified against {manifest_path.relative_to(ROOT)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
