# Human-Validation Protocol (proposed, not performed)

*Status: **proposal only.** No participants have been recruited, and no
human data exist. Drafted by an AI assistant (Claude Code) as a starting
point. It must be **co-designed and led with Deaf community members and
sign language experts** before any use, and requires ethical approval.*

## 1. Purpose

SignEval shows how technical motion metrics behave on synthetic data. It
cannot show whether those metrics relate to what matters to people. A
future study would ask:

1. Are signing-avatar outputs **comprehensible**, **natural**, **usable**
   and **acceptable** to Deaf sign language users, and where do they fail?
2. Which technical measurements (coverage, aligned and unaligned error,
   lag, warping), if any, are **associated** with these human outcomes?
3. Which quality dimensions (for example facial grammar, prosody, use of
   space, cultural appropriateness) are **not captured** by technical
   metrics at all?

## 2. Participatory design (before any data collection)

* **Deaf leadership.** Deaf researchers or community representatives
  co-lead the study, with decision rights over aims, criteria, materials
  and interpretation. This is not an advisory-only role.
* **Defining criteria together.** Requirements and evaluation criteria
  (what counts as comprehensible, natural or acceptable, and in which
  contexts avatars are or are not appropriate) are set in workshops with
  community members, interpreters and sign language linguists. The WFD–WASLI
  caution against replacing human interpreters is a starting position.
* **Linguistic and cultural diversity.** Work in a specific named sign
  language. Recruit across ages, regions, language backgrounds (including
  early and later signers) and Deaf, DeafBlind and hard-of-hearing users
  where relevant. Avoid treating any group as a single homogeneous
  population.
* **Accessible communication.** All study communication is in the target
  sign language (video), with written text as an option. Qualified
  interpreters are available, and participants choose their preferred
  communication mode.
* **Compensation.** Pay participants and community co-researchers fairly
  for their time and expertise, at a rate agreed with community partners.
* **Feedback loop.** Results are reported back in sign language, and
  participants can influence follow-up decisions.

## 3. Study design (to be finalised with partners)

* **Repeated measures.** Each participant evaluates multiple stimuli: human
  signer videos (reference), avatar outputs, and avatar outputs with
  controlled technical degradations (for example delay, missing facial
  channel).
* **Order control.** Randomise stimulus order per participant, and
  counterbalance conditions across stimulus sets (for example a Latin
  square) so that no participant sees the same content in two conditions.
* **Stimuli.** Content selected with linguists for relevance and
  difficulty. Several items per condition, so that results are not driven
  by single items.
* **Pilot.** Pilot with a small community group to test tasks, timing and
  accessibility before the main study.
* **Sample size.** Decide this from the pilot and from simulation of the
  planned mixed model. Be explicit that feasible sample sizes in specific
  Deaf communities may limit precision. Report precision rather than claim
  definitive effects.

## 4. Measures

| Construct | Measure (to be validated with partners) |
|---|---|
| Comprehension | Content questions answered in sign language or by choosing among signed/pictorial options; retelling scored by trained Deaf raters blind to condition |
| Perceived naturalness | Rating scale (for example 1–5), item-level |
| Usability | An adapted usability questionnaire administered in sign language (adaptation and validation needed) |
| Trust and acceptance | Ratings on trust in the information and on acceptability for given contexts (for example announcements vs. medical or legal information) |
| Communication breakdowns | Moments where meaning was lost, marked by participants or raters |
| Qualitative feedback | Semi-structured interviews in sign language, analysed thematically with Deaf co-researchers |

## 5. Analysis plan (exploratory unless pre-registered)

* **Ordinal ratings:** cumulative-link (ordinal) mixed-effects models with
  random intercepts for **participants** and **stimuli**, plus random slopes
  for condition where the data support them. This avoids treating
  repeated ratings as independent observations.
* **Comprehension (binary or proportion):** logistic mixed-effects models
  with the same random-effects structure.
* **Uncertainty:** report estimates with confidence or credible intervals.
  Use participant-level bootstrap where appropriate. Report all outcomes,
  including null and negative results.
* **Group comparisons** (for example by language background) only where
  they are predeclared, justified by the research question and adequately
  sampled, and interpreted cautiously. They are never treated as
  demonstrating fairness.
* **Linking technical metrics to human outcomes:** for avatar stimuli with
  computed metrics, add the metrics (standardised) as predictors in the
  mixed models. Estimate associations with uncertainty. Examine where
  metrics disagree with human judgement, which may be the most informative
  cases. Associations do **not** establish that a metric is a valid proxy.
  Validity would need replication across content, languages and systems.
* **Measurement validity:** check rating reliability (inter-rater agreement
  for comprehension scoring) and whether translated questionnaires behave
  as intended.

### Potential confounders

These must be addressed:
* signing proficiency and age of acquisition;
* familiarity with avatars;
* content difficulty;
* video quality and display device;
* fatigue and order effects;
* the participant's attitude toward avatars replacing interpreters, which
  can legitimately shape acceptance and is a finding, not noise.

## 6. Ethics, consent and privacy

* **Ethical approval** from an appropriate research ethics committee before
  recruitment.
* **Accessible informed consent** in sign language video, with text, and
  with an interpreter available. Consent is ongoing, and participants may
  withdraw without giving a reason.
* **Data minimisation:** collect only what the research questions need.
  Ratings and responses are stored separately from identity.
* **Identifiable video and motion data:** signing videos and pose data can
  identify people (face, body, signing style). Record participants only if
  needed and consented to separately. Store securely, restrict access,
  define retention and deletion, and do not reuse for other purposes,
  including model training, without explicit separate consent.
* **Human oversight:** researchers and Deaf co-researchers review all
  automated scoring. No automated decision about participants.
* **Human communication alternatives:** participants can always
  communicate with a human (Deaf researcher or interpreter). The study must
  not imply that avatars are an adequate replacement for qualified human
  interpreters.

## 7. Why technical evaluation cannot replace this study

SignEval's own results show that technical metrics can look good while
information is missing, and that alignment can hide timing failures. More
fundamentally, motion similarity does not measure meaning, grammar
(including facial and non-manual features), prosody, cultural
appropriateness or whether a community wants a technology in a given
context. These can only be assessed with, and judged by, Deaf sign
language users and experts.
