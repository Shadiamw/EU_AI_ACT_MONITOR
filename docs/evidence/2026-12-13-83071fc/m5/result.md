# M5 result: AC-18 chain after erasure

Performed by an AI agent, 2026-12-13, version 83071fc. Event
`evt-e30b741fce6a49f9999e5efe5d405542`, disposition with a harm-field evidence text.

- Erasure before `retain_until`: 409 `RETENTION_NOT_EXPIRED`, nothing changed.
- Advanced the clock 186 days. Exported the ledger (`m5-before.json`, 31 entries).
- Erasure: 200. Exported again (`m5-after.json`, 32 entries).
- `tools/check_erasure_chain.py`: earlier entries unchanged, one RECORD_ERASED entry added, both
  exports valid. Output in `m5-chain.txt`: **pass**.
- `tools/verify_ledger.py` on both exports: `valid: true`.
- After erasure the event's four harm-field evidence texts and the rationale are null, and the
  report read returns 410 `RECORD_ERASED` (`m5-unreadable.json`).

Afterwards the deployment was reset (clock offset back to 0).

Result: **pass**.
