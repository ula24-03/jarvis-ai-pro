# JARVIS AI PRO

<img src="jarvis/static/logo.svg" width="96" alt="JARVIS AI PRO logo">

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Platform](https://img.shields.io/badge/Platform-Termux%20%7C%20Linux-17212B) ![License](https://img.shields.io/badge/License-MIT-25634A)

A local-first, text-only AI assistant for Android (Termux) and Linux. It combines a llama.cpp-compatible inference server with a lightweight, responsive web interface, SQLite memory and a deterministic command layer. No cloud API key is required for local use. Optional remote inference is opt-in.

**Release 5.0.0** · [Project website source](site/) · [O‘zbekcha qo‘llanma](docs/README.uz.md) · [Architecture](docs/architecture.md) · [Changelog](CHANGELOG.md)

## Features

- Stream model responses into a mobile-friendly browser interface.
- Answer supported greetings, time/date queries and arithmetic locally, without inference.
- Open allowlisted Google, YouTube and Maps links after user interaction.
- Store conversation history, personal notes and optional exact-question cache in SQLite.
- Display device memory, CPU core count, disk space and available battery information.
- Measure response latency and show generation throughput when supplied by the inference server.
- Reuse an existing inference server or start a local GGUF model on demand.

## Quick start

Requirements: Python 3.10+, a compatible `llama-server` executable, and a compatible GGUF chat model. No third-party Python packages are needed. On Termux, install Python and Git if necessary (`pkg install python git`). Install `llama-cpp` from your package repository if available, or follow the [official llama.cpp instructions](https://github.com/ggml-org/llama.cpp).

From the repository root, with your own model already available:

```sh
python main.py --start --model /path/to/model.gguf --threads 4
```

Open **http://127.0.0.1:8090** in your browser. If llama.cpp is already running on port 8080, `python main.py` is sufficient. To stop the interface, press Ctrl+C. It stops only an inference process it started itself.

You can use a Qwen2.5-1.5B-Instruct GGUF model, for example from the [official Qwen model repository](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF). Model weights are not bundled; check the model's separate license before redistribution.

## Hybrid workspace (v4)

- **Code mode:** local AI explanations and code review; generated code is never executed.
- **Document lab:** PDF text extraction using `pdftotext` (`pkg install poppler` on Termux); UTF-8 text and source files are supported without extra dependencies. Limit: 3 MiB, first 12 PDF pages, 12,000 extracted characters. Choose/edit an excerpt of up to 1,800 characters for local AI analysis. No OCR; no document persistence on disk beyond a temporary PDF file.
- **Web lookup:** explicit Uzbek or English Wikipedia search, with source links. Internet required. Not a general web crawler; only the typed query is sent.
- **Local model selection:** choose any compatible GGUF at startup using `--model /path/model.gguf`; `--list-models` lists files in this repository's models directory. If a local server is already running, JARVIS reuses it; stop that server before switching models. No simultaneous local models.
- **Optional cloud:** configure `JARVIS_CLOUD_URL` (full HTTPS OpenAI-compatible chat completions URL), `JARVIS_CLOUD_MODEL` and `JARVIS_CLOUD_KEY` in your shell environment. Cloud mode is disabled by default and asks for consent for each request. Only the current prompt is sent, not history or notes. Provider availability, age eligibility, terms and costs apply. No key is included. Cloud and document responses are not saved in SQLite.

To set a key without putting it in your shell history: `read -rs JARVIS_CLOUD_KEY; export JARVIS_CLOUD_KEY`. Do not commit credentials. The app never automatically falls back to cloud.

## Professional workspace (v5)

- Refined chat layout, accessible mobile navigation, and original SVG branding.
- Code editor with lightweight keyword/string/number highlighting, text export, and opt-in local AI code review of the first 850 characters. Highlighting is heuristic; it is not a full language parser. No code is executed.
- Model inventory (names and sizes in `models/`) with startup selection. An existing external llama.cpp server is reused and may need to be stopped before changing models. The model path is not exposed by the inventory endpoint.
- Synthetic benchmark measures first text latency, total elapsed time, and server-reported generation throughput where available. It does not read or save personal history. It is not a claim about performance on arbitrary questions.
- Static project website and scripted demo in `site/`. This site never connects to the local AI or private data. The preview is illustrative, not a device screenshot. [GitHub Pages deployment instructions](docs/deployment.md).
- Linux Docker image for the Python workspace; use a separately running local llama.cpp server and host networking. Docker is not required for Android. See [deployment instructions](docs/deployment.md).

## Architecture

```mermaid
flowchart LR
    UI[Browser UI :8090] --> API[Python HTTP API]
    API --> Router[Local command router]
    Router --> Local[Calculator / commands / cache]
    Router --> AI[llama.cpp :8080]
    AI --> Model[GGUF model]
    API --> DB[(SQLite memory)]
```

## Run tests

```sh
python -m unittest discover -v
python -m compileall -q jarvis main.py
```

Optional frontend syntax check: `node --check jarvis/static/app.js`. CI runs these checks on GitHub Actions. Tests use temporary databases and mocked inference responses; no model download is required.

## Privacy and limitations

Both services are designed to listen on loopback only. Do not expose the ports publicly. There is no account system, encryption at rest or multi-user isolation. Local applications with access to the service may access its data. SQLite history and model files are excluded from Git. The model may misunderstand Uzbek or produce incorrect information. Millisecond responses apply only to lightweight local operations, not arbitrary fresh model generation. Inference speed depends on hardware, context and model settings. External links require internet and user interaction. Battery information is optional and depends on Termux:API availability. Voice features are intentionally not included. External Wikipedia and cloud requests only occur in their explicit modes. Cloud provider privacy policies apply.

## Portfolio integration

Project card text: **JARVIS AI PRO — local-first AI workspace for Termux and Linux.** Link to the [repository](https://github.com/ula24-03/jarvis-ai-pro) and the [releases](https://github.com/ula24-03/jarvis-ai-pro/releases). After Pages deployment succeeds, add the live project website URL to your portfolio. A separate personal portfolio is not automatically modified.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before proposing changes. For security issues, see [SECURITY.md](SECURITY.md).

## License

Project source: MIT. Third-party software and models retain their own licenses. JARVIS AI PRO is an independent community project, not affiliated with Marvel, Qwen or OpenAI.

## Review a selected passage

Select text in the code editor or document lab before choosing a review action. The chat draft contains up to 850 code characters or 1,800 document characters from the selection. An empty selection starts at the beginning. Review and send the prepared prompt in the chat tab. Run `sh scripts/check.sh` to exercise the Python service and excerpt handling.
