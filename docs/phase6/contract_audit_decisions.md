# Phase 6 contract audit decisions

Decisions taken on 12 December 2026 after an audit of the pod contract against the final system.
This round changes documents and document tests only; no code under `app`, `tools`,
`migrations` or the workflows changes. Facts below come from the code, the tests and local runs;
where a fact comes from somewhere else, it says so.

1. **CA-1. Audit basis.** The contract was audited at main ff567f5 and re-checked at main
   5f40033, the merge of pull request 23. Between the two commits only `docs/operations.md` and
   `docs/phase6/part4_decisions.md` changed, so the audit findings hold at 5f40033. The checks
   were the code, the test suites, an in-process probe of the error paths and a local run of the
   service; the deployed service and the other team's service were not called.

2. **CA-2. The wrong-method 404 is left unchanged.** A known path called with a method it does
   not have returns 404 `{"error_code":"NOT_FOUND","message":"resource not found"}`, the same
   as an unknown path; the service never returns 405. Reason: the base contract has no code for
   405 and no code is invented (`docs/decisions.md`, decision 27). A change would touch
   `app/errors.py` (the 404 and 405 mapping), `tests/api/test_errors_roles.py` and
   `tests/worker/test_webhooks.py` (the two wrong-method tests) and decision 27.

3. **CA-3. The `GET /v1/meta` values stay fixed.** `interface_version` stays `1.0.0-draft` and
   `phases` stays `[3, 4, 5]`, so Phase 6 is not listed. Reason: according to the team, the
   routes were added to match what the incoming cross-team tester expects
   (`docs/phase6/pod_interface_decisions.md`, item 8); that comes from the team and was not
   verified from a document, and changing the values could break that tester. A change would
   touch `app/api/discovery_routes.py` (`INTERFACE_VERSION`, `PHASES`) and
   `tests/api/test_discovery.py`.

4. **CA-4. The tester key fallback is left unchanged.** For each of `ingest_key`,
   `reviewer_key` and `viewer_key` missing from the tester setup body, our tester sends this
   deployment's own key to the target (`_access_from_body`). Reason: this is a documents-only
   round, and the keys concerned are the published test keys, which are not secrets (assurance
   case B5, LIM-03). The behaviour is now stated in `docs/tester_access.md`. A change would touch `app/harness.py` (`_access_from_body`) and
   `tests/platform5/test_harness_interface.py`.

5. **CA-5. Section 5 states behaviour; it is agreed only where marked.** Section 5 of
   `docs/contract/pod_contract_phase5.md` states how this system behaves, as built. Its
   statements are not change requests and are not agreed by the other team, except where a
   statement repeats an agreed row and names it. Each statement was checked against the code,
   the tests or a local run on 12 December 2026.

6. **CA-6. The admin line and the 404 statement are proposed, not agreed.** "There is no admin
   role; where a tester asks for an admin key, use `REVIEWER_KEY`" and "an unknown path and a
   wrong method both return 404; the service never returns 405" are each marked proposed, not
   agreed, in section 5 and in `docs/tester_access.md`.

7. **CA-7. A8, Q-4 and Q-5 keep their status wording.** Row A8 stays: proposed by us, not
   agreed; no objection was received by the deadline; kept at the team's decision on 10
   December 2026. The Q-4 and Q-5 positions keep their wording. What changes is only the live
   status of A8: Rule 7 was merged into `phase6-integration` on 9 December 2026 and into main
   on 11 December 2026 (pull request 22), and it is live on a deployment from its first
   redeploy of main after that merge. A deployment built before that merge, such as the one
   logged by Chain head run 18, appends nothing on a report read. The sentence "not live until
   the merge into main and the redeploy" was replaced in the contract, `delta.md`,
   `a8_request.md` and the assurance case.

8. **CA-8. Corrections made.**
   - The contract's status heading is now dated 11 December 2026.
   - The precedence sentence covers section 1 only: where section 1 and
     `Contracts Schemas.docx` differ, the schemas document wins; the agreed rows of section 2
     amend the base contract.
   - Row A3 says the audit view carries no payloads, in the contract and in `delta.md`.
   - The open inputs in `delta.md` are headed as agreed on 22 November 2026, the line about the
     2026-11-04 plan is removed, and the response shapes are described as built, since they
     were not one of the three open points.
   - The report schema title names contract row Δ1, agreed 22 November 2026.
   - `docs/tester_access.md` gives `code` as `{covered: null, total: null, basis}` and names
     `pod_spec.txt` as the Phase 3 base text.
   - `docs/part1_api.md` gives the report as REVIEWER only (Δ2).

9. **CA-9. `pod_spec.txt` is not edited.** Its phrase "signed chain report" mirrors
   `Contracts Schemas.docx`, and the contract quotes the file word for word in section 1. No
   signed chain report is produced: chain heads are stored unsigned, in `heads.jsonl` on the
   `chain-heads` branch. Section 5.15 of the contract and `docs/tester_access.md` state this
   deviation instead.

10. **CA-10. Dated documents keep the old A8 phrase.** `docs/reflection_notes.md`,
    `docs/models/phase5_models.md` and `docs/phase6/part4_decisions.md` still say Rule 7 is not
    live until the merge into main and the redeploy. Each records the position on the date it
    was written, and none was in scope for this round. The document tests pin the reflection
    notes and the Part 4 baseline passages as dated, and pin the corrected wording in the
    contract, `delta.md`, `a8_request.md` and the assurance case.
