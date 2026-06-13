"""
Local LLM API Wrapper
=====================
A production-ready FastAPI wrapper around a locally running Ollama LLM.
Exposes three endpoints: /health, /chat, and /summarize.

Author  : niazi
Stack   : Python · FastAPI · Ollama · Mistral
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security.api_key import APIKeyHeader
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import time
import logging
import os
from dotenv import load_dotenv

# ── Environment ────────────────────────────────────────────────────────────────
load_dotenv()

# ── App setup ──────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Local LLM API",
    description=(
        "A lightweight REST API wrapper around a locally running Ollama model. "
        "Supports chat, summarization, and health monitoring — all running on-device."
    ),
    version="1.0.0",
)

# Allow browser-based clients to reach the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Config ─────────────────────────────────────────────────────────────────────
OLLAMA_URL = "http://localhost:11434/api/generate"
API_KEY    = os.getenv("API_KEY", "my-secret-key")

# ── Auth ───────────────────────────────────────────────────────────────────────
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def verify_key(key: str = Depends(api_key_header)) -> str:
    """Reject any request that does not carry the correct API key."""
    if key != API_KEY:
        logger.warning("Rejected request — invalid API key")
        raise HTTPException(status_code=403, detail="Invalid API key.")
    return key


# ── Request / Response schemas ─────────────────────────────────────────────────
class Prompt(BaseModel):
    text: str
    model: str = "mistral"

    model_config = {
        "json_schema_extra": {
            "examples": [{"text": "What is machine learning?", "model": "mistral"}]
        }
    }


class ChatResponse(BaseModel):
    response: str
    model: str
    latency_s: float


class SummarizeResponse(BaseModel):
    summary: str
    model: str
    latency_s: float


class HealthResponse(BaseModel):
    status: str
    ollama_reachable: bool


# ── Ollama helper ──────────────────────────────────────────────────────────────
def call_ollama(prompt: str, model: str) -> tuple[str, float]:
    """
    Send a prompt to the local Ollama server and return
    (response_text, elapsed_seconds).
    """
    payload = {"model": model, "prompt": prompt, "stream": False}
    start   = time.time()

    try:
        res = requests.post(OLLAMA_URL, json=payload, timeout=300)
        res.raise_for_status()
    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Ollama server is not reachable. Make sure it is running on port 11434.",
        )
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504, detail="Ollama request timed out.")

    elapsed = round(time.time() - start, 2)
    logger.info("Model=%s  latency=%.2fs", model, elapsed)
    return res.json()["response"], elapsed


# ── Endpoints ──────────────────────────────────────────────────────────────────
@app.get("/health", response_model=HealthResponse, tags=["Monitoring"])
def health() -> HealthResponse:
    """
    Quick liveness check.
    Also pings Ollama so you know whether the model server is up.
    """
    try:
        requests.get("http://localhost:11434", timeout=3)
        ollama_ok = True
    except Exception:
        ollama_ok = False

    return HealthResponse(status="ok", ollama_reachable=ollama_ok)


@app.post(
    "/chat",
    response_model=ChatResponse,
    dependencies=[Depends(verify_key)],
    tags=["Inference"],
)
def chat(body: Prompt) -> ChatResponse:
    """
    Send any free-form prompt to the local LLM and receive a response.
    Requires a valid X-API-Key header.
    """
    reply, latency = call_ollama(body.text, body.model)
    return ChatResponse(response=reply, model=body.model, latency_s=latency)


@app.post(
    "/summarize",
    response_model=SummarizeResponse,
    dependencies=[Depends(verify_key)],
    tags=["Inference"],
)
def summarize(body: Prompt) -> SummarizeResponse:
    """
    Summarize a long piece of text into a concise paragraph.
    Requires a valid X-API-Key header.
    """
    prompt           = f"Summarize the following text clearly and concisely:\n\n{body.text}"
    summary, latency = call_ollama(prompt, body.model)
    return SummarizeResponse(summary=summary, model=body.model, latency_s=latency)
