# M1 result: AC-02 real delivery

Performed by an AI agent, 2026-12-13, against the deployed service, version 83071fc. Receiver:
our own `tools/webhook_sink.py` behind a Cloudflare quick tunnel (public URL, channel redacted).

- Registered the receiver for `flag_notification` (201). The receiver then held one
  `verification_ping`, which is the service checking the URL, not a gap notification.
- Posted one valid `sys-42` sample (201).
- Advanced the clock 600 s (2 intervals): no `monitoring_gap` event, and the receiver still held
  only the ping. See `m1-two-intervals.json`.
- Advanced 300 s more (3 intervals): one FLAGGED `monitoring_gap` event and one
  `flag_notification` of type `monitoring_gap`, `sent_at` 0.7 s after `detected_at`, far inside
  15 minutes. See `m1-three-intervals.json` and `m1-receiver.json`.

Result: **pass**. Not done: the console screenshot `m1-console.png` (the agent cannot open a
browser); a person adds it if wanted.
