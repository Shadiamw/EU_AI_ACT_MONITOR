# DEPLOY (REQ-14): the deployed version

Performed by an AI agent, 2026-12-13.

- Approved commit, given in writing by the user in chat on 2026-12-13: `83071fc` (the merge of pull
  request 20 into main, 2026-12-10 20:55 -05:00).
- `/healthz` at the start of the evidence run: `version` `83071fc` (`../healthz-before.json`).
- `/healthz` read again on 2026-12-13 (`healthz-live.json`): `version` `83071fc`.
- Equal: yes.

Result: **pass**. Main has since moved to `79016a9`; the pull requests after 83071fc did not change
anything under `app/` (see `docs/evidence/runtime_diff.txt`), and the deployment was not redeployed.
