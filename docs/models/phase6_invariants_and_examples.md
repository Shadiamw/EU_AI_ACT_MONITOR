# Invariants and worked examples

| | |
| --- | --- |
| Title | Invariants (Model 4) and worked examples (Model 5) |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | The status of every invariant INV-1 to INV-16 on the final system, each with the test that pins it, and the worked examples of Model 5 with their runner. Updated so that INV-8 and every row that Rule 7, migration 0011 or the Pod interface routes affect is correct. Supersedes the Model 4 tables of `phase4_models.md` section 3 and `phase5_models.md` section 8.4. |

**Status words.** Holds: a test shows it. Holds as assumed: a test shows it, and the reading it
rests on is a position of ours that the other team has not agreed. Partly: the part a test shows
holds and the rest is named. Differs: the system does something else, and the rule that wins is
named.

**Check.** `python docs/models/consistency/check_models.py invariants` finds, for every row, each
test named in it in the tests tree and prints its file ([consistency/invariants.txt](consistency/invariants.txt));
a row with no test, or a test that does not exist, fails the check. The tests themselves ran in
the full suite (unflagged and flagged) on this branch; the counts are in
[consistency/README.md](consistency/README.md).

## 1. Model 4: invariants

| INV | Invariant (Model 4) | Phase 6 status | Tests |
| --- | --- | --- | --- |
| INV-1 | No report unless a disposition row exists and all four harm fields are CONFIRMED or NOT_APPLICABLE | **Holds.** A report is assembled only for an event with a disposition row, and no disposition row is written without four decided fields | `test_ac08_a_report_without_a_disposition_is_409_and_changes_nothing`, `test_report_after_a_disposition_is_200_not_501`, `test_rejected_harm_fields_write_nothing_and_append_nothing`, `test_a_revision_with_unconfirmed_harm_fields_writes_nothing` |
| INV-2 | Exactly one of four tiers; NOT_SERIOUS needs a non-blank rationale and never has a deadline | **Holds** | `test_ac09_each_of_the_four_tiers_is_accepted`, `test_ac09_any_other_tier_is_malformed`, `test_ac09_not_serious_without_a_rationale_is_contract_example_3`, `test_not_serious_never_has_a_deadline` |
| INV-3 | The system never sets a severity on its own; every disposition row has a human `reviewer_id` | **Holds** | `test_ac07_prefill_fills_the_rights_field_and_leaves_the_others_blank`, `test_ac14_non_reviewers_are_denied_on_both_actions`, `test_a_first_disposition_records_contract_example_2` |
| INV-4 | Disposition and ledger rows are never updated or deleted; a revision is a new row | **Holds** for the five insert-only tables (`ledger_entry`, `disposition`, `report`, `report_submission`, `ledger_verification_run`): INSERT and SELECT only for the application role and a trigger rejecting UPDATE and DELETE. The owner can still disable the trigger (LIM-27) | `test_app_role_has_insert_and_select_only`, `test_app_role_cannot_update_delete_or_truncate`, `test_trigger_definition_blocks_update_and_delete_but_not_truncate`, `test_the_table_is_append_only`, `test_report_tables_are_insert_only`, `test_ac10_a_revision_appends_a_row_and_keeps_the_original` |
| INV-5 | `deadline_utc` counts from the first assignment; after a revision it is the minimum unless a loosening rationale is logged | **Holds as assumed (Q-5).** The anchor is the reviewer's first disposition, not the provider's awareness (Q-5, assumed by us, not agreed by the other team; Article 73(2) differs, `docs/evidence/article_check.md` row 9) | `test_ac11_the_deadline_runs_from_the_assignment_not_the_detection`, `test_ac11_revisions`, `test_addendum_rule_1`, `test_a_blank_rationale_never_extends_a_deadline` |
| INV-6 | Each escalation percentage is sent at most once and never before its instant | **Holds** for the trigger. Delivery is at least once: a retry can reach a receiver twice with the same `notification_id` (LIM-06) | `test_ac12_fires_at_50_80_100_and_not_at_49_79_99`, `test_one_second_early_fires_nothing_and_the_instant_fires`, `test_no_duplicates_after_further_passes`, `test_one_flag_per_event_and_one_reminder_per_percentage` |
| INV-7 | `ledger[n].prev_hash = ledger[n-1].hash`; the nightly verification passes | **Holds** | `test_chain_grows_correctly`, `test_fifty_concurrent_appends_make_a_clean_chain`, `test_nightly_verify_records_a_valid_run`, `test_model5_ex5_nightly_verify_finds_a_payload_edit` |
| INV-8 | Every read or write of an event record through any endpoint produces exactly one ledger entry | **Holds as assumed, with named exceptions.** One entry per successful read of an event record: the detail (EVENT_VIEWED), the audit trail (AUDIT_VIEWED) and, from Rule 7, every successful report read, JSON, PDF or by id (EVENT_VIEWED; row A8, proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026). Each write appends its entry. Exceptions: event lists, the report listing and the ledger export append nothing (Q-4, assumed by us, not agreed by the other team); a reviewer's first view appends two (EVENT_VIEWED, REVIEW_STARTED) and a first report read two (REPORT_ASSEMBLED, EVENT_VIEWED); refused requests append nothing | `test_each_successful_report_read_appends_one_event_viewed`, `test_reading_a_stored_report_appends_one_view_per_read`, `test_a_read_by_id_appends_one_event_viewed_for_its_event`, `test_the_first_read_appends_event_viewed_after_report_assembled`, `test_ac15_a_view_by_the_viewer_and_an_edit_by_the_reviewer_are_both_audited`, `test_a_second_reviewer_view_appends_event_viewed_only`, `test_list_accepts_every_role_and_writes_nothing`, `test_the_report_listing_appends_nothing`, `test_export_writes_nothing_and_its_rows_verify`, `test_a_refused_report_read_appends_nothing` |
| INV-9 | Disposition, report generation and submission succeed only for an authorized reviewer | **Holds**, also through the `/system/v1` prefix, which reaches the same handlers and role checks | `test_ac14_non_reviewers_are_denied_on_both_actions`, `test_ac14_the_reviewer_gets_the_report_and_others_are_denied`, `test_submission_roles`, `test_role_matrix`, `test_system_prefix_routes_project_endpoints_without_touching_harness` |
| INV-10 | No event or evidence is removed before `retain_until` | **Partly.** Nothing is purged, erasure is refused before `retain_until`, and migration 0011 means the application role can delete no row. But `retain_until` is a mutable column the application role can UPDATE, and no check compares it with the ledger, so a moved `retain_until` lets erasure run early undetected (LIM-26) | `test_nothing_is_erased_before_retain_until`, `test_erasure_before_retain_until_is_409_and_changes_nothing`, `test_the_application_role_holds_delete_on_no_table`, `test_delete_as_the_application_role_is_a_permission_error` |
| INV-11 | Destroying a record key changes no ledger hash | **Holds** | `test_ac18_chain_positions_and_hashes_are_unchanged_and_verify`, `test_ac18_standalone_verifier_agrees_after_erasure` |
| INV-12 | A gap event never enters UNDER_REVIEW or receives a disposition or deadline | **Holds** | `test_a_gap_event_never_enters_under_review`, `test_a_gap_event_cannot_be_dispositioned_and_has_no_report`, `test_a_gap_event_never_gets_escalation_rows` |
| INV-13 | `detected_at` is set once at flag time and is no later than every `assigned_at` | **Differs** for a future-dated sample (the Part 1 limitation: `detected_at` is the sample's own timestamp), and `detected_at` is a mutable column that no check compares (LIM-26). Holds through the API for samples not in the future | `test_ac17_detection_time_and_assignment_anchored_deadline`, `test_detected_at_survives_the_review_start_and_the_harm_decisions` |
| INV-14 | Stored report bytes never change: SHA-256 of the opened bytes equals the `report` hashes and the REPORT_ASSEMBLED payload | **Holds** | `test_report_bytes_are_served_exactly_as_stored`, `test_tampered_report_bytes_are_found_by_the_nightly_check` |
| INV-15 | At most one submission per report; only the current serious report is submittable | **Holds** | `test_a_report_is_submitted_at_most_once`, `test_only_the_current_report_can_be_submitted` |
| INV-16 (new) | The application role deletes no row of any table (migration 0011) | **Holds** at head 0011; UPDATE on the thirteen mutable tables is still held (LIM-26) | `test_the_migration_revokes_exactly_the_twelve_tables`, `test_the_application_role_holds_delete_on_no_table`, `test_select_insert_and_update_are_still_held`, `test_the_normal_flow_works_without_delete` |

**What changed from the Phase 5 rows.** INV-8 was "Holds" without its exceptions; it now names
them and the positions it rests on. INV-4 names the owner's trigger switch. INV-10 is Partly,
because the audit of 10 December 2026 moved `retain_until` without detection (assurance case
claim A4). INV-13 adds the mutable `detected_at`. INV-9 covers the `/system/v1` prefix. INV-16
is new for migration 0011.

**Not pinned by any test.** The three Pod interface routes (`GET /v1/meta`, `GET /v1/me`,
`GET /v1/test/clock`) append nothing: no route handler of theirs calls `ledger.append`
(`app/api/discovery_routes.py`, `app/api/test_routes.py`), but no test counts the entries after
an allowed call (the role matrix checks the entry count only for denied calls). They read no
event record, so INV-8 does not cover them.

## 2. Model 5: worked examples

The fixture is [tests/fixtures/phase5/model5_examples.json](../../tests/fixtures/phase5/model5_examples.json)
(version 2) with its [README](../../tests/fixtures/phase5/README.md), which gives the source of
every expected value. `tools/run_model5.py` runs the HTTP examples in the CI `image` job against
the compose stack; Ex-5 runs in process.

| Example | What it shows | Phase 6 change | Runs in |
| --- | --- | --- | --- |
| Ex-1, serious incident revised upward | Breach, review, OTHER_SERIOUS, revision to DEATH (stricter, same anchor), report at d3 +1 h, submission 201 INITIAL, then the 50, 80 and 100 percent reminders | The report step's `audit_delta` is REPORT_ASSEMBLED then EVENT_VIEWED by rev-1 (Rule 7) | `tools/run_model5.py` (CI image job) |
| Ex-2, assessed not serious | NOT_SERIOUS with a rationale, closure report 200 NOT FOR SUBMISSION, submission 409 NOT_SUBMITTABLE | The report step's `audit_delta` is REPORT_ASSEMBLED then EVENT_VIEWED (Rule 7) | `tools/run_model5.py` |
| Ex-3 | Gap detection | none | `test_ac02_two_missed_intervals_do_not_open_a_gap_and_three_do` |
| Ex-4, unauthorized and premature advance | Denied calls append nothing; a clock advance short of an instant fires nothing | none | `tools/run_model5.py` |
| Ex-5, nightly verifier finds a payload edit | An owner edit of a payload is found by the nightly run, A1 raised | none | `test_model5_ex5_nightly_verify_finds_a_payload_edit` |

The worked deadline example of the behaviour models (contract example 2: OTHER_SERIOUS assigned
27 September 2026 10:12 UTC, deadline 12 October 10:12, reminders 4 October 22:12, 9 October
10:12 and 12 October 10:12) is recomputed from `app/deadlines.py` and `app/escalations.py` by the
`enums` check.

The Phase 5 models (section 8.6) did not say that Ex-1 and Ex-2 expect EVENT_VIEWED after
REPORT_ASSEMBLED; the fixture was changed with Rule 7 in commit `566a910`.
