"""Application factory: ingestion, events, ledger, webhooks, health, UI and test-only routes."""

from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.types import ASGIApp, Receive, Scope, Send

from app import config, deadlines, errors, observability
from app.api import (
    discovery_routes,
    disposition_routes,
    erasure_routes,
    harness_routes,
    health_routes,
    ingestion_routes,
    ledger_routes,
    ops_routes,
    report_routes,
    test_routes,
    webhook_routes,
)

_STATIC_DIR = Path(__file__).resolve().parent / "static"
_ROOT = Path(__file__).resolve().parent.parent
_POD_SPEC = _ROOT / "pod_spec.txt"
_SYSTEM_PROJECT_PREFIXES = ("/system/v1/", "/system/healthz", "/system/livez")


class _SystemPrefixMiddleware:
    """Allow cross-team testers whose target_url is `.../system` to call project routes at
    `.../system/v1/*`, `.../system/healthz`, and `.../system/livez` without affecting
    `.../system/test/*`."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http":
            path: str = scope.get("path", "")
            if path.startswith(_SYSTEM_PROJECT_PREFIXES) or path == "/system/v1":
                scope = dict(scope)
                scope["path"] = path[len("/system") :]
                raw_path: Any = scope.get("raw_path")
                if isinstance(raw_path, bytes) and raw_path.startswith(b"/system"):
                    scope["raw_path"] = raw_path[len(b"/system") :]
        await self.app(scope, receive, send)


def create_app() -> FastAPI:
    # DEADLINE_CALENDAR and DEADLINE_HOLIDAYS: a bad value stops start-up (Phase 4 spec 8).
    deadlines.current_calendar()
    config.escalation_percentages()  # the same for a bad ESCALATION_PERCENTAGES (Part 3)
    config.check_ledger_ops_settings()  # and the Phase 5 Part 3 settings (decision 302)
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.include_router(ingestion_routes.router)
    app.include_router(ledger_routes.router)
    app.include_router(webhook_routes.router)
    app.include_router(disposition_routes.router)
    app.include_router(report_routes.router)
    app.include_router(erasure_routes.router)
    app.include_router(discovery_routes.router)
    app.include_router(health_routes.router)
    app.include_router(test_routes.router)
    app.include_router(ops_routes.router)
    # Staff autograder bases: .../system and .../tester (+ /test/setup|run|report).
    app.include_router(harness_routes.build_router("system"), prefix="/system")
    app.include_router(harness_routes.build_router("tester"), prefix="/tester")

    @app.get("/pod_spec.txt", response_class=PlainTextResponse)
    def pod_spec() -> PlainTextResponse:
        if not _POD_SPEC.is_file():
            return PlainTextResponse("pod_spec.txt missing from deploy image\n", status_code=404)
        return PlainTextResponse(_POD_SPEC.read_text(encoding="utf-8"))

    @app.get("/")
    def ui_home() -> RedirectResponse:
        return RedirectResponse(url="/ui/", status_code=307)

    # html=True so /ui/ serves index.html and relative ./app.css resolves under /ui/.
    app.mount("/ui", StaticFiles(directory=_STATIC_DIR, html=True), name="ui")

    errors.install(app)
    # Outermost, so the request log line also covers the 500 body from errors.install.
    app.add_middleware(observability.RequestLogMiddleware)
    origins = config.cors_origins()
    if origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_methods=["*"],
            allow_headers=["*"],
            # The console's submission view reads the report hash from another origin.
            expose_headers=["ETag", "X-Report-Id", "X-Report-Version", "X-Report-Sha256"],
        )
    observability.configure_logging(config.log_level())
    app.add_middleware(_SystemPrefixMiddleware)
    return app


app = create_app()
