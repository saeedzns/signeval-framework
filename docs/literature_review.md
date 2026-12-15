# Literature Review — SignEval

*Stage A. Prepared with AI assistance (Claude Code). Reviewed: 2026-12-15.*

This review is deliberately concise. Its purpose is to ground the design of a
**technical** evaluation framework for synthetic motion, and to state clearly
what such a framework cannot establish about signing avatars.

## 1. Access log

Each source is labelled by the level of access actually achieved in this
session. Nothing below is reported beyond that level.

| Level | Meaning |
|---|---|
| **Full text** | The document was retrieved and the cited passages were read. |
| **Full text (partial reading)** | Full text retrieved; only the named sections were read. |
| **Abstract only** | Only bibliographic metadata and abstract were available (via Crossref or arXiv). |
| **Metadata only** | Identity (title/authors/venue/DOI) verified via Crossref; no abstract or text read. |
| **Inaccessible** | Could not be retrieved; identity not verified. |

### 1.1 Sources specified by the project owner

| # | Source | Verified identity | Access | Relevance |
|---|---|---|---|---|
| S1 | aclanthology.org/2022.sltat-1.6 | Dimou, A.-L., Papavassiliou, V., McDonald, J., Goulas, T., Vasilaki, K., Vacalopoulou, A., Fotinea, S.-E., Efthimiou, E., Wolfe, R. (2022). *Signing Avatar Performance Evaluation within the EASIER Project.* Proc. 7th Int. Workshop on Sign Language Translation and Avatar Technology (SLTAT 7), LREC 2022, pp. 39–44. | Full text (PDF, 6 pp.) | High: human-centred avatar evaluation method |
| S2 | wfdeaf.org/wfd-wasli-issue-statement-signing-avatars | World Federation of the Deaf (WFD) & World Association of Sign Language Interpreters (WASLI). *WFD and WASLI Issue Statement on Signing Avatars.* Published 14 March 2018 (page metadata: modified 11 Feb 2025). | Full text of the statement page. The linked "further background" document now redirects to a generic resources index, so **it was inaccessible**. | High: Deaf community position |
| S3 | dfki.de … /publication/16090 | **Not verified.** The page returned a bot-protection challenge (HTTP 403). | **Inaccessible** | Unknown |
| S4 | link.springer.com/article/10.1007/s10209-026-01388-7 | Oncins, E., Serrat-Roozen, I., Orero, P. (2026). *AI-driven sign language interpreting avatars: navigating challenges to address communication gaps.* Universal Access in the Information Society 25(4). Published online 28 Sep 2026. CC BY 4.0. | **Abstract only** (via Crossref). The Springer page redirects to an authentication host that this environment cannot reach. | Medium: regulatory/risk framing |
| S5 | w3.org/WAI/WCAG22/Techniques/general/G202 | W3C WAI. *Technique G202: Ensuring keyboard control for all functionality.* Sufficient technique for WCAG SC 2.1.1 Keyboard. | Full text | Applies to the dashboard only, not to avatar evaluation |

**Note on S3.** Crossref lists a 2025 avatar evaluation paper
(Wasserroth, Avramidis, Czehmann, Kojic, Nunnari, Möller; IVA Adjunct '25,
doi:10.1145/3742886.3756719) whose co-authors may be DFKI researchers. I
**could not confirm** that this is the publication at S3, so it is listed
separately below and not treated as S3.

### 1.2 Additional sources located during review

