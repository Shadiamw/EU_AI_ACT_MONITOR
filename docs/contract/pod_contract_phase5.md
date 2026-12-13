The other team agreed rows Δ1 to Δ11 and A1 to A7 on 22 November 2026. Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. Instructor sign-off of the Change rows is not sought, because the contract is an agreement between the two teams.

# Pod contract, Phase 5 (consolidated)

## Status as of 11 December 2026

One row per item, each with its source in the repository.

| Item | Status | Source in the repository |
| --- | --- | --- |
| Row Δ1 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ1 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ2 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ2 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ3 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ3 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ4 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ4 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ5 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ5 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ6 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ6 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ7 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ7 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ8 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ8 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ9 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ9 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ10 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ10 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row Δ11 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row Δ11 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row A1 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row A1 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row A2 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row A2 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row A3 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row A3 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row A4 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row A4 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row A5 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row A5 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row A6 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row A6 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row A7 | Agreed by the other team on 22 November 2026 | Section 2 of this file; row A7 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/agreement.md` |
| Row A8 | Proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. Merged into phase6-integration on 9 December 2026 and into main on 11 December 2026 (pull request 22); live on a deployment from its first redeploy of main after that merge. A deployment built before that merge, such as the one logged by Chain head run 18, appends nothing on a report read. | Section 3 of this file; row A8 of `docs/contract/phase5/delta.md`; `docs/contract/phase5/a8_request.md` |
| Q-4 | Position assumed by us, not agreed by the other team | Section 4 of this file; `docs/contract/phase5/a8_request.md`; section A5 of `docs/assurance_case.md` |
| Q-5 | Position assumed by us, not agreed by the other team | Section 4 of this file; `docs/contract/phase5/a8_request.md` |
| M6 | Performed by a named member of our team, not the other team | The M6 row of `docs/manual_checks_phase5.md`; section 17.4 of `README.md` |
| Instructor sign-off | Not sought, because the contract is an agreement between the two teams | The first line of this file; the status of `docs/contract/phase5/delta.md` |
| Pod interface routes | Additive routes (`GET /v1/meta`, `GET /v1/me`, `GET /v1/test/clock` and the `/system/v1` prefix), not in any agreed row, to be named in the redeploy notice | `docs/phase6/pod_interface_decisions.md` |

## About this file

This is the export of the agreed contract that our request of 22 November 2026 promised ("we
will record the date and export the agreed contract"). **Agreement date: 22 November 2026**,
for rows Δ1 to Δ11 and A1 to A7 ([agreement](phase5/agreement.md)). Row A8 is listed
separately in section 3 as proposed.

**The base contract.** `Contracts Schemas.docx`, "Cross Team Interface Contract that must be
obeyed", from the project shared folder, read on 7 December 2026. Section 1 holds its endpoint
text and its data schema with the three examples. The Report object is defined by
[report.schema.json](phase5/report.schema.json) (row Δ1). Where section 1 of this file
and `Contracts Schemas.docx` differ, `Contracts Schemas.docx` wins, and the difference is recorded
in `docs/phase6/part4_decisions.md`. The agreed rows of section 2 amend the base contract.

## 1. Base contract (`Contracts Schemas.docx`)

### 1.1 Endpoints

The endpoint text of `Contracts Schemas.docx`. It matches `pod_spec.txt`, the repository's copy,
word for word; the block below is `pod_spec.txt`, unchanged.

```text
POST /v1/metrics — ingest a metric sample

Purpose / REQs: REQ-01, REQ-03
Auth: system key matching system_id
Request: { system_id, metric_name, metric_type: "performance"|"drift", value, timestamp }
Success: 201 with the stored sample; if value breaches the configured threshold, response also includes { "flagged_event_id": "<uuid>" }
Errors: 400 malformed body, 401 bad/missing key, 403 key's system_id doesn't match body
State change: may create a new event in FLAGGED state

GET /v1/events — list events (drives REQ-02 gap detection too, since gaps appear here with no ingest call)

Purpose / REQs: REQ-02, REQ-03
Auth: any authenticated role
Request: query params system_id, state, type (threshold_breach|monitoring_gap), since
Success: 200, paginated array of Event summaries
Errors: 401

GET /v1/events/{event_id} — event detail

