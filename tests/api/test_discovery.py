"""Pod interface discovery (openapi x-phase 3): GET /v1/meta, GET /v1/me and GET /v1/test/clock."""

import os
from collections.abc import Iterator

import pytest

from app import config
from app.main import create_app
from tests.api.conftest import ApiClient
from tests.part1.conftest import fake_clock as fake_clock  # noqa: F401 (seeded needs it)
from tests.part1.conftest import seeded as seeded  # the seeded api_key rows (rev-1, viewer-1)


@pytest.fixture
def client(seeded: None) -> Iterator[ApiClient]:
    with ApiClient(create_app()) as api_client:
        yield api_client


def test_meta_needs_no_key_and_describes_the_deployment(
    client: ApiClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APP_VERSION", "abc1234")
    response = client.get("/v1/meta")
    assert response.status_code == 200
    assert response.json() == {
        "interface_version": "1.0.0-draft",
        "phases": [3, 4, 5],
        "test_routes": True,
        "build": "abc1234",
    }


def test_meta_reports_build_unknown_and_test_routes_off_outside_test(
    client: ApiClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("APP_VERSION", raising=False)
    monkeypatch.setenv("ENVIRONMENT", "production")
    body = client.get("/v1/meta").json()
    assert body["test_routes"] is False
    assert body["build"] == "unknown"
    assert config.is_test_environment() is False


def test_me_returns_the_identity_behind_each_key(client: ApiClient) -> None:
    reviewer = client.get("/v1/me", headers={"Authorization": f"Bearer {_key('REVIEWER_KEY')}"})
    assert reviewer.status_code == 200
    assert reviewer.json() == {"actor_id": "rev-1", "role": "reviewer", "system_id": None}
    viewer = client.get("/v1/me", headers={"Authorization": f"Bearer {_key('VIEWER_KEY')}"})
    assert viewer.json() == {"actor_id": "viewer-1", "role": "viewer", "system_id": None}


def test_me_without_a_valid_key_is_401(client: ApiClient) -> None:
    assert client.get("/v1/me").status_code == 401
    bad = client.get("/v1/me", headers={"Authorization": "Bearer not-a-key"})
    assert bad.status_code == 401
    assert bad.json()["error_code"] == "MISSING_OR_INVALID_KEY"


def test_test_clock_reads_the_simulated_time_for_readers_in_test(client: ApiClient) -> None:
    response = client.get("/v1/test/clock", headers=_auth("VIEWER_KEY"))
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"simulated_time", "offset_seconds"}
    assert body["simulated_time"].endswith("Z")
    assert body["offset_seconds"] == 0


def test_test_clock_is_404_outside_test(client: ApiClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENVIRONMENT", "production")
    assert client.get("/v1/test/clock", headers=_auth("REVIEWER_KEY")).status_code == 404


def test_system_prefix_routes_project_endpoints_without_touching_harness(client: ApiClient) -> None:
    assert client.get("/system/v1/meta").status_code == 200
    assert client.get("/system/v1/events").status_code == 401
    assert client.get("/system/test").status_code == 200


def _key(name: str) -> str:
    return os.environ[name]


def _auth(name: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {_key(name)}"}
