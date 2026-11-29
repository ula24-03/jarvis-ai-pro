# Architecture and API

`main.py` is the CLI entry point. `jarvis/server.py` implements local HTTP routes, deterministic commands, SQLite persistence, model streaming and optional process management. `jarvis/static/` holds the independent HTML, CSS and JavaScript frontend. All inference requests go to the local OpenAI-compatible llama.cpp endpoint on port 8080. UI requests use port 8090.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Model readiness and project version |
| GET | `/api/history` | Recent conversation messages |
| GET | `/api/notes` | Notes |
| GET | `/api/stats` | Device resource snapshot |
| POST | `/api/chat` | JSON message and mode; NDJSON response stream |
| POST | `/api/calc` | Bounded arithmetic expression |
| POST | `/api/note` | Store note |
| POST | `/api/note/delete` | Delete note by integer ID |
| POST | `/api/clear` | Delete history and cache (not notes) |
| POST | `/api/battery` | Optional battery reading |

Chat request: `{"message":"Salom","mode":"fast"}`. Supported modes: `fast`, `detail`, `command`, `cache`, `code`, `document`, `cloud`. Stream emits text fragments followed by a completion object containing `done`, `source`, `first_ms`, `elapsed_ms` and optional token throughput. Errors after stream initiation are encoded as an error object.

Security boundaries: fixed static asset routes, host/origin checks, bounded JSON and arithmetic inputs, allowlisted navigation, no arbitrary shell command execution, loopback bind. This is a single-user prototype, not a hardened public server. Cache entries are exact-question matches and exclude personalization context.

## v4 optional features

`jarvis/features.py` handles bounded document extraction, explicit Wikipedia HTTPS lookup and operator-configured remote streaming. Cloud receives a single explicitly approved prompt; document and cloud responses are not persisted. No model-generated code or shell commands are executed.

## v5 endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/models` | Model name and local inventory (no paths) |
| POST | `/api/benchmark` | Fixed local-only test, no history; empty JSON object |

The benchmark uses the same single-request lock as chat; it returns 409 when busy and 503 when inference is unavailable. Throughput is null if the engine does not report it. The editor is browser-side and uses text nodes to render highlights. The public Pages site is separate from the loopback API.
