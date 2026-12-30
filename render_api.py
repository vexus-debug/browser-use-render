import hmac
import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from browser_use import Agent, Browser
from browser_use.llm import ChatAnthropic, ChatGoogle, ChatOpenAI

app = FastAPI(
    title="Self-hosted Browser Use API",
    version="1.1.0",
    description="Runs Browser Use with a locally managed Chromium browser and your own LLM provider.",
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


def make_llm():
    provider = os.getenv("LLM_PROVIDER", "openai").lower()
    model = os.getenv("LLM_MODEL", "gpt-4.1")
    if provider == "openai":
        if not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(status_code=503, detail="Set OPENAI_API_KEY")
        return ChatOpenAI(model, api_key=os.environ["OPENAI_API_KEY"])
    if provider in ("google", "gemini"):
        key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not key:
            raise HTTPException(status_code=503, detail="Set GOOGLE_API_KEY or GEMINI_API_KEY")
        return ChatGoogle(model, api_key=key)
    if provider == "anthropic":
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise HTTPException(status_code=503, detail="Set ANTHROPIC_API_KEY")
        return ChatAnthropic(model, api_key=os.environ["ANTHROPIC_API_KEY"])
    raise HTTPException(status_code=400, detail="LLM_PROVIDER must be openai, google, or anthropic")


@app.get("/health")
def health():
    return {"status": "ok", "browser": "self-hosted chromium", "llm_provider": os.getenv("LLM_PROVIDER", "openai")}


@app.post("/tasks", dependencies=[Depends(require_api_token)])
def run_task(payload: TaskRequest):
    try:
        # Browser("chromium") explicitly selects the local browser, not Browser Use Cloud.
        agent = Agent(task=payload.task, llm=make_llm(), browser=Browser("chromium"))
        result = agent.run_sync()
        return {"status": "completed", "result": str(result)}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Browser task failed: {type(exc).__name__}") from exc
