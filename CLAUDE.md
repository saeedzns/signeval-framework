# CLAUDE.md — working rules for SignEval

* Read `docs/progress.md` first. It records the current stage and open items.
* Work stage by stage (A: literature and design, B: implementation and frozen
  experiment, C: dashboard and documentation). Do not start a stage before
  the previous one is approved by the owner.
* Synthetic trajectories are abstract signals, **never** sign language. Do
  not describe them as signs, signers or avatars.
* Never fabricate data, results, citations, test logs, human ratings or
  owner contributions. Record the owner's answers verbatim and keep them
  separate from AI recommendations.
* Missing landmarks use boolean masks, never zero coordinates.
* Keep the stack to Python, NumPy, pandas, SciPy, Plotly, Streamlit, Pytest
  and Ruff. No GPU, no NN training, no external APIs, no databases.
* After the protocol is frozen, do not change conditions, seeds or metrics
  because of observed results.
* At the end of each stage: update `docs/progress.md`, commit, push to the
  working branch, and verify the remote commit hash.
* The project is complete. Files listed in `results/manifest.json` are
  frozen: never edit them, and never run `python -m src.experiments --split
  eval` in the repository (use `scripts/reproduce.py`). Check with
  `python scripts/verify_frozen.py`.
