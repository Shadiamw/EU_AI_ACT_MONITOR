"""GET /v1/meta and GET /v1/me: the pod interface's discovery operations (openapi x-phase 3).

GET /v1/meta has no authentication: it tells a harness the interface version, the phases this
deployment provides, whether the test routes are on, and the build. GET /v1/me returns the
identity behind the presented key (actor_id, role, system_id), so a test can check that its own
reads are attributed to it (AC-15). Roles are written as the interface names them: system,
viewer, reviewer.
"""

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app import config
from app.auth import Principal, require

router = APIRouter()
Caller = Annotated[Principal, Depends(require("SYSTEM", "REVIEWER", "VIEWER"))]

INTERFACE_VERSION = "1.0.0-draft"
PHASES = [3, 4, 5]


@router.get("/v1/meta")
def get_meta() -> JSONResponse:
    return JSONResponse(
        {
            "interface_version": INTERFACE_VERSION,
            "phases": PHASES,
            "test_routes": config.is_test_environment(),
            "build": config.app_version() or "unknown",
        }
    )


@router.get("/v1/me")
def get_me(principal: Caller) -> JSONResponse:
    return JSONResponse(
        {
            "actor_id": principal.actor_id,
            "role": principal.role.lower(),
            "system_id": principal.system_id,
        }
    )
