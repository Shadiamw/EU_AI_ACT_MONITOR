Performed by an AI agent (Claude), not by a person. Date (UTC): 2026-12-13.
Service version reported by /healthz: 83071fc.
Commands: python tools/demo_phase5.py --path S, then GET /v1/events/{id}/report (JSON, and
format=pdf), GET /v1/ledger/export and GET /v1/events/{id}; python tools/demo_phase5.py --path N,
then the closure report as JSON and PDF; python tools/verify_ledger.py on path-s-export.json;
a Python script reading the saved files; POST /v1/test/reset at the end. The receiver was
tools/webhook_sink.py behind a Cloudflare quick tunnel. No key is written in this folder.
