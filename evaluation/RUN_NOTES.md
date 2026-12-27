# How to inspect these measurements

The primary comparison is `after_1_5b_raw.json` (hybrid retrieval) against `focused_1_5b_raw.json` (course-aware retrieval). Each contains 25 real responses from the same locally running 1.5B model. `graded_results.json` combines those 50 observations with explicit rubric annotations. Candidate verification of the scores is pending.

`comparison_raw.json` contains the earlier 0.5B development run, with 25 BM25 and 25 hybrid observations. It is retained for provenance and is excluded from the primary comparison. Do not combine its rows with the main accuracy denominator.

## What changed

The independent setting is the retrieval pipeline. The baseline indexes 160-word windows with 30-word overlap and fuses BM25 with TF-IDF cosine. The selected method indexes paragraph/table blocks capped at 180 words, scopes recognised courses, prefers explicitly requested unit headings and uses a single passage for a direct course-code lookup. It otherwise returns at most five passages. It is a composite method intervention: no claim is made about which individual heuristic caused the improvement.

The model weights, CPU thread count, source document, system prompt, temperature, seed, context limit and maximum output length are fixed between the two primary runs. The model server was restarted between those runs, and one unmeasured warm-up preceded each.

## Metadata correction

The original raw recorder's top-level `chunk_words: 160` field describes the fixed-word baseline index, including in the focused-run file. The actual focused method uses paragraph/table blocks of at most 180 words and a variable count of up to five passages. The recorded source texts and method identifiers are unchanged. The recorder now writes an explicit `retrieval_config` description for future runs.

Several reference-page annotations were corrected during grading: Python Laboratory is on PDF page 36, Human Values and Ethics has its detailed entry on page 102, and some curriculum headings span adjacent pages. `questions.json` and the graded results carry the corrected annotations; original raw files are retained. The questions and observed model answers were not edited.

## Score definitions

- Correctness is binary and requires all requested parts. Correct facts with a missing required comparison still score 0.
- A hallucination flag means at least one unsupported factual claim. An incorrect safe refusal scores 0 for accuracy and 0 for hallucination.
- The five absent questions require an explicit acknowledgement that the answer is unavailable. Assuming that a requirement does not exist is not equivalent to finding its absence in the document.
- Valid inline citations are a separate diagnostic. Neither model consistently produced them. The application still shows the page and full retrieved passage for every generated answer. An existing page number is not proof of claim support.
- Gold-page retrieval is an any-hit metric. It does not mean the complete evidence or the correct table cells were retrieved.
- RSS is the peak sampled simultaneous sum of evaluator Python and model-server working sets, every 50 ms. It excludes the UI process, browser and whole-machine RAM.

The answer key, grading notes and ten remaining final-version failures are available for review. The small, development-visible question set is not a representative production benchmark.
