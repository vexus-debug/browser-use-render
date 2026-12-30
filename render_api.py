import hmac
import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from browser_use import Agent

app = FastAPI(
    title="Browser Use Task API",
    version="1.0.0",
    description="A small authenticated HTTP wrapper around the Browser Use Python agent.",
)
bearer = HTTPBearer(auto_error=False)


class TaskRequest(BaseModel):
    task: str = Field(min_length=1, max_length=4000)


def require_api_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> None:
    expected = os.getenv("API_AUTH_TOKEN")
    if not expected:
        raise HTTPException(status_code=503, detail="API_AUTH_TOKEN is not configured")
    supplied = credentials.credentials if credentials else ""
    if not hmac.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing bearer token")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tasks", dependencies=[Depends(require_api_token)])
def run_task(payload: TaskRequest):
    if not os.getenv("BROWSER_USE_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="BROWSER_USE_API_KEY is not configured on the hosting service",
        )
    try:
        result = Agent(payload.task).run_sync()
        return {"status": "completed", "result": str(result)}
    except Exception as exc:
        # Do not expose credentials or full internal tracebacks to API callers.
        raise HTTPException(status_code=502, detail=f"Browser task failed: {type(exc).__name__}") from exc
