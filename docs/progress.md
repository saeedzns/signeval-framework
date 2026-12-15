# Progress Log — SignEval

Durable record so an interrupted session can resume without repeating work.
Read this file and `CLAUDE.md` first.

## Current status

**Stage A — in progress: awaiting owner answers to the three
research-design questions.** Do not start Stage B until the answers are
recorded verbatim in `docs/research_design.md` §6 and the owner approves the
design.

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

### Open items

1. Owner answers to Q1–Q3 (asked 2026-12-15).
2. Owner decision on AI recommendations R1–R4 (`owner_contributions.md`).
3. Optional: if the owner wants S3 and the S4 full text, they could supply
   the PDFs or allowlist `idp.springer.com`. S3 is behind bot protection,
   which will not be bypassed.
4. LICENSE choice is deferred to Stage C (default proposal: MIT, subject to
   owner approval).

## Stage B — Implementation and frozen experiment

Not started.

## Stage C — Dashboard, documentation and publication

Not started.
