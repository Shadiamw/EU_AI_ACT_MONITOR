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
  on 30 November 2026 ([a8_request.md](a8_request.md)). Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026.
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

Not received by 7 December 2026. When the user supplies a reply, it is recorded here exactly, as
the texts in this file are.

## Our messages of 7 December 2026

Recorded on 7 December 2026. Both messages were sent by Aayush Singh on Monday 7 December 2026
to Aryan Dhillon, Ethan Bar, Shenghong Zhou and Alex Nicholas Ferreira. Their send times were
not supplied. Both texts are quoted exactly as the user supplied them on 7 December 2026, and are
not shortened, added to or reworded. A third message sent that day, about the Phase 5 autograder
result, is not part of the contract record and is not quoted here.

### The notification

Subject: "Pod H contract decisions".

> Hello Team 14,
>
> This is a follow-up to our message of Monday 30 November 2026 at 6:29 PM Eastern, so that both teams have the same written record.
> Your last reply was on 22 November 2026 at 3:53 PM Eastern, when Aryan agreed to Δ1 to Δ11 and A1 to A7, including the three open points. Nothing in this message changes any of those rows.
> We have not had a reply to the 30 November message. Phase 6 is the last phase and we deliver after it, so we cannot wait any longer. We have decided the following.
>
> 1. Row A8. As we wrote: GET /v1/events/{event_id}/report (JSON or PDF) and GET /v1/reports/{report_id}: each successful read appends EVENT_VIEWED for that event and the caller. Refused requests (400, 401, 403, 404, 409, 410) and GET /v1/events/{event_id}/reports append nothing. No status code, field, error or entry type changes. The only visible effect is extra EVENT_VIEWED entries in the audit view and the ledger export. We will ship this marked as proposed and not agreed by your team. One correction to what we wrote: we said A8 would also need the instructor's sign-off, which we would request once you agreed. Because of the time left, we will not wait for that. We are notifying the instructors in writing instead.
>
> 2. Q-4. We will treat event lists and the ledger export as not being views of an event record, because lists show summaries and the export shows ledger entries. They stay unlogged.
>
> 3. Q-5. We will keep counting the reporting deadline from the reviewer's first disposition, the assignment, and our report will keep showing the detection time and the determination time side by side, so that the provider can judge against Article 73(2). The shared contract will say so.
>
> 4. The AC-16 trace. Instead of waiting for your time slots, a member of our team will perform the manual trace on the deployed service, including the not-serious path and a review of the downloaded report. Our records will say it was performed by our team and not by yours. You are still welcome to run your own trace, and if you do, tell us your slot.
>
> 5. The redeploy and the test window. As we said, we will redeploy once the A8 change is merged and will tell you when that is done. We will send you the dates of our booked window in writing before it starts. The trace and our evidence run reset the test deployment many times and delete its data, so please do not run your own tests against our deployment while the window is open.
>
> 6. The earlier resets. No one has told us whose the resets between 22 November at 23:24 UTC and 23 November at 13:10 UTC were. We are recording them as unexplained. If they were yours, please tell us; no action is needed from you.
>
> What we need from you: if you object to any of items 1 to 6, reply on this thread by the end of the day on Wednesday 9 December 2026, Eastern time. If we have not heard from you by then, we will record that you did not respond and treat these decisions as in effect. Our documents will describe them as assumed by us and not agreed by you. If you object to A8 by that date, we will remove the change before it is merged into our main branch.
>
> Thanks,
> Aayush Singh

### The correction

A reply on the same thread. Subject: "Re: Pod H contract decisions".

> Hello Team 14,
>
> We need to correct two points in our message earlier today and add two requests. The rest of that message stands.
>
> 1. Row A8 and status codes. In item 1 we repeated our 30 November text, which says that no status code changes. The change as built differs in one case: if the new EVENT_VIEWED entry cannot be recorded, the report read returns 500 INTERNAL_ERROR and stores nothing. Report reads now also take the ledger lock until they commit, so concurrent reads wait for each other, and a wait longer than 5 seconds returns 500. A first read after a disposition adds two entries to the audit view and the ledger export, REPORT_ASSEMBLED (already in agreed row Δ2) and then EVENT_VIEWED. Response bodies, headers and every other status code do not change. If you object to A8 with these two cases, please tell us by the end of Wednesday 9 December 2026, Eastern time, the same date as before.
>
> 2. Instructor sign-off. In item 1 we said we would not wait for the instructor's sign-off. More precisely, we are not seeking it. The contract is an agreement between our two teams, so all we need is yours.
>
> 3. The resets. The deployment's reset count was 190 on 1 December 2026 and 196 on 6 December, so six more resets happened after the ones between 22 November at 23:24 UTC and 23 November at 13:10 UTC. Please tell us whether any of the resets came from your tester or your tests, and when your tester last ran against our deployment.
>
> 4. Our message about the Phase 5 autograder result (Team 14's tester against our system, 0 out of 30) also needs your reply by the end of Wednesday 9 December 2026, Eastern time. Please send the tester's full output with it.
>
> Thank you,
> Aayush Singh
