# How metrics are collected (REQ-01, AC-01)

## What the service does

The service **receives pushed samples**. A monitored system (or something acting for it) sends
each sample to `POST /v1/metrics` with its own key. The service stores the sample with the time
it received it (`metric_sample.received_at`), checks it against the thresholds and, if samples
stop for too long, opens a `monitoring_gap` event. The service never fetches or pulls a metric.

## What our collection client does

[`tools/emit_metrics.py`](../tools/emit_metrics.py) is our collection client and the test model
of AC-01. It **pushes** the samples of a JSON file at the configured interval.

**Evidently is not integrated.** No Evidently adapter was built, and **no live Evidently service
was connected**. The sample values come from a file.

## Running it

Against a local stack (`docker compose up -d --build --wait`):

```sh
export INGEST_KEY=...        # the SYSTEM key of the system named in the samples
python tools/emit_metrics.py samples.json --base-url http://127.0.0.1:8000
```

`samples.json` is an array. `timestamp` is optional; without it the sample is stamped with the
time it is sent.

```json
[
  {"system_id": "sys-42", "metric_name": "accuracy", "metric_type": "performance", "value": 0.91},
  {"system_id": "sys-42", "metric_name": "accuracy", "metric_type": "performance", "value": 0.90}
]
```

| Behaviour | Detail |
|---|---|
| Interval | `SAMPLING_INTERVAL_SECONDS`, default 300. The same setting seeds sys-42's interval |
| Key | Read from `INGEST_KEY` only. It is not an argument and is never printed |
| Stops | On any answer other than 201 (stored) or 200 (duplicate), including 400, 401 and 403 |
| Retries | None |
| End | After the last sample in the file |

A run of twelve samples takes 55 real minutes at the default interval. Once the emitter stops,
the service opens a gap after three silent intervals; that is the expected behaviour (AC-02).

## How AC-01 is checked

| Test | What it measures |
|---|---|
| `tests/part1/test_ingestion.py::test_ac01_cadence_twelve_samples_no_gap` | Runs the emitter for twelve samples with `sleep` advancing a fake clock, reads `received_at` from the database, and checks 300 ± 10 seconds between values and no gap |
| `tests/acceptance/test_ac01_ingest.py::test_an_hour_at_the_default_interval_is_collected_without_a_gap` | The same hour over HTTP, with `sleep` advancing the service's clock. Checks 201 for every post, the clock spacing and no gap. It cannot see `received_at` |

The hour is **simulated** in both. Neither is evidence of an hour of real elapsed collection.
