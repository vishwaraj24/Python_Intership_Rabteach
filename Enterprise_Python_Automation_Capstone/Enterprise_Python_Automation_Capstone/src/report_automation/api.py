from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .service import run_report

app = FastAPI(title="Enterprise Report Automation API", version="1.0.0")

class ReportRequest(BaseModel):
    api_url: str | None = Field(default=None, description="Optional JSON API endpoint")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/reports/run")
def create_report(request: ReportRequest):
    try:
        return run_report(api_url=request.api_url) if request.api_url else run_report()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Report generation failed: {exc}")
