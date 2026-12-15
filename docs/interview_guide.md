# Interview and portfolio guide

*Prepared by an AI assistant (Claude Code). The bullets and introduction
describe only verified work, and state the owner's role accurately: the
owner specified, directed and reviewed the project, and an AI assistant
implemented it. The questions and exercises are intentionally left
unanswered for independent practice.*

## Two CV bullets

* Designed and directed **SignEval**, an AI-assisted research prototype
  that tests when technical motion metrics for signing-avatar evaluation
  can be trusted. I defined the research questions, stated hypotheses
  before any results existed, and approved a frozen, checksummed protocol
  (150 synthetic sequences, 4,800 paired comparisons, exploratory bootstrap
  CIs). Implementation was produced with Claude Code.
* Reviewed and communicated three metric failure modes found on synthetic
  data: DTW alignment removed 91–99% of delay-induced error, removing
  observations lowered measured error, and missing data appeared as timing
  distortion. Drafted with AI assistance a Deaf-led human-validation
  protocol using ordinal mixed-effects models, and documented the
  limitations.

## 60-second introduction

> SignEval is a small research prototype about trustworthy evaluation of
> AI-generated signing avatars. Avatar systems are often judged with motion
> metrics, such as how far generated landmarks are from a reference. I
> wanted to know when those numbers can be trusted. I used synthetic,
> clearly non-linguistic trajectories, degraded them in controlled ways
> (noise, missing hand or face landmarks, jitter, delay) and compared
> metrics on the same sequences. I fixed the protocol before running the
> evaluation. Three things stood out. Time alignment hid around 90 to 99
> percent of the error caused by a delay. Missing landmarks could make
> error look smaller. And DTW turned missing data into apparent timing
> problems. The conclusion is that metrics need to be reported side by side
> with coverage and timing, and that they cannot replace Deaf-led
> evaluation. So the project also proposes a participatory human study. I
> directed the project and made the research decisions. The code was
> written with an AI coding assistant, which I state openly.

## Five technical interview questions (unanswered)

1. Why can the mean error over jointly observed landmarks decrease when
   more landmarks are missing? Give a concrete mechanism and explain how
   you would report it.
2. Under a pure playback delay, the DTW mean path offset was about 10.3
   frames for an injected 12-frame delay, while a constant-lag estimator
   recovered exactly 12. What causes the difference?
3. Why did the bootstrap resample whole sequences rather than frames, and
   what would go wrong otherwise?
4. Why was normalised jerk omitted, and under what conditions could a
   smoothness metric be justified for signing motion?
5. How would you specify an ordinal mixed-effects model for naturalness
   ratings with participants and stimuli crossed, and how would you add a
   technical metric as a predictor?

## Independent Python exercise (unanswered)

Write a function `masked_mean_error(ref, deg, ref_mask, deg_mask)` that
takes two arrays of shape `(T, L, 2)` and two boolean masks of shape
`(T, L)`. It should return the mean Euclidean distance over jointly
observed landmark-frames, together with the number of such observations.
It must return `(nan, 0)` instead of `0.0` when nothing is jointly
observed, and must not read coordinates of missing landmarks. Then write
three pytest tests: an identical-input case, a hand-calculated case with
one missing landmark, and a no-overlap case. Do not look at `src/metrics.py`
until you have finished.

## Independent statistical interpretation exercise (unanswered)

Using `results/summary.csv` (complexity `pooled`, channel `all`):

1. Look up the mean `unaligned_error` and its CI for
   `selective_hand_missing` at severities 0.1, 0.3 and 0.6, and for
   `playback_delay` at severity 3. Describe the pattern in two sentences.
2. Explain why the Spearman ρ for `selective_hand_missing` in the frozen
   Figure 3 is positive even though error decreases with masking (see
   `docs/errata.md`), and propose a better baseline.
3. Write one paragraph on what these results do **not** allow you to
   conclude about real signing avatars or their users.
