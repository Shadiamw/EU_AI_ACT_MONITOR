"""Our two messages of 7 December 2026 to the other team, the notification and the correction.

Quoted as the user supplied them on 7 December 2026. tests/phase6/test_documents.py checks that
docs/contract/phase5/agreement.md contains both, word for word. Each tuple is one paragraph per
item; whitespace between words is compared as one space.
"""

# A quoted text is not wrapped to the line limit.
# ruff: noqa: E501

NOTIFICATION: tuple[str, ...] = (
    "Hello Team 14,",
    "This is a follow-up to our message of Monday 30 November 2026 at 6:29 PM Eastern, so that both teams have the same written record.\nYour last reply was on 22 November 2026 at 3:53 PM Eastern, when Aryan agreed to Δ1 to Δ11 and A1 to A7, including the three open points. Nothing in this message changes any of those rows.\nWe have not had a reply to the 30 November message. Phase 6 is the last phase and we deliver after it, so we cannot wait any longer. We have decided the following.",
    "1. Row A8. As we wrote: GET /v1/events/{event_id}/report (JSON or PDF) and GET /v1/reports/{report_id}: each successful read appends EVENT_VIEWED for that event and the caller. Refused requests (400, 401, 403, 404, 409, 410) and GET /v1/events/{event_id}/reports append nothing. No status code, field, error or entry type changes. The only visible effect is extra EVENT_VIEWED entries in the audit view and the ledger export. We will ship this marked as proposed and not agreed by your team. One correction to what we wrote: we said A8 would also need the instructor's sign-off, which we would request once you agreed. Because of the time left, we will not wait for that. We are notifying the instructors in writing instead.",
    "2. Q-4. We will treat event lists and the ledger export as not being views of an event record, because lists show summaries and the export shows ledger entries. They stay unlogged.",
    "3. Q-5. We will keep counting the reporting deadline from the reviewer's first disposition, the assignment, and our report will keep showing the detection time and the determination time side by side, so that the provider can judge against Article 73(2). The shared contract will say so.",
    "4. The AC-16 trace. Instead of waiting for your time slots, a member of our team will perform the manual trace on the deployed service, including the not-serious path and a review of the downloaded report. Our records will say it was performed by our team and not by yours. You are still welcome to run your own trace, and if you do, tell us your slot.",
    "5. The redeploy and the test window. As we said, we will redeploy once the A8 change is merged and will tell you when that is done. We will send you the dates of our booked window in writing before it starts. The trace and our evidence run reset the test deployment many times and delete its data, so please do not run your own tests against our deployment while the window is open.",
    "6. The earlier resets. No one has told us whose the resets between 22 November at 23:24 UTC and 23 November at 13:10 UTC were. We are recording them as unexplained. If they were yours, please tell us; no action is needed from you.",
    "What we need from you: if you object to any of items 1 to 6, reply on this thread by the end of the day on Wednesday 9 December 2026, Eastern time. If we have not heard from you by then, we will record that you did not respond and treat these decisions as in effect. Our documents will describe them as assumed by us and not agreed by you. If you object to A8 by that date, we will remove the change before it is merged into our main branch.",
    "Thanks,\nAayush Singh",
)

CORRECTION: tuple[str, ...] = (
    "Hello Team 14,",
    "We need to correct two points in our message earlier today and add two requests. The rest of that message stands.",
    "1. Row A8 and status codes. In item 1 we repeated our 30 November text, which says that no status code changes. The change as built differs in one case: if the new EVENT_VIEWED entry cannot be recorded, the report read returns 500 INTERNAL_ERROR and stores nothing. Report reads now also take the ledger lock until they commit, so concurrent reads wait for each other, and a wait longer than 5 seconds returns 500. A first read after a disposition adds two entries to the audit view and the ledger export, REPORT_ASSEMBLED (already in agreed row Δ2) and then EVENT_VIEWED. Response bodies, headers and every other status code do not change. If you object to A8 with these two cases, please tell us by the end of Wednesday 9 December 2026, Eastern time, the same date as before.",
    "2. Instructor sign-off. In item 1 we said we would not wait for the instructor's sign-off. More precisely, we are not seeking it. The contract is an agreement between our two teams, so all we need is yours.",
    "3. The resets. The deployment's reset count was 190 on 1 December 2026 and 196 on 6 December, so six more resets happened after the ones between 22 November at 23:24 UTC and 23 November at 13:10 UTC. Please tell us whether any of the resets came from your tester or your tests, and when your tester last ran against our deployment.",
    "4. Our message about the Phase 5 autograder result (Team 14's tester against our system, 0 out of 30) also needs your reply by the end of Wednesday 9 December 2026, Eastern time. Please send the tester's full output with it.",
    "Thank you,\nAayush Singh",
)
