# Base44 Dev Environment

## Project
Pure-Python (stdlib only) rule-based validator for aircraft maintenance task
cards. No external dependencies, no web framework in the original code.

## Running
`docker compose -f docker-compose.base44.yml up -d` — serves a webpage on
host port 3000 via `web_server.py` (a stdlib `http.server` wrapper around the
existing `validator.py` logic). No image rebuild needed for code edits.

## Live reload
`web_server.py` re-imports `validator` / `sample_documents` / `ata_reference`
on every request, so edits to those files appear on browser refresh — no
service restart required.

## Original CLI
The project's original entrypoint is `python3 run_report.py` (prints a text
report to stdout). `web_server.py` is an added thin web layer; the validator
logic in `validator.py` is unchanged.

## Verification
- `curl -sf -H "Host: external-preview.example.com" http://localhost:3000/`
  must return the HTML report.
- No external secrets required.
