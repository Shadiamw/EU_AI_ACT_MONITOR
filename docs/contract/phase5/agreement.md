# Phase 5 contract: agreement record

What was agreed with the other team, when, and by whom. The two texts below are quoted exactly
as the user supplied them on 30 November 2026. They are not shortened, added to or reworded.
Line breaks inside a paragraph follow the document the user supplied, not the original e-mail.

## What this records

- **Agreed:** the other team agreed to the delta rows **Δ1 to Δ11** and **A1 to A7**, including
  the three open points (opaque string ids, bare arrays for the new list endpoints, and viewers
  keeping access to `POST /v1/webhooks` and the test endpoints).
- **By whom and when:** the reply came from **Aryan Dhillon** on **Sunday 22 November 2026 at
  3:53 PM Eastern time**, addressed to Aayush Singh, Bhanu Adaveni, Arvind Rajagopalan, Arnav
  Thareja and three others.
- **Our reply:** our team replied at **3:55 PM Eastern time the same day**. The text of that
  reply was **not supplied**.
- **Our request:** the sender, sending time and subject line of the request that the reply
  answered were **not supplied**.
- **Row A8 is not covered.** Decision D3 of the Final Cycle Implementation Specification adds
  row A8 after this agreement. The 22 November agreement does not cover it. Row A8 was requested
  on 30 November 2026 ([a8_request.md](a8_request.md)) and is proposed, not agreed.
- **The other team asked for `report.schema.json`.** It is at
  [report.schema.json](report.schema.json). Whether and when it was sent is not recorded here.
- **Instructor sign-off.** Instructor sign-off of the Change rows is not sought, because the
  contract is an agreement between the two teams. Our request of 22 November, quoted below, said
  the sign-off would be requested; on 7 December 2026 the team decided not to seek it.
- **Not recorded here:** the other team's answers to Q-4 and Q-5.

## The other team's reply

From Aryan Dhillon, Sunday 22 November 2026, 3:53 PM Eastern time, to Aayush Singh, Bhanu
Adaveni, Arvind Rajagopalan, Arnav Thareja and three others.

> Hi Aayush,
>
> Thanks for putting this together. We agree with the proposed changes in Δ1–Δ11 and A1–A7, including the three open points.
>
> We're updating our implementation to match the proposed contract as well. Could you also share report.schema.json?
>
> Thanks,
> Aryan

## Our request, which the reply answered

Sender, sending time and subject line: not supplied.

> In Phase 5 we added report, submission, erasure and ledger-verification endpoints and changed a few behaviours of existing ones. The shared contract needs both teams' agreement before these count as part of it, so I'm asking you to confirm the list below.
>
> The full table is attached (delta.md; rows are numbered Δ1 to Δ11 and A1 to A7).
>
> Everything is implemented and tested in our repository (Shadiamw/EU_AI_ACT_MONITOR, branch phase5-integration, going to main with our Phase 5 merge).
>
> New endpoints and errors (additive; existing clients don't see them unless they call them):
>
> • POST /v1/events/{event_id}/report/submission: a reviewer records that a report was submitted (no email or external send). (Δ3)
>
> • GET /v1/events/{event_id}/reports and GET /v1/reports/{report_id}: list report versions and read one. (Δ4)
>
> • GET and POST /v1/ledger/verifications: list verification runs, run one now. (Δ5)
>
> • POST /v1/events/{event_id}/erasure: reviewer-only erasure of an event's personal data after retention. (Δ6)
>
> • New error codes: RECORD_ERASED (410), NOT_SUBMITTABLE, REPORT_NOT_CURRENT, REPORT_HASH_MISMATCH, REPORT_ALREADY_SUBMITTED, RETENTION_NOT_EXPIRED, ALREADY_ERASED (409), MALFORMED_QUERY (400). (Δ7)
>
> • New ledger entry types REPORT_ASSEMBLED, REPORT_SUBMITTED, RECORD_ERASED; new /healthz fields (version, last_verification, last_verification_age_seconds, reset_count); WEBHOOK_REGISTERED now carries url_sha256 instead of the URL; ALREADY_ERASED on the disposition route. (A1, A4, A7, Δ8)
>
> • tools/verify_ledger.py --anchor option; output is unchanged without it. (Δ11)
>
> • GET /v1/ops/dashboard is internal; we are NOT proposing it for the shared contract. (Δ10)
>
> Changes to text that is already in the contract (these need both teams' agreement and the instructor's sign-off, which we will request once you agree):
>
> • Δ1: the Report object, defined by report.schema.json (JSON Schema 2020-12).
>
> • Δ2: GET /v1/events/{event_id}/report. It replaces the Phase 4 guard (409 before a disposition, 501 after) with a real report: JSON or PDF (format=json|pdf), reviewer role only, bytes stored exactly as produced, 410 after erasure.
>
> • Δ9 and A2: clock advance and metric timestamps at or after 9999-07-01T00:00:00Z now return 400.
>
> • A3: DISPOSITION_RECORDED and DISPOSITION_REVISED show the rationale sealed (pd1:...) in the ledger export and audit view, not as text.
>
> • A5: after erasure, GET /v1/events/{event_id} still returns 200 with evidence and rationale null and every other field unchanged.
>
> • A6: POST /v1/test/reset also empties the Phase 5 tables, and can return 500 if a database deadlock aborts it three times in a row.
>
> Existing routes otherwise keep their status codes, fields and errors.
>
> Three open points where we need your view:
>
> 1. Event ids: the contract says uuid, but its examples use evt-7f3a, and our service issues evt-<32 hex> (new ids follow: rpt-, sub-, lvr-). Can we agree opaque string ids?
>
> 2. The new list endpoints return bare arrays, like GET .../audit. Is that fine?
>
> 3. Viewers can still call POST /v1/webhooks and the test endpoints; the new write endpoints are reviewer-only. Is that acceptable?
>
> Could you reply by the report submission date with either "agreed" or the row numbers you want to discuss? If you agree, we will record the date and export the agreed contract.

## The other team's reply to the 30 November request

Not received. When the user supplies it, it is recorded here exactly, as the two texts above
are.