Purpose / REQs: REQ-03, REQ-07, REQ-09, REQ-10, REQ-15
Success: 200, full Event object (see 5.2) including detected_at, deadline_utc if assigned, harm-field confirmation status, and revision history
Errors: 404 unknown id
Side effect: this GET is itself logged per REQ-14 (viewer identity + timestamp)

POST /v1/events/{event_id}/disposition — reviewer records or revises severity

Purpose / REQs: REQ-07, REQ-08a, REQ-08b, REQ-09, REQ-10, REQ-13
Auth: reviewer role required
Request: { tier: "DEATH"|"CRITICAL_INFRASTRUCTURE_OR_WIDESPREAD"|"OTHER_SERIOUS"|"NOT_SERIOUS", rationale, harm_fields: {...} } — rationale required iff tier == NOT_SERIOUS; all four harm fields must be CONFIRMED or NOT_APPLICABLE
Success: 200, updated Event with computed deadline_utc (absent for NOT_SERIOUS)
Errors: 400 missing rationale on NOT_SERIOUS, 403 non-reviewer, 404 unknown event, 409 harm fields not all confirmed, 409 attempted deadline extension without logged rationale (REQ-10)
State change: FLAGGED/UNDER_REVIEW → DISPOSITIONED (serious tiers) or CLOSED (NOT_SERIOUS); repeat calls append a revision (REQ-09) rather than overwrite

GET /v1/events/{event_id}/report — assembled submission-ready report

Purpose / REQs: REQ-08a, REQ-12
Success: 200, Report object
Errors: 409 if no disposition recorded yet (enforces REQ-08a), 404 unknown event

GET /v1/events/{event_id}/audit — access/change log for one event

Purpose / REQs: REQ-14
Success: 200, array of { actor_id, action, timestamp }

GET /v1/ledger/export and GET /v1/ledger/verify — independent chain verification

Purpose / REQs: REQ-06
export: 200, raw ledger entries + hashes for the other team to reverify offline
verify: 200, { valid: bool, entries_checked, first_mismatch: null|<entry_id> } — runs the same check server-side
Supports the Q4.3 plan (CI logs + signed chain report + external rerun)

POST /v1/webhooks — register a URL for notification delivery

Purpose / REQs: REQ-04, REQ-11 (lets the other team observe notification timing without access to internals)
Request: { url, event_types: ["flag_notification","reminder"] }
Success: 201, { webhook_id }
Errors: 422 if url doesn't respond 2xx on a verification ping

POST /v1/test/clock/advance (test environment only — 404 in production)

Purpose: makes REQ-05, REQ-10, REQ-11 testable without real wall-clock waits
Request: { seconds: <int> }
Success: 200, { simulated_time }

POST /v1/test/reset (test environment only)

