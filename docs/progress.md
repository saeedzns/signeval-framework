# Progress Log — SignEval

Durable record so an interrupted session can resume without repeating work.
Read this file and `CLAUDE.md` first.

## Current status

**Project complete (2026-12-15).** Stages A, B and C are done. By owner
instruction, development has stopped: no further milestones.

## Stage A — Literature review and research design

### Done (2026-12-15)

* Created a personal cloud environment `signeval-framework` whose network
  allowlist covers the five specified sources plus doi.org,
  api.crossref.org and arxiv.org. The Default environment blocked all five
  sources (DNS failure).
* Source access results:
  * S1 ACL SLTAT 2022 (Dimou et al.): full text read.
  * S2 WFD–WASLI statement: page read in full. The linked background
    document redirects to a generic index and was inaccessible.
  * S3 DFKI publication 16090: **inaccessible** (bot-protection 403).
    Identity not verified.
  * S4 Springer UAIS 2026 (Oncins et al.): **abstract only** via Crossref.
    The article page redirects to `idp.springer.com`, which is not
    allowlisted.
  * S5 W3C G202: full text read.
  * Additional: Bragg et al. 2019, Ham2Pose 2022, Saunders et al. 2020
    (arXiv full text, partial reading). Several more at abstract or
    metadata level only (see literature review §1.2).
* Wrote `docs/literature_review.md`, `docs/research_design.md` (draft),
  `docs/owner_contributions.md`, this file, `CLAUDE.md`, and a status-only
  `README.md`.

### Verification

* No code exists yet, so there are no tests or lint to run.
* Source claims were checked against retrieved text (quotations copied from
  the retrieved PDFs and HTML).

### Closed (2026-12-15)

* The owner answered Q1–Q3 and decided R1–R4. Recorded verbatim in
  `research_design.md` §6. Stage A approved.
* By owner decision, the S3/S4 access limits are kept and not pursued.
* LICENSE is deferred to Stage C (proposal: MIT, subject to owner approval).

## Stage B — Implementation and frozen experiment

### Done (2026-12-15)

* Read Balasubramanian et al. (2015) in full. The environment allowlist
  was extended (with owner approval) to the J NeuroEng Rehabil hosts and
  `idp.springer.com`. Result: **jerk omitted** (research_design §6).
* Implemented `src/generation.py`, `degradation.py`, `metrics.py`,
  `experiments.py` and `analysis.py`; tests in `tests/`; CI in
  `.github/workflows/ci.yml`; pinned `requirements.txt` (Python 3.13.18).
* Ran development seeds (`results/dev/`). This found and fixed one
  lag-estimator defect before the freeze (protocol §9).
* **Protocol frozen** in commit `0b23a36973c5bcfd199b6b68486a6653d3c2c0f2`
  (`docs/experiment_protocol.md` v1.0), before any evaluation seed was run.
* Ran the frozen evaluation on 150 sequences (4,800 pairs, 19,200 rows) in
  122.6 s. `results/manifest.json` records code commit `0b23a36` with
  `src_uncommitted_changes: false`, plus SHA-256 hashes of inputs and
  outputs.
* Post-freeze deviations: **none**.
* Wrote `docs/limitations.md` and the README results section.

### Verification (actual results)

* `ruff check .` → "All checks passed!"
* `pytest -q` → "34 passed" (generation/degradation 18, metrics 12,
  analysis 4, counting parametrised cases)
* `python -m src.experiments --split eval` → "19200 rows, 150 sequences,
  122.6 s"
* `python -m src.analysis --split eval` → wrote summary, sensitivity,
  3 figures and the manifest.
* Implementation verification only. **Empirical human validation: not
  performed.**

### Known limitations carried forward

See `docs/limitations.md`. The key ones:
* DTW boundary and missing-block artifacts;
* undefined cells at ≥60% missingness;
* the Spearman ρ for the selective condition includes the undelayed
  reference;
* no smoothness metric.

## Stage C — Dashboard, documentation and publication

### Done (2026-12-15)

* The owner approved Stage B and the Stage C decisions (see
  `owner_contributions.md`).
* Frozen evaluation preserved: no file listed in `results/manifest.json`
  was modified. `scripts/verify_frozen.py` → 14/14 OK **before** Stage C.
  The after-Stage-C result is recorded below.
* Added `scripts/verify_frozen.py`, `scripts/reproduce.py` (runs in a
  temporary copy and never writes to `results/`) and
  `scripts/corrected_figures.py` (writes
  `results/figures_corrected/fig3_sensitivity_corrected.png`).
* Added `docs/errata.md` (E1 heatmap presentation, E2 150 + 4,650 pairs,
  E3 91–99% pooled vs 88–99% per level).
* Built the dashboard `app.py`: interactive seeds 5000–5099 only; three
  findings; warnings for low coverage, undefined metrics and DTW
  artifacts; frozen results with a live hash check. Screenshots are in
  `docs/img/`.
* Wrote `human_validation_protocol.md`, `responsible_ai.md`,
  `interview_guide.md`, LICENSE (MIT) and the final README.
* `requirements.txt` is unchanged (its hash is in the manifest). Streamlit
  was already pinned there, so no extra dependency file was needed.
* Added E501 per-file ignores for `app.py` and `scripts/` in
  `pyproject.toml` (long explanatory strings).

### Final verification (actual results, 2026-12-15)

* Clean install of `requirements.txt` in a fresh venv: installed versions
  match the pins exactly.
* `ruff check .` → "All checks passed!"
* `pytest -q` → "43 passed" (includes the dashboard AppTest smoke test,
  dashboard/archive consistency tests, the frozen-hash test and the
  relative-link test).
* `python scripts/verify_frozen.py` → "14/14 files verified" **after**
  Stage C, the same as before.
* `python scripts/reproduce.py --split dev` → "REPRODUCED" (replications,
  summary and sensitivity match the archive; run in a temporary copy). The
  frozen evaluation was **not** re-run, by owner instruction.
* Dashboard was served with `streamlit run app.py`, and 3 screenshots were
  captured with Playwright (`docs/img/`).
* Remote push and CI status: reported in the final Stage C summary.
