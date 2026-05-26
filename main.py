"""FastAPI server for the form-building agent.

Run with: uvicorn main:app --reload

Endpoints:
    GET  /            health check
    POST /generate    { "goal": "..." } → runs the agent, returns form URLs + trace
"""

from dotenv import load_dotenv
load_dotenv()  # must run before importing modules that read env vars

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent.orchestrator import run_agent


app = FastAPI(title="Form Agent", version="0.1.0")

# Permissive CORS so a browser frontend can hit it later
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    goal: str = Field(..., min_length=5, description="What kind of form to build")


class GenerateResponse(BaseModel):
    final: str
    trace: list[dict]


@app.get("/")
def health():
    return {"status": "ok", "service": "form-agent"}


@app.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    try:
        return run_agent(req.goal)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {e}")