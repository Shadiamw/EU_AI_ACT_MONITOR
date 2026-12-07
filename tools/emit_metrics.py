"""The test model of AC-01: push metric samples to POST /v1/metrics at the sampling interval.

    INGEST_KEY=... python tools/emit_metrics.py samples.json --base-url http://127.0.0.1:8000

The samples file is a JSON array. Each item has system_id, metric_name, metric_type and value,
and may have a timestamp; without one, the sample is stamped with the time it is sent. The
emitter waits SAMPLING_INTERVAL_SECONDS (default 300) between posts. The key is read from the
INGEST_KEY environment variable only and is never printed. See docs/metric_collection.md.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Protocol

import httpx

DEFAULT_INTERVAL = 300
REQUIRED_FIELDS = ("system_id", "metric_name", "metric_type", "value")
_VALUE = "__VALUE__"


class EmitError(Exception):
    """Why the emitter stopped. The message never holds the key."""


class Client(Protocol):
    """What the emitter needs of an httpx client (httpx.Client, or a test's ASGI client)."""

    def request(
        self, method: str, url: str, *, headers: dict[str, str], content: str
    ) -> httpx.Response: ...


@dataclass(frozen=True)
class Sent:
    status: int  # 201 stored, 200 duplicate
    sample_id: str


def utc_now() -> datetime:
    """The emitter's own wall clock. It is a client, so the service's clock is not its."""
    return datetime.now(UTC)


def interval_seconds() -> int:
    """SAMPLING_INTERVAL_SECONDS, the setting that also seeds sys-42's interval."""
    raw = os.environ.get("SAMPLING_INTERVAL_SECONDS") or str(DEFAULT_INTERVAL)
    try:
        value = int(raw)
    except ValueError:
        value = 0
    if value < 1:
        raise EmitError("SAMPLING_INTERVAL_SECONDS must be a whole number of at least 1")
    return value


def ingest_key() -> str:
    key = os.environ.get("INGEST_KEY", "")
    if not key:
        raise EmitError("the INGEST_KEY environment variable is required")
    # Refused here because an HTTP library's own error would quote the header, key included.
    if not (key.isascii() and key.isprintable()) or key != key.strip():
        raise EmitError("INGEST_KEY holds characters that cannot be sent in a header")
    return key


def load_samples(path: Path) -> list[dict[str, Any]]:
    try:
        samples = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
    except (OSError, ValueError) as exc:
        raise EmitError(f"cannot read {path}: {exc}") from None
    if not isinstance(samples, list) or not samples:
        raise EmitError(f"{path} must hold a non-empty JSON array of samples")
    for number, sample in enumerate(samples, start=1):
        if not isinstance(sample, dict):
            raise EmitError(f"sample {number} is not a JSON object")
        missing = [field for field in REQUIRED_FIELDS if field not in sample]
        if missing:
            raise EmitError(f"sample {number} lacks {', '.join(missing)}")
        value = sample["value"]
        if isinstance(value, bool) or not isinstance(value, int | Decimal):
            raise EmitError(f"sample {number}: value must be a JSON number")
    return samples


def body(sample: dict[str, Any], now: Callable[[], datetime]) -> str:
    """The contract's request body, with the value's digits kept as the file wrote them."""
    timestamp = sample.get("timestamp") or now().astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    fields = {
        "system_id": sample["system_id"],
        "metric_name": sample["metric_name"],
        "metric_type": sample["metric_type"],
        "value": _VALUE,
        "timestamp": timestamp,
    }
    # json cannot write a Decimal as a number, so the value goes in as text afterwards.
    return json.dumps(fields, default=str).replace(
        f'"value": "{_VALUE}"', f'"value": {sample["value"]}'
    )


def post(client: Client, key: str, content: str) -> Sent:
    try:
        response = client.request(
            "POST",
            "/v1/metrics",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            content=content,
        )
    except httpx.HTTPError as exc:
        raise EmitError(f"the request failed: {type(exc).__name__}") from None
    if response.status_code not in (200, 201):
        detail = response.text[:300].replace(key, "<key>")
        raise EmitError(f"the service answered {response.status_code}: {detail}")
    try:
        sample_id = response.json()["sample_id"]
    except (ValueError, KeyError, TypeError):
        raise EmitError(f"the {response.status_code} answer holds no sample_id") from None
    return Sent(response.status_code, str(sample_id))


def emit(
    client: Client,
    samples: Sequence[dict[str, Any]],
    *,
    sleep: Callable[[float], object] = time.sleep,
    now: Callable[[], datetime] = utc_now,
    interval: int | None = None,
    report: Callable[[str], object] = print,
) -> list[Sent]:
    """Post each sample once, waiting the interval between posts. Raises EmitError on the
    first answer that is not 200 or 201, so a refused key or a bad sample is never retried."""
    key = ingest_key()
    wait = interval_seconds() if interval is None else interval
    sent: list[Sent] = []
    for number, sample in enumerate(samples, start=1):
        if sent:
            sleep(wait)
        result = post(client, key, body(sample, now))
        sent.append(result)
        report(f"sample {number}/{len(samples)}: {result.status} {result.sample_id}")
    return sent


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Push metric samples at the sampling interval.")
    parser.add_argument("samples", type=Path, help="JSON file holding an array of samples")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    args = parser.parse_args(argv)
    try:
        samples = load_samples(args.samples)
        with httpx.Client(base_url=args.base_url, timeout=30.0) as client:
            emit(client, samples)
    except EmitError as exc:
        print(f"emit_metrics stopped: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("emit_metrics stopped by the user", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
