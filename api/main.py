from fastapi import FastAPI
from pydantic import BaseModel, Field

from guard.pipeline import fail_closed, guard

app = FastAPI(title="BFSI Guardrail Service", version="0.2.0")


class GuardRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)
    text: str = Field(max_length=10000)


@app.get("/")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "BFSI Guardrail Service"}


@app.post("/guard")
def guard_endpoint(request: GuardRequest) -> dict:
    try:
        return guard(request.session_id, request.text)
    except Exception:  # noqa: BLE001
        return fail_closed()