| Source | Access | Why included |
|---|---|---|
| Bragg, D. et al. (2019). *Sign Language Recognition, Generation, and Translation: An Interdisciplinary Perspective.* ASSETS '19, pp. 16–31. doi:10.1145/3308561.3353774; arXiv:1908.08597 | Full text (partial reading: "Avatars & Computer Graphics", "Deaf Involvement" / calls to action) | Interdisciplinary challenges; Deaf involvement |
| Shalev-Arkushin, R., Moryossef, A., Fried, O. (2022). *Ham2Pose: Animating Sign Language Notation into Pose Sequences.* arXiv:2211.13613 | Full text (partial reading: §7 Evaluation, Eq. 6) | Pose-sequence distance with missing keypoints; DTW-based metrics |
| Saunders, B., Camgoz, N. C., Bowden, R. (2020). *Progressive Transformers for End-to-End Sign Language Production.* arXiv:2004.14874 | Full text (partial reading: §3 output/DTW alignment, §4.2 evaluation) | DTW alignment and back-translation evaluation in sign language production |
| Esselink, L. et al. (2023). *Exploring automatic text-to-sign translation in a healthcare setting.* UAIS. doi:10.1007/s10209-023-01042-6 | Abstract only | Comprehension of avatar vs. human signer |
| Wolfe, R. et al. (2022). *Sign Language Avatars: A Question of Representation.* Information 13(4):206. doi:10.3390/info13040206 | Abstract only | Representation challenges |
| Aziz, M., Othman, A. (2023). *Evolution and Trends in Sign Language Avatar Systems.* Multimodal Technol. Interact. 7(10):97. doi:10.3390/mti7100097 | Abstract only | Systematic review covering objective and subjective evaluation |
| Kipp, M. et al. (2011). *Assessing the deaf user perspective on sign language avatars.* ASSETS '11, pp. 107–114. doi:10.1145/2049536.2049557 | Metadata only | Cited by S1. Not read. |
| Kacorri, H. et al. (2015). *Demographic and Experiential Factors Influencing Acceptance of Sign Language Animation by Deaf Users.* ASSETS '15, pp. 147–154. doi:10.1145/2700648.2809860 | Metadata only | Cited by S1. Not read. |
| Wasserroth, F. et al. (2025). *Evaluation of a Sign Language Avatar on Comprehensibility, User Experience & Acceptability.* IVA Adjunct '25. doi:10.1145/3742886.3756719 | Metadata only | Not read. |
| Sakoe, H., Chiba, S. (1978). *Dynamic programming algorithm optimization for spoken word recognition.* IEEE Trans. ASSP 26(1):43–49. doi:10.1109/TASSP.1978.1163055 | Metadata only | Origin of DTW. Cited for the algorithm's identity only. |
| Balasubramanian, S., Melendez-Calderon, A., Roby-Brami, A., Burdet, E. (2015). *On the analysis of movement smoothness.* J. NeuroEng. Rehabil. 12:112. doi:10.1186/s12984-015-0090-9 | Full text (read in Stage B, before the metric set was frozen; partial reading: definitions, rhythmic-movement section, recommendations) | Decided whether a jerk metric is justified (see §2.3) |

## 2. Findings by theme

### 2.1 Human-centred evaluation of signing avatars

* **S1 (full text)** describes an online questionnaire used in the EASIER
  project. Its key performance indicators are user-centric: "perceived
  naturalness and comprehensibility" (§2). Comprehensibility was a yes/no
  response and naturalness a 1–5 rating. Instructions were available in
  sign language video by an L1 signer, with optional text, and users took
  part in designing the questionnaire format.
* The pilot (Greek Sign Language) compared two avatars (PAULA, FRANÇOISE).
  91 distinct IP addresses visited the questionnaire; **32 completed it**
  (17 self-identified L1 signers, 15 L2). Part A presented the avatars
  head-to-head in randomised order (19 stimuli). Part B rated hand motion,
  body motion, head/eye movement and mouth movement separately.
* Reported results: PAULA was chosen in 428 of 608 head-to-head occurrences.
  Mann–Whitney U tests compared L1 and L2 ratings (FRANÇOISE: p = 0.0004 in
  Part A, p = 0.022 in Part B; PAULA: p = 0.17 and p = 0.087). The authors
  call the analysis descriptive and initial, and state that larger,
  randomly sampled pools are needed.
