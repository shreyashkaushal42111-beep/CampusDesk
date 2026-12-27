# CampusDesk

An on-device question-answering assistant over Anna University's 406-page B.Tech. Artificial Intelligence and Data Science syllabus. It returns retrieved passages with PDF links and runs generation on a local CPU model.

## Run in under 10 minutes

**Windows x64 portable package (separate download):** extract the portable ZIP, double-click `START_WINDOWS.bat`, and open <http://127.0.0.1:8088>. Python, model, source PDF, index and llama.cpp are bundled. Windows 10/11 x64 and Microsoft Visual C++ x64 Runtime are prerequisites. If that runtime is missing, the launcher provides its official Microsoft download link; see `third_party/WINDOWS_RUNTIME.md`. No model/Python installation, login, paid API or network connection is required for inference after prerequisites are present. Keep the terminal open. Press Ctrl+C there to stop both servers.

**Source checkout:** install Python 3.10+, run `python setup.py` once with internet, then `python run.py`. Setup downloads about 1.1 GB of model weights plus the runtime and PDF. A fresh download may exceed ten minutes on a slow connection; the portable bundle avoids that step. The automatic runtime installer supports Windows x64. On Linux/macOS install `llama-server` from the pinned release into `runtime/`.

Recommended review machine: Windows 10/11 x64, Microsoft Visual C++ x64 Runtime, 16 GB RAM and at least 3 GB free disk space. Measured host: Windows, 16 logical CPUs, approximately 15.69 GiB physical RAM. CPU inference uses eight threads, a 4096-token context and one request at a time. Ports 8088 and 8091 must be available.

## Measured result

One independent variable: the retrieval pipeline. Before uses fixed-word BM25 + TF-IDF hybrid retrieval. After uses course-aware paragraph retrieval with course scoping and unit-heading preference. This is a composite method change; individual heuristics are not separately isolated. Both use Qwen2.5-1.5B-Instruct Q4_K_M (1.54B parameters), the same 25 questions, prompt, temperature 0, seed 42 and maximum 180 output tokens.

| Metric | Before: hybrid | After: course-aware |
|---|---:|---:|
| Correct / 25 | 12 | 15 |
| Accuracy | 48% | 60% |
| Mean response (seconds) | 18.99 | 7.56 |
| Peak combined RSS (MiB) | 2195.7 | 1698.5 |
| Unsupported claim rate | 48% | 32% |

Scores are explicit assistant-prepared rubric annotations and need candidate verification. Latency includes retrieval and generation, excludes startup/download/indexing. RSS is the simultaneous sampled evaluator Python plus model-server working set every 50 ms, excluding browser. The 25 development-visible questions are small and not representative of all real queries. See `Evaluation.xlsx` for every answer and grading note.

## Architecture

`PDF -> paragraph/table blocks -> course/section-aware retrieval -> up to five passages -> local Qwen -> answer and source viewer`

The baseline uses 160-word chunks with 30-word overlap. The selected paragraph index caps long blocks at 180 words with 30-word overlap. Both preserve PDF page boundaries. RRF uses a constant of 60. The selected method scopes known course names/codes, reduces irrelevant title matches, prefers explicitly requested unit headings and uses one passage for direct course-code questions. No answer-key values are embedded in retrieval. No embeddings API or vector database is needed. The model prompt requests abstention on missing information. Invalid/missing citations are flagged. Showing an existing page does not establish that every generated claim is supported.

## Files to review

- `Assignment_Report.pdf`: build, evaluation, failures, university rationale and pilot pitch.
- `Evaluation.xlsx`: comparison and all 50 scored observations.
- `evaluation/graded_results.json`: raw answers, source chunks and grading.
- `evaluation/questions.json`: 10 easy, 10 hard and 5 unavailable questions, answer key and source pages.
- `University_Scoring.xlsx`: 25 accounts, editable weights and evidence.
- `research/universities.json` and `.csv`: machine-readable research.
- `Demo_and_Pitch.mp4`: three-minute narrated demonstration.
- `Tools_and_Week_One.pdf`: assistance disclosure, time and first-week plan.
- `docs/REVIEW_FIRST.md`: candidate review and remaining submission actions.

## Reproduce

Run `python -m unittest discover -s tests -v` for core checks. Keep the app open and run `EVALUATE_WINDOWS.bat`, or `python benchmark.py --run-id reviewer --methods focused --model-label Qwen2.5-1.5B`. Grade the new `evaluation/reviewer_raw.json` against the documented rubric; no scores are invented automatically. Both 1.5B raw runs are retained. The initial 0.5B development log also includes BM25 observations and is excluded from the primary retrieval comparison.

For a CLI question while the server runs: `python campusdesk.py "What is the course code for Human Values and Ethics?"`. To rebuild the index: `python campusdesk.py --index`.

## Sources and reproducibility

- Document: <https://cac.annauniv.edu/aidetails/afug_2021_fu/Revised/IandC/B.Tech.AIDS--.pdf>
- Selected model: <https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF>
- Earlier development model: <https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF>
- Runtime: <https://github.com/ggml-org/llama.cpp/releases/tag/b7760>

Exact revisions and SHA-256 hashes are in `asset_manifest.json`. Citations use **PDF page numbers**, which diverge from printed labels after inserted curriculum pages. University observations were checked on 27 December 2026. Institutional claims are not audited and budgets/buying intent are unknown.

## Boundaries

The local servers bind to loopback. Application inference is restricted to a fixed local endpoint; the interface loads no external assets. Initial setup fetches public assets; normal questions require no external model service. This does not constitute a whole-machine network-isolation audit.

The prototype uses one public English syllabus. It has no OCR, multilingual guarantee, authentication, document permissions, encryption, ERP integration, robust prompt-injection defence or proof of factual correctness. Retrieved instructions are explicitly treated as untrusted text, but that prompt is not a security guarantee. Do not ingest private student or staff records before adding and testing institutional controls. The demonstration is a prototype pilot pitch, not an official group product.

## Licences

Project code: MIT. Qwen models: Apache 2.0. llama.cpp: MIT. Python portable runtime: PSF licence. pypdf: BSD 3-Clause. The university owns the syllabus; it is public source material, not relicensed by this project. Keep model/runtime binaries and the downloaded PDF out of Git history. Source links and third-party notices are in `THIRD_PARTY_NOTICES.md`.
