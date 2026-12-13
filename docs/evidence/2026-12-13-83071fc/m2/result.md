# M2 result

## AC-09 half: pass

Performed by an AI agent (Claude in the Chrome side panel) in the deployed console, 2026-12-13,
version 83071fc, with the preset test keys. The two breach events were created by another AI agent
(the Part 3 agent) by metric posts. See `m2-notes.md`, `performed-by-browser.md` and
`m2-ac09.png`.

- The Tier control offers exactly four options with their day counts (10-day, 2-day, 15-day, and
  "not a serious incident, rationale required, no deadline"). The screenshot shows the control
  expanded; the long labels are clipped by the control's width.
- NOT_SERIOUS with a blank rationale is refused on screen: HTTP 400 RATIONALE_REQUIRED.
- With a rationale the drift event `evt-0e52eae4b94247ceada44d86de72cbae` is CLOSED,
  NOT_SERIOUS, `deadline_utc` null.

Caveats, as the notes record them: the refusal image was taken on the earlier gap event, not on
the drift event, and no image of the drift event's refusal exists. The same refusal is recorded
by API on a dispositionable event in `api-half.md` and `m2-ac09-api.json`. The first submit with a
rationale on the drift event was refused 409 HARM_FIELDS_UNCONFIRMED until the four harm fields
were set.

## Panels half: pass, with one limit

Report and submission worked in the console (report `rpt-fa669aec650e4eb78c6ec268f39fec04`
v1, INITIAL submission by rev-1, `m2-report.png`), and the PDF was opened by the Part 3 agent and
matches the event (4 pages). Dashboard, verification history and a manual run each showed a
result (`m2-health.png`).

Refresh behaviour, measured by the browser agent from the page's own timing (`m2-notes.md`):
requests about every 30 s while the panel was visible; none after the panel was scrolled away
(107 s to 172 s); and none while the tab was hidden (hidden at 281 s, visible at 365 s, 84 s,
with requests only at 277 s and 365 s). The requester switched the tabs.

Limit: the stop after a failed call was not observed live. It is covered only by a source-level
test, `tests/platform5/test_console_phase5.py::test_the_health_view_polls_the_dashboard_every_30_seconds`,
which asserts that a failed or unreachable poll calls `stopHealthPoll()`. The hidden period was 84 s,
not the 90 s the instructions asked for; it spans two poll intervals and showed no request.
