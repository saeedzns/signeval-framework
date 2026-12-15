import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

import app
from src import metrics
from src.generation import DEV_SEEDS, EVAL_SEEDS, generate

ROOT = Path(__file__).resolve().parent.parent


def test_interactive_examples_never_use_protected_seeds():
    assert not set(app.INTERACTIVE_SEEDS) & (set(DEV_SEEDS) | set(EVAL_SEEDS))
    with pytest.raises(ValueError):
        app.interactive_example("low", EVAL_SEEDS[0], "reference", 0)


def test_interactive_metrics_match_library():
    ref, deg, table, _ = app.interactive_example("medium", 5003, "playback_delay", 6)
    rows, _ = metrics.evaluate_pair(ref, deg)
    expected = pd.DataFrame(rows)
    pd.testing.assert_frame_equal(table, expected)
    assert table.set_index("channel").loc["all", "estimated_lag_frames"] == 6


def test_dashboard_findings_match_archived_summary():
    summary, _, _ = app.load_frozen()
    raw = pd.read_csv(ROOT / "results/summary.csv")
    k = app.key_findings(summary)
    row = raw[(raw.complexity == "pooled") & (raw.condition == "playback_delay") & (raw.severity == 12)
              & (raw.channel == "all") & (raw.metric == "unaligned_error")]
    assert k["delay12_unaligned"] == row["mean"].iloc[0]
    assert round(k["reduction_pooled_min"], 2) == 0.91 and round(k["reduction_level_min"], 2) == 0.88


def test_warnings_for_undefined_and_low_coverage():
    ref = generate(5001, "low")
    from src.degradation import degrade

    rows, _ = metrics.evaluate_pair(ref, degrade(ref, "hand_missing_random", 1.0))
    hand = pd.Series(next(r for r in rows if r["channel"] == "hand"))
    text = " ".join(app.channel_warnings(hand))
    assert "Coverage is 0%" in text and "undefined" in text


def test_archived_outputs_verified_by_dashboard():
    manifest = json.loads((ROOT / "results/manifest.json").read_text())
    ok, total = app.verify_outputs(manifest)
    assert ok == total == 6


def test_frozen_hash_script_passes():
    cmd = [sys.executable, "scripts/verify_frozen.py"]
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stdout


def test_dashboard_page_renders():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception
    text = " ".join(m.value for m in at.markdown)
    assert "0.153" in text  # frozen 12-frame delay unaligned error, pooled
    successes = " ".join(s.value for s in at.success)
    assert "6/6" in successes
    # switch the interactive example to a fully missing hand channel: warnings must appear
    from src.degradation import CONDITIONS

    at.selectbox(key="condition").select_index(list(CONDITIONS).index("hand_missing_random")).run()
    at.select_slider(key="severity_hand_missing_random").set_value(1.0).run()
    assert not at.exception
    assert any("undefined" in w.value for w in at.warning)


def test_warning_for_missing_data_appearing_as_timing_distortion():
    ref = generate(5002, "medium")
    from src.degradation import degrade

    rows, _ = metrics.evaluate_pair(ref, degrade(ref, "hand_missing_block", 0.3))
    hand = pd.Series(next(r for r in rows if r["channel"] == "hand"))
    assert hand.unaligned_error == 0 and hand.dtw_aligned_error > 0
    assert any("timing distortion" in w for w in app.channel_warnings(hand))
