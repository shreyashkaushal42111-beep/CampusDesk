# Third-party components and public sources

The MIT licence for this project's application code does not relicense third-party software, model weights or source documents.

| Component | Use | Licence / original source |
|---|---|---|
| Qwen2.5-1.5B-Instruct-GGUF | Selected local language model, Q4_K_M | Apache 2.0. https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF |
| Qwen2.5-0.5B-Instruct-GGUF | Controlled baseline measurement | Apache 2.0. https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF |
| llama.cpp b7760 | Windows CPU inference server | MIT. https://github.com/ggml-org/llama.cpp/blob/b7760/LICENSE |
| Python 3.12.10 embeddable runtime | Portable Windows execution | Python Software Foundation licence. The original `LICENSE.txt` is retained in `runtime/python/`. https://www.python.org/downloads/release/python-31210/ |
| pypdf 6.21.4 | PDF text extraction | BSD 3-Clause. https://github.com/py-pdf/pypdf/blob/main/LICENSE |
| Anna University AI & Data Science revised Regulations 2021 syllabus | Public reference document for this prototype | Original university ownership. https://cac.annauniv.edu/aidetails/afug_2021_fu/Revised/IandC/B.Tech.AIDS--.pdf |
| Institutional websites in the university evidence sheet | Public prospect research | Original institutional ownership. Links and check dates accompany the observations. |

The video uses original layouts, actual interface captures and Windows system speech. It contains no background music, stock footage or third-party recording. FFmpeg was used for export. ReportLab and spreadsheet authoring tools were used to prepare the report and workbooks; they are not runtime dependencies of the assistant.

Exact downloaded model, PDF and runtime hashes and model revisions are recorded in `asset_manifest.json`. Source-only GitHub uploads should exclude downloaded model/runtime binaries and the PDF. The portable review package includes the selected model and required local runtime with original licence notices.
