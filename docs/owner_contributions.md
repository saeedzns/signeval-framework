# Owner Contributions and AI-Assistance Disclosure

SignEval is an **independent, AI-assisted research prototype**. This file
separates what the project owner decided or did from what an AI assistant
(Claude Code) produced. It is updated at every stage. Entries are added
only when they actually happen.

## 1. Owner contributions (verified)

| Date | Contribution | Evidence |
|---|---|---|
| 2026-12-15 | Defined the project: research problem, six research questions, constraints (no NN training, synthetic data only, no participant recruitment), required degradations, metrics, experimental design (3 complexity levels, 10 dev seeds, 50 eval seeds per level, fixed bootstrap seed), human-validation scope, stack and three-stage workflow. | Project brief supplied to Claude Code at session start |
| 2026-12-15 | Selected the five starting sources for the literature review. | Project brief |

## 2. Owner answers to research-design questions

Recorded verbatim in `docs/research_design.md` §6. *Status: pending.*

## 3. AI recommendations and their status

| ID | Recommendation (by Claude Code) | Owner status |
|---|---|---|
| R1 | Report error on jointly observed landmarks **separately** from coverage instead of a missingness penalty (cf. Ham2Pose Eq. 6). | Pending |
| R2 | Treat dimensionless jerk as a descriptive trajectory property, not as a quality score. | Pending |
| R3 | Summarise sensitivity descriptively (paired differences vs. severity) without significance testing. | Pending |
| R4 | Working definitions of "trustworthy" and "inclusive" evaluation (`research_design.md` §5). | Pending |

## 4. Work performed by the AI assistant

* **Stage A:** retrieval and summarisation of sources, access logging,
  drafting `literature_review.md`, `research_design.md`, this file and
  `progress.md`, and setting up a cloud environment network allowlist for
  source access (approved by the owner via the environment prompt).

The owner has not yet independently written code or documentation for this
repository. That will be stated accurately in any CV or portfolio use.