Purpose: clean state between test runs
Success: 204, all events/metrics cleared, baseline fixtures reseeded
```

### 1.2 Data schema and examples

The rest of `Contracts Schemas.docx`, one paragraph of the document per line, words unchanged.
Its Event object gives `event_id — string (uuid)`; the first open point, agreed on 22 November
2026, makes ids opaque strings, as the examples already show (`evt-7f3a`).

```text
Data Schema that must be obeyed:
EVENT OBJECT
Field | Type | Notes event_id — string (uuid) system_id — string
type — "threshold_breach" or "monitoring_gap" metric_name — string or null (null for monitoring_gap) observed_value — number or null
threshold_value — number or null detected_at — string, ISO-8601 UTC
state — "FLAGGED" | "UNDER_REVIEW" | "DISPOSITIONED" | "CLOSED"
disposition — object or null: { tier, rationale, reviewer_id, assigned_at } deadline_utc — string or null
revisions — array of { prior_tier, new_tier, reviewer_id, revised_at } harm_fields — object with four HarmField entries (see below): health_safety_harm
critical_infrastructure_disruption fundamental_rights_infringement property_environmental_damage
HARM FIELD OBJECT (one of the four above)
status — "PREFILLED_PENDING_CONFIRMATION" | "CONFIRMED" | "NOT_APPLICABLE"
evidence — string or null
confirmed_by — string or null (reviewer id) confirmed_at — string or null (ISO-8601 UTC)
EXAMPLE 1 — Valid request/response: POST /v1/metrics (supports AC-03) Request:
{
"system_id": "sys-42",
"metric_name": "accuracy_drift", "metric_type": "drift",
"value": 0.34,
"timestamp": "2026-09-27T10:05:00Z"
}
Response (201 Created):
{
"sample_id": "smp-991", "flagged_event_id": "evt-7f3a"
}
EXAMPLE 2 — Valid response: GET /v1/events/evt-7f3a
{
"event_id": "evt-7f3a",
"system_id": "sys-42", "type": "threshold_breach",
"metric_name": "accuracy_drift", "observed_value": 0.34,
"threshold_value": 0.30,
"detected_at": "2026-09-27T10:05:00Z", "state": "DISPOSITIONED",
"disposition": {
"tier": "OTHER_SERIOUS",
"rationale": null, "reviewer_id": "rev-1",
"assigned_at": "2026-09-27T10:12:00Z"
},
"deadline_utc": "2026-10-12T10:12:00Z", "revisions": [],
"harm_fields": { "health_safety_harm": {
"status": "NOT_APPLICABLE", "evidence": null,
"confirmed_by": "rev-1", "confirmed_at": "2026-09-27T10:12:00Z"
},
"critical_infrastructure_disruption": {
"status": "CONFIRMED", "evidence": "drift affected routing outputs", "confirmed_by": "rev-1", "confirmed_at": "2026-09-27T10:12:00Z"
},
"fundamental_rights_infringement": {
"status": "NOT_APPLICABLE", "evidence": null,
"confirmed_by": "rev-1", "confirmed_at": "2026-09-27T10:12:00Z"
},
"property_environmental_damage": {
"status": "NOT_APPLICABLE", "evidence": null,
"confirmed_by": "rev-1", "confirmed_at": "2026-09-27T10:12:00Z"
}
}
}
EXAMPLE 3 — Invalid request/error: POST /v1/events/evt-7f3a/disposition (supports AC-09 boundary case)
Request (rationale omitted while tier = NOT_SERIOUS):
{
"tier": "NOT_SERIOUS",
"harm_fields": { "...all four set to NOT_APPLICABLE..." }
}
Response (400 Bad Request):
{
"error_code": "RATIONALE_REQUIRED",
"message": "rationale is required when tier is NOT_SERIOUS"
}
```

## 2. Agreed changes (22 November 2026): Δ1 to Δ11 and A1 to A7

Kinds: "Change" alters text already in the base contract; "Additive" is new. Instructor
sign-off of the Change rows is not sought, because the contract is an agreement between the two
teams. The three open points
of the request were agreed with the rows: opaque string ids, bare arrays for the new list
endpoints, and viewers keeping access to `POST /v1/webhooks` and the test endpoints.

| # | Kind | Item | Agreed text | As built |
| --- | --- | --- | --- | --- |
| Δ1 | Change | Define the Report object | The shape of [`report.schema.json`](phase5/report.schema.json) (Draft 2020-12), including `report_kind` (`SERIOUS_INCIDENT` or `NOT_SERIOUS_CLOSURE`, D2) and `schema_version` `pod-h-report-1` | `app/reports.py`; `test_ac13_report_matches_the_schema` |
| Δ2 | Change | `GET /v1/events/{event_id}/report` | Auth: reviewer role required. Query `format=json\|pdf`. Success: 200 Report object (JSON), or the PDF of the same report (`application/pdf`); the bytes are those stored at assembly, with headers `ETag`, `X-Report-Id`, `X-Report-Version`, `X-Report-Sha256`. Errors: 400 MALFORMED_QUERY, 401, 403 non-reviewer, 404 unknown event, 409 NO_DISPOSITION, 410 RECORD_ERASED. Side effect: the first request after a disposition or revision assembles and stores a new report version. | `app/api/report_routes.py` |
| Δ3 | Additive | `POST /v1/events/{event_id}/report/submission` | Reviewer only. Body `{report_id, json_sha256, report_type, expected_next_report_date?, authority_reference?}`; `report_type` one of "Initial", "Follow up", "Combined initial and final", "Final (Reportable incident)". 201 `{submission_id, report_id, event_id, submitted_by, submitted_at, submission_kind (INITIAL\|FOLLOW_UP), report_type, expected_next_report_date, authority_reference}`. Records a manual submission; sends nothing. Errors: 400 MALFORMED_BODY, 401, 403, 404, 409 NOT_SUBMITTABLE, REPORT_NOT_CURRENT, REPORT_HASH_MISMATCH, REPORT_ALREADY_SUBMITTED, 410 RECORD_ERASED | `app/reports.py` (`submit`) |
| Δ4 | Additive | `GET /v1/events/{event_id}/reports`, `GET /v1/reports/{report_id}` | The first: reviewer or viewer, a bare array of report versions with `status` ASSEMBLED, SUBMITTED, SUPERSEDED or SUBMITTED_SUPERSEDED. The second: reviewer only, one stored report version (410 after erasure) | `app/api/report_routes.py` |
| Δ5 | Additive | `GET /v1/ledger/verifications`, `POST /v1/ledger/verifications` | GET (reviewer or viewer): the verification runs, newest first, as a bare array. POST (reviewer): run one now, 201 with the run (`trigger` MANUAL) | `app/api/ops_routes.py` |
| Δ6 | Additive | `POST /v1/events/{event_id}/erasure` | Reviewer only, empty body or `{}`. 200 `{event_id, erased_at, erased_fields}`; 400 MALFORMED_BODY; 404; 409 RETENTION_NOT_EXPIRED before `retain_until`; 409 ALREADY_ERASED | `app/api/erasure_routes.py` |
| Δ7 | Additive | Error codes | `RECORD_ERASED` (410), `NOT_SUBMITTABLE`, `REPORT_NOT_CURRENT`, `REPORT_HASH_MISMATCH`, `REPORT_ALREADY_SUBMITTED`, `RETENTION_NOT_EXPIRED`, `ALREADY_ERASED` (409), `MALFORMED_QUERY` (400); bodies `{error_code, message}` as every existing error | |
| Δ8 | Additive | `WEBHOOK_REGISTERED` payload | `url` becomes `url_sha256` (lowercase hex SHA-256 of the UTF-8 URL), observable in the export (D16) | `test_webhook_registered_carries_url_sha256_not_url` |
| Δ9 | Change | `POST /v1/test/clock/advance` errors | "400 if seconds is negative, not an integer, or would move the simulated time to or past 9999-07-01T00:00:00Z" | `test_clock_advance_into_the_last_half_of_9999_is_400` |
| Δ10 | Additive (internal) | `GET /v1/ops/dashboard` | Reviewer or viewer; the operations dashboard (spec 7.2). Proposed **not** to enter the shared contract | `app/ops.py` |
| Δ11 | Additive | `tools/verify_ledger.py --anchor` | Compares the export with a stored chain head; output unchanged without the option | `test_verifier_output_without_anchor_is_unchanged` |
| A1 | Additive | `GET /healthz` fields | The body adds `version` (`APP_VERSION`, null when unset), `last_verification` (`{finished_at, valid, head_check}` of the latest verification run of any trigger, or null), `last_verification_age_seconds` (whole wall-clock seconds, or null) and `reset_count` (0 before the first reset). The 503 body for an unreachable database carries the same keys: `version` from the environment and the other three null (decision 306). Ledger integrity never makes `/healthz` 503 (spec 6.5) | `app/api/health_routes.py`; `test_healthz_reports_the_app_version`, `test_healthz_is_503_with_the_body_when_the_database_fails` |
| A2 | Change | `POST /v1/metrics` errors | 400 `MALFORMED_BODY` for a sample whose `timestamp` is at or after `9999-07-01T00:00:00Z` (spec 5.4, D10; Δ9 covers only the clock advance) | `app/ingestion.py`; `test_a_sample_dated_after_9999_07_01_is_400` |
| A3 | Change | `DISPOSITION_RECORDED` and `DISPOSITION_REVISED` payloads | `rationale` is the sealed string (`pd1:` followed by the sealed value), not the text, in `GET /v1/ledger/export` (the audit view carries no payloads); a null rationale stays null (decision 279) | `app/dispositions.py`; `tests/records/test_personal_data.py` |
| A4 | Additive | Ledger entry types | `REPORT_ASSEMBLED`, `REPORT_SUBMITTED` and `RECORD_ERASED` are new `entry_type` values in `GET /v1/ledger/export` and `GET /v1/events/{event_id}/audit` (only `RECORD_ERASED` the error code is in Δ7) | `app/ledger/canonical.py`; `test_all_seventeen_entry_types_are_accepted` |
| A5 | Change | `GET /v1/events/{event_id}` after erasure | Still 200; every `harm_fields.*.evidence` and `disposition.rationale` is null; every other field is unchanged (spec 4.4) | `test_ac18_personal_data_is_unreadable_after_erasure` |
| A6 | Change | `POST /v1/test/reset` | Also empties the Phase 5 tables (`report`, `report_submission`, `record_key`, `ledger_verification_run`, `platform_counter`, keeping `reset_count` + 1). Can return 500 when a detected deadlock or its 2 s lock timeout aborts the truncate three times in a row; each attempt rolls back whole (decision 300). The contract lists only 204 | `app/platform.py`; `test_reset_retries_after_a_detected_deadlock` |
| A7 | Additive | `POST /v1/events/{event_id}/disposition` errors | 409 `ALREADY_ERASED` ("the personal data of this event has been erased") for any disposition on an erased event, after the 400 and 404 checks and before `EVENT_NOT_REVIEWABLE` (decision 287, which assigns it to this document) | `app/dispositions.py`; `test_revision_of_an_erased_event_is_refused_with_and_without_a_rationale` |

## 3. Proposed, not agreed: A8

| # | Kind | Item | Proposed text | As built |
| --- | --- | --- | --- | --- |
| A8 | Change | `GET /v1/events/{event_id}/report` and `GET /v1/reports/{report_id}` | Each successful read appends EVENT_VIEWED for the event and the caller. Proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. | Built by Part 1 Rule 7, commit 566a910, merged into `phase6-integration` on 9 December 2026 through pull request 11, and into main on 11 December 2026 (pull request 22); it is live on a deployment from its first redeploy of main after that merge. A deployment built before that merge, such as the one logged by Chain head run 18, appends nothing on a report read. |

Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. It was requested on 30 November 2026 ([request](phase5/a8_request.md)). The deadline was the end of Wednesday 9 December 2026, Eastern time, and no reply from the other team had been received by 2:12 PM Eastern on 10 December 2026. Rule 7, commit 566a910, was merged into `phase6-integration` on 9 December 2026 through pull request 11, and into main on 11 December 2026 (pull request 22); it is live on a deployment from its first redeploy of main after that merge. A deployment built before that merge, such as the one logged by Chain head run 18, appends nothing on a report read. Nothing in this file says the other team agreed to it.

**Effects on a cross-team tester.** Taken from the code and the tests on `phase6-integration`;
where an effect could not be confirmed from a test, this says so.

- **Ledger entries grow with each successful report read.** Each successful
  `GET /v1/events/{event_id}/report`, in JSON or PDF, and each successful
  `GET /v1/reports/{report_id}` appends one EVENT_VIEWED. The first read after a disposition
  appends REPORT_ASSEMBLED and then EVENT_VIEWED, in one transaction. Code:
  `app/api/report_routes.py`, which calls `audit.record_view`. Tests:
  `test_each_successful_report_read_appends_one_event_viewed`,
  `test_the_first_read_appends_event_viewed_after_report_assembled` and
  `test_a_read_by_id_appends_one_event_viewed_for_its_event` in `tests/reports/test_report_api.py`.
- **The actor recorded.** The entry's `actor_id` is the actor of the key that made the read, its
  subject is the event, for a read by report id the report's event, and its payload is empty.
  Code: `audit.record_view` in `app/audit.py`. The same tests expect the reviewer key's actor,
  `rev-1`, and an empty payload.
- **A VIEWER reading a report.** Both report routes are REVIEWER only, so a VIEWER key gets 403
  and nothing is appended. A VIEWER may list a report's versions with
  `GET /v1/events/{event_id}/reports`, which appends nothing. Tests:
  `test_ac14_the_reviewer_gets_the_report_and_others_are_denied`,
  `test_a_refused_report_read_appends_nothing` and `test_the_report_listing_appends_nothing`.
- **What appends nothing.** Report listings, event lists, the ledger export and refused reads,
  that is 400, 401, 403, 404, 409 and 410, append nothing. Tests:
  `test_the_report_listing_appends_nothing` and `test_a_refused_report_read_appends_nothing` in
  `tests/reports/test_report_api.py`, `test_list_accepts_every_role_and_writes_nothing` in
  `tests/part1/test_events_api.py`, and `test_export_writes_nothing_and_its_rows_verify` in
  `tests/api/test_export_verify.py`.
- **A failed append.** If the view cannot be recorded, the read returns 500 INTERNAL_ERROR and
  stores nothing; on a first read the assembly is rolled back with it. Test:
  `test_the_first_read_appends_event_viewed_after_report_assembled`.
- **Waiting on the ledger lock.** The append takes the ledger's transaction-scoped advisory lock
  and holds it until the read commits (`app/ledger/service.py`), so concurrent reads wait on it.
  `fly.toml` and `docker-compose.yml` set `LOCK_TIMEOUT` to `5s`, and `app/errors.py` turns any
  unexpected error into 500 INTERNAL_ERROR, so a wait over 5 seconds becomes a 500. No test
  drives a lock timeout on a report read: this effect is confirmed from the configuration and the
  code, not from a test.
- **Live from main.** A8 was merged into phase6-integration on 9 December 2026 and into main on
  11 December 2026 (pull request 22); it is live on a deployment from its first redeploy of main
  after that merge. A deployment built before that merge, such as the one logged by Chain head run
  18, appends nothing on a report read. The version that
  Chain head run 18 logged on 9 December 2026, ea9ecb2, does not contain Rule 7: commit 566a910 is
  not in its history, so on that deployment a report read appends nothing.

## 4. Q-4 and Q-5: positions assumed by us, not agreed by the other team

We asked the other team both questions on 30 November 2026 ([request](phase5/a8_request.md)).
There was no reply by 7 December 2026. Both positions below are assumed by us, not agreed by the
other team. They take effect after the end of Wednesday 9 December 2026, Eastern time, if the
other team does not object. Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026 (section 3).

- **Q-4, are event lists and the ledger export views of an event record?** Assumed by us, not
  agreed by the other team: event lists and the ledger export are not views of an event record,
  so they stay unlogged.
- **Q-5, the deadline anchor.** Assumed by us, not agreed by the other team: the deadline keeps
  counting from the reviewer's first disposition, the assignment, and the report shows the
  detection time and the determination time side by side.

## 5. As-built behaviour stated by Pod H (statements, not change requests)

These statements describe what Pod H's deployed service does. They are not agreed rows unless
marked agreed. Items marked proposed need the other team's agreement.

### 5.1 Reset and setup

`POST /v1/test/reset` and `POST /system/test/setup` both empty every data table, including
registered webhooks and the ledger. They then reinstall the seed: the keys, `sys-42` with its
thresholds and its harm context, and a ledger holding only `SEED` at seq 1. The simulated clock
offset returns to 0 and `reset_count` rises by 1. Register webhooks again after every reset or
setup.

### 5.2 Keys and roles

Every route except `/`, `/ui`, `/healthz`, `/livez`, `/v1/meta`, `/pod_spec.txt` and the harness
takes `Authorization: Bearer <key>`; the scheme is case-insensitive. Roles are SYSTEM, REVIEWER
and VIEWER, and there is no admin role. `INGEST_KEY_SYS_42` is SYSTEM (actor and system
`sys-42`), `REVIEWER_KEY` is REVIEWER `rev-1`, `VIEWER_KEY` is VIEWER `viewer-1`, and
`REVIEWER_2_KEY`, when set, is REVIEWER `rev-2`. `POST /v1/metrics` is SYSTEM only.
`GET /v1/events` and `GET /v1/me` accept any role. Disposition, report reads
(`GET /v1/events/{event_id}/report` and `GET /v1/reports/{report_id}`), submission, erasure,
`POST /v1/ledger/verifications` and `GET` and `POST /v1/test/suite` are REVIEWER only. Every other
route is REVIEWER or VIEWER, including event detail, audit, export, verify, the report listing,
webhooks, reset, clock advance and `GET /v1/test/clock`; a SYSTEM key there gets 403
FORBIDDEN_ROLE. Checks run in the order 401, then 403 FORBIDDEN_ROLE, then 400 for the body or
query, then the route's own checks (403 SYSTEM_MISMATCH, 404, 409, 410, 422); outside test mode
the test routes answer 404 before any key check. A refused request writes nothing. Where a
tester's configuration asks for an admin key, use `REVIEWER_KEY` (proposed, not agreed).

### 5.3 Unknown paths and wrong methods (proposed, not agreed)

An unknown path, and a known path called with a method it does not have, both return 404
`{"error_code":"NOT_FOUND","message":"resource not found"}`. The service never returns 405.

### 5.4 Reads that append ledger entries

`GET /v1/events/{event_id}` appends EVENT_VIEWED for the caller; for a REVIEWER on a FLAGGED
threshold_breach event it also moves the event to UNDER_REVIEW and appends REVIEW_STARTED.
`GET /v1/events/{event_id}/audit` appends AUDIT_VIEWED after building its answer, so a view never
lists itself. Successful report reads append EVENT_VIEWED (row A8). Lists, report listings, the
export, verify and refused requests append nothing (Q-4, assumed by us, not agreed). The entry
types are, 17 in all: SEED, EVENT_FLAGGED, GAP_OPENED, GAP_CLOSED, NOTIFICATION_REQUESTED,
NOTIFICATION_DELIVERED, NOTIFICATION_FAILED, WEBHOOK_REGISTERED, EVENT_VIEWED, AUDIT_VIEWED,
REVIEW_STARTED, DISPOSITION_RECORDED, DISPOSITION_REVISED, REMINDER_TRIGGERED, REPORT_ASSEMBLED,
REPORT_SUBMITTED and RECORD_ERASED.

### 5.5 Error body and codes

Every /v1 error body is exactly `{error_code, message}`. The codes, by status:

- 400: MALFORMED_BODY (a body, or a query of `GET /v1/events`, that does not fit),
  MALFORMED_QUERY (`format` on report reads, `limit` on `GET /v1/ledger/verifications`),
  RATIONALE_REQUIRED
- 401: MISSING_OR_INVALID_KEY
- 403: FORBIDDEN_ROLE, SYSTEM_MISMATCH
- 404: NOT_FOUND
- 409: HARM_FIELDS_UNCONFIRMED, EVENT_NOT_REVIEWABLE, DEADLINE_EXTENSION_REQUIRES_RATIONALE,
  NO_DISPOSITION, ALREADY_ERASED, RETENTION_NOT_EXPIRED, NOT_SUBMITTABLE, REPORT_NOT_CURRENT,
  REPORT_HASH_MISMATCH, REPORT_ALREADY_SUBMITTED
- 410: RECORD_ERASED
- 422: WEBHOOK_UNVERIFIED
- 500: INTERNAL_ERROR

The harness answers `{message, source}`. Outside test mode it answers 404 NOT_FOUND in the
`{error_code, message}` form.

### 5.6 Disposition request

In a disposition request, `harm_fields` maps harm-field names to
`{"status": "CONFIRMED"|"NOT_APPLICABLE"|"PREFILLED_PENDING_CONFIRMATION", "evidence": string or null}`.
Any other key, such as `confirmed_by`, gives 400 MALFORMED_BODY. A missing field or a pending
status gives 409 HARM_FIELDS_UNCONFIRMED. A monitoring_gap event gives 409 EVENT_NOT_REVIEWABLE.
Deadlines are 2 (CRITICAL_INFRASTRUCTURE_OR_WIDESPREAD), 10 (DEATH) or 15 (OTHER_SERIOUS)
calendar days from the first disposition's `assigned_at`, as deployed with
`DEADLINE_CALENDAR=calendar_days`. Revisions keep that anchor (Q-5, assumed by us, not agreed). A
serious tier with a longer window than the most recent serious tier needs a rationale; a first
disposition never does.

### 5.7 Ledger export

`GET /v1/ledger/export` returns the whole ledger, unpaginated, in ascending seq. Each entry has
exactly: `seq` (an integer from 1), `entry_type`, `actor_id`, `subject_id` (or null), `payload`
(an object; its values are never floats), `recorded_at` (`YYYY-MM-DDTHH:MM:SS.mmmZ`), `prev_hash`
and `hash`. `hash` is the lowercase hex SHA-256 of the UTF-8 bytes of `prev_hash` followed by the
JSON of `{seq, entry_type, actor_id, subject_id, payload, recorded_at}`, with sorted keys,
separators `,` and `:`, and non-ASCII written as is. The first `prev_hash` is 64 zeros. In
verify, `first_mismatch` is the failing entry's seq as a string, and `entries_checked` includes
it. `tools/verify_ledger.py` is the reference.

### 5.8 Ingest and thresholds

Seeded thresholds for `sys-42`: `accuracy` breaches strictly below 0.70, and `accuracy_drift`
strictly above 0.30. The threshold is matched by `metric_name` (the newest threshold version for
the system). A metric with no threshold gives 201 `{sample_id}` and is never flagged. A repeat of
(system_id, metric_name, timestamp) gives 200 with the original `sample_id` and, when that sample
was flagged or joined a series, its `flagged_event_id`. A breach while the metric's series is open
(its event not CLOSED) gives 201 with that event's id and creates no new event. `detected_at` is
the sample's timestamp. Unknown body fields are ignored.

### 5.9 Notifications

Notifications are JSON POSTs with no signature header. The ping is
`{notification_type:"verification_ping", sent_at}`. A flag (for a breach or a gap) is
`{notification_type:"flag_notification", notification_id, event_id, system_id, type, detected_at, sent_at}`.
A reminder adds `tier`, `assigned_at`, `deadline_utc`, `escalation_pct` and `due_at`, with
`notification_type:"reminder"`, at 50, 80 and 100 % of the window (`ESCALATION_PERCENTAGES`, its
default and the value in `fly.toml`). A 2xx answer within 5 s counts as success; retries follow
after 10, 30, 60, 120 and 300 s on the service clock, and the sixth failure stops. Delivery is at
least once, so deduplicate by `notification_id`. A notification goes only to webhooks registered
with a matching type before it is routed. Outside test mode a URL that is not https, or whose
host is or resolves to a non-public address, is refused with 400 MALFORMED_BODY.

### 5.10 Time and clock

Times are ISO-8601 UTC ending in Z. Fractions appear only when non-zero, with 1 to 6 digits;
ledger `recorded_at` always has 3. In test mode the times of events, samples, dispositions,
deadlines, reports, ledger entries and notifications follow the simulated clock; verification
run times, the ages in `/healthz` and harness sessions use the wall clock.
`POST /v1/test/clock/advance` opens due gaps, fires due reminders and runs one delivery pass
before it answers. A gap opens for `sys-42` once 900 s (3 × 300 s) pass without a sample, at the
next sweep or clock advance.

### 5.11 Lock wait

Every request that appends a ledger entry, including event detail, audit and report reads, waits
for the append lock. A wait over `LOCK_TIMEOUT` (5 s in `fly.toml` and `docker-compose.yml`)
returns 500 INTERNAL_ERROR and writes nothing. Export and verify take no lock.

### 5.12 Event list

`GET /v1/events` returns a bare array of
`{event_id, system_id, type, metric_name, detected_at, state}`, newest `detected_at` first, ties
broken by `event_id`. `limit` defaults to 50, and values above 200 are treated as 200. `offset`
defaults to 0. A negative or non-integer limit or offset, an unknown state or type, or a `since`
without UTC gives 400 MALFORMED_BODY. `since` is inclusive. There is no total count.

### 5.13 Retention

`retain_until` is the later of `detected_at` plus six calendar months and `detected_at` plus 183
days. It is not in the Event object. A back-dated sample can therefore be erased at once. Erasure
does not change the event's state.

### 5.14 Row A9, additive routes stated by Pod H, not agreed

`GET /v1/meta` (no key) returns
`{interface_version: "1.0.0-draft", phases: [3,4,5], test_routes: true only in test mode, build: APP_VERSION or "unknown"}`.
`interface_version` and `phases` are fixed in the code and were not updated for Phase 6; the
build is identified by `build`. `GET /v1/me` (any role) returns
`{actor_id, role: "system"|"reviewer"|"viewer", system_id or null}`, and 401 without a valid key.
`GET /v1/test/clock` (REVIEWER or VIEWER, test mode only) returns
`{simulated_time, offset_seconds}`. A path that is `/system/v1`, or starts with `/system/v1/`,
`/system/healthz` or `/system/livez`, is answered as the same path without `/system`, with the
same keys and checks, for every method.

### 5.15 Stated deviation: no signed chain report

No signed chain report is produced. The Chain head workflow stores chain heads unsigned, in
`heads.jsonl` on the `chain-heads` branch; the external rerun is `GET /v1/ledger/export` with
`tools/verify_ledger.py`.
