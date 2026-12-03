# Phase 6 Part 2 decisions: metric collection (REQ-01, AC-01)

Choices made while building Part 2. Baseline: main at 767d657.

| # | Choice | Reason |
|---|---|---|
| P2-1 | The emitter stops on **every** answer other than 200 or 201, and on a transport error. It never retries | Rule 1 names 401, 403 and 400. Carrying on after another failure would leave a silent hole in the collection |
| P2-2 | A sample without `timestamp` is stamped with the emitter's clock when it is sent; `now` is injectable | A fixed timestamp would make a second run of the same file all duplicates. The tests pass the service's or the fake clock |
| P2-3 | The "httpx client" the emitter takes is anything with httpx's `request` method | The in-process tests drive the app through `ApiClient`, which is not an `httpx.Client` subclass |
| P2-4 | The emitter sleeps between posts, not after the last one. Each AC-01 test adds the last interval itself | Twelve samples need eleven waits; a real run should end when the file ends |
| P2-5 | The HTTP test **cannot see `received_at`**: no route returns it. It checks instead that the service's simulated clock moved 300 ± 10 seconds between posts | Rule 2 asks for 201s and no gap, and also that the test fails at 330. A 330 s interval opens no gap (the gap needs 900 s), so without the clock check it would still pass |
| P2-6 | The value is sent with the digits written in the file | The service stores it as `NUMERIC`; passing it through a float could change it |
| P2-7 | A key with non-ASCII, control or surrounding whitespace characters is refused before any request | An HTTP library error would quote the header, and so the key |

## Shown to fail at 330 seconds

Run on 2026-12-03 on a local machine with `SAMPLING_INTERVAL_SECONDS=330`: both AC-01 tests
failed, each on a spacing 30 seconds away from 300 where 10 is allowed.

## Differences from main at 767d657 (General Rule 9)

None found in the files Part 2 owns.
