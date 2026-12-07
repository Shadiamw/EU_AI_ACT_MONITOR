"""AC-01 (REQ-01): one hour of samples at the default 5-minute interval is collected with no gap.

Phase 3 spec, shared rules: sys-42 samples every 300 s; a gap opens after 3 silent intervals.
The hour is simulated: one sample at simulated now, then a 300 s clock advance, twelve times.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

import pytest

from tests.acceptance.api import PERF_METRIC, SYSTEM_ID, Api
from tools import emit_metrics

pytestmark = pytest.mark.integration

INTERVAL = 300
SAMPLES = 12


def test_an_hour_at_the_default_interval_is_collected_without_a_gap(
    api: Api, keys: dict[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The emitter pushes the hour, and its sleep advances the service's own clock.

    HTTP cannot read metric_sample.received_at, so the spacing checked here is that of the
    service's clock between posts; the in-process AC-01 test reads received_at itself.
    """
    monkeypatch.setenv("INGEST_KEY", keys["system"])
    clock_readings = [api.now()]

    def sleep(seconds: float) -> None:
        clock_readings.append(api.advance(int(seconds)))

    sample = {
        "system_id": SYSTEM_ID,
        "metric_name": PERF_METRIC,
        "metric_type": "performance",
        "value": Decimal("0.90"),
    }
    sent = emit_metrics.emit(
        api.http, [sample] * SAMPLES, sleep=sleep, now=lambda: clock_readings[-1]
    )
    assert [s.status for s in sent] == [201] * SAMPLES
    sleep(INTERVAL)  # the last interval of the hour

    for earlier, later in zip(clock_readings, clock_readings[1:], strict=False):
        assert abs(later - earlier - timedelta(seconds=INTERVAL)) <= timedelta(seconds=10)
    assert api.events(type="monitoring_gap") == []
    assert api.events(type="threshold_breach") == []


def test_every_sample_is_stored_once_with_a_distinct_id(api: Api) -> None:
    at = api.now().replace(microsecond=0)
    first = api.ingest(PERF_METRIC, "0.90", at=at)
    second = api.ingest(PERF_METRIC, "0.91", at=at + timedelta(seconds=INTERVAL))
    duplicate = api.ingest(PERF_METRIC, "0.90", at=at)
    assert (first.status_code, second.status_code) == (201, 201)
    assert first.json()["sample_id"] != second.json()["sample_id"]
    # Phase 3 spec 1.4 step 5: a duplicate (same system, metric, timestamp) is 200 with the
    # original sample_id, and creates nothing.
    assert duplicate.status_code == 200, duplicate.text
    assert duplicate.json()["sample_id"] == first.json()["sample_id"]
