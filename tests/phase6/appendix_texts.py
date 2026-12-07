"""The two contract-agreement texts of the Final Cycle specification, appendix (30 November 2026).

Quoted as the user supplied them. tests/phase6/test_documents.py checks that
docs/contract/phase5/agreement.md contains both, word for word. Each tuple is one paragraph per
item; whitespace between words is compared as one space.
"""

# A quoted text is not wrapped to the line limit.
# ruff: noqa: E501

REPLY: tuple[str, ...] = (
    "Hi Aayush,",
    "Thanks for putting this together. We agree with the proposed changes in Δ1–Δ11 and A1–A7, including the three open points.",
    "We're updating our implementation to match the proposed contract as well. Could you also share report.schema.json?",
    "Thanks,\nAryan",
)

REQUEST: tuple[str, ...] = (
    "In Phase 5 we added report, submission, erasure and ledger-verification endpoints and changed a few behaviours of existing ones. The shared contract needs both teams' agreement before these count as part of it, so I'm asking you to confirm the list below.",
    "The full table is attached (delta.md; rows are numbered Δ1 to Δ11 and A1 to A7).",
    "Everything is implemented and tested in our repository (Shadiamw/EU_AI_ACT_MONITOR, branch phase5-integration, going to main with our Phase 5 merge).",
    "New endpoints and errors (additive; existing clients don't see them unless they call them):",
    "• POST /v1/events/{event_id}/report/submission: a reviewer records that a report was submitted (no email or external send). (Δ3)",
    "• GET /v1/events/{event_id}/reports and GET /v1/reports/{report_id}: list report versions and read one. (Δ4)",
    "• GET and POST /v1/ledger/verifications: list verification runs, run one now. (Δ5)",
    "• POST /v1/events/{event_id}/erasure: reviewer-only erasure of an event's personal data after retention. (Δ6)",
    "• New error codes: RECORD_ERASED (410), NOT_SUBMITTABLE, REPORT_NOT_CURRENT, REPORT_HASH_MISMATCH, REPORT_ALREADY_SUBMITTED, RETENTION_NOT_EXPIRED, ALREADY_ERASED (409), MALFORMED_QUERY (400). (Δ7)",
    "• New ledger entry types REPORT_ASSEMBLED, REPORT_SUBMITTED, RECORD_ERASED; new /healthz fields (version, last_verification, last_verification_age_seconds, reset_count); WEBHOOK_REGISTERED now carries url_sha256 instead of the URL; ALREADY_ERASED on the disposition route. (A1, A4, A7, Δ8)",
    "• tools/verify_ledger.py --anchor option; output is unchanged without it. (Δ11)",
    "• GET /v1/ops/dashboard is internal; we are NOT proposing it for the shared contract. (Δ10)",
    "Changes to text that is already in the contract (these need both teams' agreement and the instructor's sign-off, which we will request once you agree):",
    "• Δ1: the Report object, defined by report.schema.json (JSON Schema 2020-12).",
    "• Δ2: GET /v1/events/{event_id}/report. It replaces the Phase 4 guard (409 before a disposition, 501 after) with a real report: JSON or PDF (format=json|pdf), reviewer role only, bytes stored exactly as produced, 410 after erasure.",
    "• Δ9 and A2: clock advance and metric timestamps at or after 9999-07-01T00:00:00Z now return 400.",
    "• A3: DISPOSITION_RECORDED and DISPOSITION_REVISED show the rationale sealed (pd1:...) in the ledger export and audit view, not as text.",
    "• A5: after erasure, GET /v1/events/{event_id} still returns 200 with evidence and rationale null and every other field unchanged.",
    "• A6: POST /v1/test/reset also empties the Phase 5 tables, and can return 500 if a database deadlock aborts it three times in a row.",
    "Existing routes otherwise keep their status codes, fields and errors.",
    "Three open points where we need your view:",
    "1. Event ids: the contract says uuid, but its examples use evt-7f3a, and our service issues evt-<32 hex> (new ids follow: rpt-, sub-, lvr-). Can we agree opaque string ids?",
    "2. The new list endpoints return bare arrays, like GET .../audit. Is that fine?",
    "3. Viewers can still call POST /v1/webhooks and the test endpoints; the new write endpoints are reviewer-only. Is that acceptable?",
    'Could you reply by the report submission date with either "agreed" or the row numbers you want to discuss? If you agree, we will record the date and export the agreed contract.',
)
