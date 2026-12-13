# M2 observations, 2026-12-13 UTC, version 83071fc, environment test

AC-09 half (observed, matches the pass wording)
- Disposition offers exactly four options with the day counts.
- NOT_SERIOUS with a blank rationale refused on screen: HTTP 400 RATIONALE_REQUIRED.
- evt-0e52eae4b94247ceada44d86de72cbae (drift): CLOSED, NOT_SERIOUS, deadline_utc null.
  The first submit with a rationale was refused (409 HARM_FIELDS_UNCONFIRMED); all four
  fields were then marked Not applicable.

Report and submission (observed)
- evt-e4a4b26514ec42f68a0b99429828b66d (accuracy): DISPOSITIONED, OTHER_SERIOUS,
  deadline_utc 2026-12-28T17:16:01.790515Z.
- Report rpt-fa669aec650e4eb78c6ec268f39fec04 v1; JSON SHA-256
  8bc06928e7f23cd037365483cc4609bfb30fd80bb540228f125b5c3fa8698f29
- PDF request returned 200, 12358 bytes. The saved file was not opened or checked.
- Versions listed. INITIAL submission sub-37135b48fea848a48b30385e2d9da9e6 by rev-1 at
  2026-12-13T17:16:23.512705Z.

Health panel
- Dashboard, verification history and manual run used; run lvr-6157a9cc599949ddbac8c515a3d37f62
  valid, 3 entries (before the two breach events).
- Dashboard requests at about 32, 62 and 92 s after page load; none after the panel was
  scrolled away at 107 s, up to 172 s.
- Hidden tab: the requester switched tabs. The page logged hidden at 281 s and visible at 365 s
  after load (84 s). No dashboard request started in between. Requests started at 277 s (before)
  and 365 s (on return). Seen earlier while visible: 205 s and 235 s, 30 s apart.
  Times are from the page's visibilitychange event and resource timing, not the network tab.
- Stop after a failed call: not observed (no step for it).

About the screenshots
- m2-ac09.png, top: the dropdown was expanded by setting its size attribute in the page, then
  restored, so all four options show.
- m2-ac09.png, middle: the refusal image is from the earlier attempt on the gap event
  evt-4d7820d6c3b64f579ff4416e849f07c4. The same message appeared on the drift event, but no
  image of it was taken.
- m2-ac09.png, bottom: the closed drift event.
