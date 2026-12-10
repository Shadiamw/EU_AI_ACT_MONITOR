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

   The commit messages and code comments label the routes "openapi x-phase 3". The OpenAPI
   document that label refers to is not in this repository.

2. **Authorship, and why they are kept.** Both commits are by bhanuada1154 (Bhanu Adaveni):
   e4bdf4c (the three routes) and ea9ecb2 (the prefix), dated 8 December 2026, Eastern time,
   on branch `phase6-part3-evidence` and in no pull request. They are kept at the team's
   decision. They were cherry-picked with `git cherry-pick -x` onto `phase6-pod-interface`,
   cut from `phase6-integration` at a48fbc3 (the merge of pull request 13), so the author is
   unchanged and each commit message records its original hash. Both applied without
   conflicts.

3. **Deployed version.** ea9ecb2 was deployed, and the chain head workflow reported version
   ea9ecb2 on 9 December 2026 (run 18, `reset_count` 200).

4. **Two commits left out on purpose.** 264c97d (always include `coverage.model` in cross-team
   reports) and 08db2e9 (its exact revert) cancel each other: the tree at 08db2e9 is identical
   to the tree before 264c97d. Neither is picked.

5. **The routes are additive.** No existing route, response, check or ledger behaviour changes.
   The prefix only answers paths that were 404 before. None of the three new routes writes to
   the database, appends a ledger entry or takes the ledger advisory lock. Report reads (JSON,
   PDF and `GET /v1/reports/{report_id}`) still append EVENT_VIEWED (Rule 7), also when called
   through the prefix, because the prefix reaches the same handlers.

6. **Not part of any agreed contract row.** The other team agreed rows Δ1 to Δ11 and A1 to A7
   on 22 November 2026. Row A8 is proposed by us and not agreed by the other team. None of these
   rows covers the three routes or the prefix (`docs/contract/pod_contract_phase5.md`).

7. **Not yet announced.** The routes and the prefix have not yet been announced to the other
   team. They are to be named in the redeploy notice.