* *Observation for SignEval (my reading, not the authors' claim):* each
  participant rated many stimuli, but the paper does not state how this
  repeated-measures structure was handled in the tests. This motivates
  participant-level modelling in `docs/human_validation_protocol.md`.
* *Relevance:* S1 rates **hand, body, head/eye and mouth channels
  separately**. That supports reporting SignEval's technical metrics per
  channel, but it shows only that people *perceive* channels separately.
  It does not show that our synthetic channel errors relate to those
  ratings.
* **Esselink et al. (abstract only)** report that individual signs by an
  avatar were recognised almost as often as by a human signer, but
  sentence comprehension and clarity were substantially lower. They name
  limited control over mouth shapes, prosody (relative speed and intensity)
  and transitions. *Implication:* sign-level similarity does not guarantee
  sentence-level comprehension, and timing/prosody matter.

### 2.2 Deaf community position and participation

* **S2 (full text of statement page)**: WFD and WASLI "caution against the
  use of signing avatars as a replacement for human signers". They state
  that "a word-to-sign exact translation is not possible because any
  translation needs to consider the context and the cultural norms", and
  that computer-generated translations "cannot render culturally
  appropriate translations as would be provided by live interpretations
  from a human sign language interpreter."
* **Bragg et al. (full text, partial)**: the first call to action is
  "Involve Deaf team members throughout". The paper notes that current
  avatar pipelines need human intervention, that avatar quality has been
  measured "via perceptual and comprehension studies with DHH
  participants", and calls for "more appropriate metrics developed by the
  Deaf community".
* Bragg et al. also give an example that matters directly for SignEval: in
  ASL, *BUMPY PLANE RIDE* differs from *PLANE RIDE* only by making the
  movement bumpy. **A change in motion smoothness can therefore be
  meaningful rather than an error**, so a jerk-based "smoothness" metric
  cannot be read as a quality score in real signing.
* **S4 (abstract only)** approaches avatars through EU law (European
  Accessibility Act, AI Act, GDPR). It notes that sign language
  interpreting is an exception to the "low-risk" labelling of most media
  accessibility services, and concludes that AI-driven avatar interpreting
  "could be the solution that fulfils all three EU laws".
* **S2 and S4 address different questions.** S4's abstract discusses
  whether avatar interpreting *could* satisfy legal requirements. S2
  concerns linguistic quality and whether avatars should *replace* human
  interpreters. A system could in principle meet a legal framework and
  still be unacceptable to Deaf communities as a replacement for human
  interpreters, so the two positions are not necessarily contradictory.
  S4's argument was not read, so it is not assessed here.

### 2.3 Technical (motion-based) evaluation

* **Ham2Pose (full text, partial)** reviews pose-sequence metrics. It notes
  that Average Position Error "compares absolute positions" and is
  therefore "sensitive to different body shapes and slight changes in
  timing". DTW-MJE "measures the mean distance between pose keypoints
  after aligning them temporally using DTW", but "it is unclear from the
  original DTW-MJE definition how to handle missing keypoints".
* Ham2Pose's Eq. 6 sets the distance to 0 when the reference keypoint is
  missing, to ‖ref‖₂ / 2 when only the other keypoint is missing, and to
  ‖ref − other‖₂ otherwise. Its metric was validated as a retrieval
  measure on a real sign language dataset (AUTSL), **not against human
  judgements**.
* *Design consequence (AI recommendation):* SignEval should **not** fold
  missingness into a single distance through a fixed penalty. It should
  report error on jointly observed points **separately** from coverage, so
  that a metric cannot look "good" just because difficult landmarks are
  missing.
* **Saunders et al. (full text, partial)** apply DTW to align produced and
  reference pose sequences "to ease the visual comparison". Their main
  quantitative evaluation is back-translation (an automatic translation
  model reads the produced poses). *Implication:* alignment is common in
  this literature. That supports RQ2's concern that alignment can hide
  timing errors, which is why SignEval reports aligned and unaligned errors
  side by side.
* **Balasubramanian et al. (full text, partial)** define the dimensionless
  jerk (DLJ) and log dimensionless jerk (LDLJ) over a movement's start and
  end times (t1, t2). They state that "both DLJ and LDLJ are very sensitive
  to measurement noise and have poor reliability". They also conclude that
  "the smoothness measures cannot be used on an entire rhythmic movement to
  estimate smoothness". Rhythmic movements would first have to be
  segmented into discrete components. *Consequence:* SignEval's continuous,
  unsegmented synthetic trajectories do not meet these preconditions, so
  jerk was **omitted** (owner rule, research_design §6).
* **Aziz & Othman (abstract only)** found no standardised development
  framework across 47 reviewed avatar papers (1982–2022) and discuss both
  objective and subjective evaluation.

### 2.4 Accessibility of the research tooling

* **S5 (full text)**: G202 is a *sufficient* technique for WCAG 2.2
  SC 2.1.1 *Keyboard* (Level A). Its test is: identify all functionality,
  then check that all of it can be accessed using only the keyboard or a
  keyboard interface. W3C states that techniques are informative and
  "not required to meet WCAG".
* *Scope:* G202 applies to the SignEval dashboard (Stage C). It says
  nothing about whether signing content itself is accessible. Following it
  does not make the dashboard WCAG-conformant, and no conformance will be
  claimed.

## 3. Synthesis: what technical metrics can and cannot tell us

| Question | Can synthetic-motion metrics answer it? | Basis |
|---|---|---|
| Does a metric respond to injected spatial noise, missingness, jitter or delay? | **Yes.** This is a controlled-perturbation check of metric behaviour. | Design of this project |
| Does temporal alignment hide timing errors? | **Yes, for synthetic delays.** It can be shown by comparing aligned and unaligned errors. | Saunders et al.; Ham2Pose |
| Is a signing avatar comprehensible, natural, acceptable or trusted? | **No.** This needs Deaf participants and sign language experts. | S1, S2, Bragg et al., Esselink et al. |
| Is the signing linguistically or culturally appropriate? | **No.** | S2, Bragg et al. |
| Is lower jerk "better"? | **Not in general.** Movement quality can carry meaning. | Bragg et al. (modulation example) |
| Do metric values predict human ratings? | **Unknown.** It would need a human study (proposed, not performed). | Gap: no source read here establishes this |

## 4. Limitations of this review

* One of the five specified sources (S3) was inaccessible, and its identity
  is unverified. One (S4) was abstract-only. The detailed WFD/WASLI
  background document was inaccessible.
* The S4 and DFKI sources were not pursued further, by owner decision
  (2026-12-15).
* Several frequently cited avatar evaluation studies (Kipp et al. 2011;
  Kacorri et al. 2015; Wasserroth et al. 2025) were verified only at the
  metadata level and **were not read**. They are listed so they can be read
  later, not as evidence.
* No systematic search strategy was used. The review is targeted, not
  exhaustive.
* The literature search, retrieval and summarisation were performed by an
  AI assistant (Claude Code). Quotations were extracted from the retrieved
  text. The project owner has not yet independently checked the summaries.
