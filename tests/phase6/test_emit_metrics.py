"""The emitter (Phase 6 Part 2 Rule 1): interval, injected sleep, the key and when it stops."""

import json
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest

from tools import emit_metrics

KEY = "emitter-test-key-3f9a"
NOW = datetime(2026, 9, 27, 10, 5, tzinfo=UTC)
SAMPLE = {"system_id": "sys-42", "metric_name": "accuracy", "metric_type": "performance"}


@pytest.fixture(autouse=True)
def environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("INGEST_KEY", KEY)
    monkeypatch.delenv("SAMPLING_INTERVAL_SECONDS", raising=False)


def service(
    handler: Callable[[httpx.Request], httpx.Response] | None = None,
) -> tuple[httpx.Client, list[httpx.Request]]:
    """An httpx client whose requests are recorded and answered in-process."""
    seen: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if handler is not None:
            return handler(request)
        return httpx.Response(201, json={"sample_id": f"smp-{len(seen)}"})

    client = httpx.Client(transport=httpx.MockTransport(answer), base_url="http://service")
    return client, seen


def samples(count: int) -> list[dict[str, object]]:
    return [{**SAMPLE, "value": 1} for _ in range(count)]


def run(
    client: httpx.Client, count: int = 3, interval: int | None = None
) -> tuple[list[float], list[str]]:
    waits: list[float] = []
    lines: list[str] = []
    emit_metrics.emit(
        client,
        samples(count),
        sleep=waits.append,
        now=lambda: NOW,
        interval=interval,
        report=lines.append,
    )
    return waits, lines


def test_it_waits_300_seconds_between_posts_by_default() -> None:
    client, seen = service()
    waits, _ = run(client)
    assert waits == [300, 300]
    assert len(seen) == 3


def test_the_interval_comes_from_the_setting_or_the_argument(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SAMPLING_INTERVAL_SECONDS", "60")
    assert run(service()[0])[0] == [60, 60]
    assert run(service()[0], interval=7)[0] == [7, 7]


@pytest.mark.parametrize("raw", ["0", "-5", "five"])
def test_a_bad_interval_setting_stops_before_any_post(
    raw: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("SAMPLING_INTERVAL_SECONDS", raw)
    client, seen = service()
    with pytest.raises(emit_metrics.EmitError, match="SAMPLING_INTERVAL_SECONDS"):
        run(client)
    assert seen == []


def test_each_post_is_the_contract_request(tmp_path: Path) -> None:
    path = tmp_path / "samples.json"
    path.write_text(
        '[{"system_id": "sys-42", "metric_name": "accuracy", "metric_type": "performance",'
        ' "value": 0.30},'
        ' {"system_id": "sys-42", "metric_name": "accuracy", "metric_type": "performance",'
        ' "value": 0.9, "timestamp": "2026-01-02T03:04:05Z"}]',
        encoding="utf-8",
    )
    client, seen = service()
    emit_metrics.emit(
        client,
        emit_metrics.load_samples(path),
        sleep=lambda _: None,
        now=lambda: NOW,
        report=lambda _: None,
    )
    first, second = seen
    assert (first.method, first.url.path) == ("POST", "/v1/metrics")
    assert first.headers["Authorization"] == f"Bearer {KEY}"
    assert first.headers["Content-Type"] == "application/json"
    assert b'"value": 0.30,' in first.content  # the file's digits, as a JSON number
    assert json.loads(first.content) == {
        **SAMPLE,
        "value": 0.3,
        "timestamp": "2026-09-27T10:05:00Z",
    }
    assert json.loads(second.content)["timestamp"] == "2026-01-02T03:04:05Z"


@pytest.mark.parametrize("status", [400, 401, 403])
def test_a_refusal_stops_the_emitter_with_a_clear_message(status: int) -> None:
    # The answer echoes the header, to show that even then the key is not repeated.
    client, seen = service(
        lambda request: httpx.Response(status, text=f"refused {request.headers['Authorization']}")
    )
    with pytest.raises(emit_metrics.EmitError) as stopped:
        run(client)
    assert str(status) in str(stopped.value)
    assert KEY not in str(stopped.value)
    assert len(seen) == 1  # nothing is retried and no later sample is sent


def test_a_missing_key_stops_before_any_post(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("INGEST_KEY")
    client, seen = service()
    with pytest.raises(emit_metrics.EmitError, match="INGEST_KEY"):
        run(client)
    assert seen == []


@pytest.mark.parametrize("key", ["secret\nvalue", "secret-vàlue", " secret-value "])
def test_an_unsendable_key_is_refused_without_being_quoted(
    key: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("INGEST_KEY", key)
    client, seen = service()
    with pytest.raises(emit_metrics.EmitError) as stopped:
        run(client)
    assert "secret" not in str(stopped.value)
    assert seen == []


@pytest.mark.parametrize("status", [201, 401])
def test_the_command_line_never_prints_the_key(
    status: int,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = tmp_path / "samples.json"
    path.write_text(json.dumps(samples(1)), encoding="utf-8")
    client, _ = service(lambda _: httpx.Response(status, json={"sample_id": "smp-1"}))
    monkeypatch.setattr(httpx, "Client", lambda **_: client)
    assert emit_metrics.main([str(path)]) == (0 if status == 201 else 1)
    output = capsys.readouterr()
    assert str(status) in output.out + output.err
    assert KEY not in output.out + output.err


def test_the_key_cannot_be_given_as_an_argument(tmp_path: Path) -> None:
    with pytest.raises(SystemExit):
        emit_metrics.main([str(tmp_path / "samples.json"), "--key", KEY])


@pytest.mark.parametrize(
    "text",
    ["not json", "{}", "[]", "[1]", '[{"system_id": "sys-42"}]'],
)
def test_a_bad_samples_file_stops_with_a_message(
    text: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "samples.json"
    path.write_text(text, encoding="utf-8")
    assert emit_metrics.main([str(path)]) == 1
    assert "emit_metrics stopped" in capsys.readouterr().err
