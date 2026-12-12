from fastapi import FastAPI
from pydantic import BaseModel, Field

from guard.detectors import detect

app = FastAPI(title="BFSI Guardrail Service", version="0.1.0-day1")


class GuardRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)
    text: str = Field(max_length=10000)


@app.get("/")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "BFSI Guardrail Service"}


@app.post("/guard")
def guard_endpoint(request: GuardRequest) -> dict:
    findings = detect(request.text)
    return {
        "action": "allow",
        "masked": request.text,
        "findings": findings,
        "rule_version": "day1-stub",
        "reason": "Detector integration stub; decision policy is not implemented yet",
    }
