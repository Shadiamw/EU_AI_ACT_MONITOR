# Phase 6 Pod interface decisions: discovery routes, test clock and the /system prefix

How two commits that were deployed outside any pull request were brought into
`phase6-integration`, and what they do. Facts below come from the code, the tests and the
repository's history; where a fact comes from somewhere else, it says so.

1. **What was added.** Three read-only routes and one path prefix:
   - `GET /v1/meta` (`app/api/discovery_routes.py`): no key is checked. Returns
     `interface_version` (`1.0.0-draft`), `phases` (`[3, 4, 5]`), `test_routes` (true only when
     `ENVIRONMENT=test`) and `build` (`APP_VERSION`, or `unknown`).
   - `GET /v1/me` (`app/api/discovery_routes.py`): SYSTEM, REVIEWER or VIEWER, through
     `app.auth.require`; no key or an unknown key is 401. Returns `actor_id`, `role` (lower
     case) and `system_id` of the presented key.
   - `GET /v1/test/clock` (`app/api/test_routes.py`): REVIEWER or VIEWER through the test
     routes' own dependency, which returns the standard 404 before any key check outside
     `ENVIRONMENT=test`. Returns `simulated_time` and `offset_seconds`.
   - The `/system` prefix (`_SystemPrefixMiddleware` in `app/main.py`): a request whose path
     starts with `/system/v1/`, `/system/healthz` or `/system/livez` has `/system` removed from
     its path before routing, for every method, so it reaches the existing route with the same
     keys and checks. It is a rewrite, not a mount: the route table and the generated OpenAPI
     schema gain no `/system/v1` path. The harness routes under `/system/test` are unchanged.

   The commit messages and code comments label the routes "openapi x-phase 3". No document that
   defines that label is in this repository; item 8 gives where the routes come from.

2. **Authorship, and why they are kept.** Both commits are by bhanuada1154 (Bhanu Adaveni):
   e4bdf4c (the three routes) and ea9ecb2 (the prefix), dated 8 December 2026, Eastern time,
   on branch `phase6-part3-evidence` and in no pull request. They are kept at the team's
   decision. They were cherry-picked with `git cherry-pick -x` onto `phase6-pod-interface`,
   cut from `phase6-integration` at a48fbc3 (the merge of pull request 13), so the author is
   unchanged and each commit message records its original hash. Both applied without
   conflicts.

3. **Deployed version.** Run 18 of the Chain head workflow (id 48355990732, 9 December 2026
   at 16:59 UTC) logged version ea9ecb2 and `reset_count` 200, so ea9ecb2 was the deployed
   version at that reading. Run 18 failed at its anchor step with `anchor: MISMATCH seq=3`, the
   same failure as runs 3 to 17. Commit ea9ecb2 is not on main. `phase6-integration` carries
   the two route commits as patch-equivalent copies with new hashes: e0194bb for e4bdf4c and
   943c868 for ea9ecb2. The deployer is Bhanu Adaveni.

4. **Two commits left out on purpose.** 264c97d (always include `coverage.model` in cross-team
   reports) and 08db2e9 (its exact revert) cancel each other: the tree at 08db2e9 is identical
   to the tree before 264c97d. Neither is picked.

5. **The routes are additive.** No existing route, response, check or ledger behaviour changes.
   The prefix only answers paths that were 404 before. None of the three new routes writes to
   the database, appends a ledger entry or takes the ledger advisory lock. Report reads (JSON,
   PDF and `GET /v1/reports/{report_id}`) still append EVENT_VIEWED (Rule 7), also when called
   through the prefix, because the prefix reaches the same handlers.
   Against main at 767d657, the changes to service behaviour are Rule 7, `scripts/deploy-fly.sh`,
   these three routes with the `/system/v1` prefix, and migration 0011, which revokes DELETE from
   the application role (10 December 2026); nothing else changes service behaviour
   (`docs/evidence/runtime_diff.txt`).

6. **Not part of any agreed contract row.** The other team agreed rows Δ1 to Δ11 and A1 to A7
   on 22 November 2026. Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. None of these
   rows covers the three routes or the prefix (`docs/contract/pod_contract_phase5.md`).

7. **Announced.** The three routes and the `/system/v1` prefix were announced to the other team
   in a follow-up email to the keys email, after the redeploy.

8. **Limitations.** Recorded on 10 December 2026 by the Part 4 agent, at the user's
   instruction.
   - The `/system` prefix is a rewrite, so it reaches every existing `/v1` route, including
     the write routes and the test routes, with the same keys and checks. The test routes are
     still limited to test mode: outside `ENVIRONMENT=test` they return the standard 404,
     prefixed or not.
   - The request log records the rewritten path, so a prefixed call and a direct call cannot
     be told apart in the logs.
   - `GET /v1/meta` is hardcoded to `interface_version` `1.0.0-draft` and `phases` 3, 4 and 5.
     It does not list Phase 6.
   - Where the routes come from. According to the team, Bhanu Adaveni reverse engineered what
     the incoming cross-team tester expects and added these routes to fix a cross-testing
     problem. No specification document for them exists in the repository. This comes from the
     team and was not verified from a document.
