from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import os

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

class GenerateRequest(BaseModel):
    prompt: str
    system: str | None = None
    model: str = "tinyllama"
    temperature: float = 0.7
    max_tokens: int | None = 256

class GenerateResponse(BaseModel):
    text: str

app = FastAPI(
    title="Demo LLM API (TinyLlama via Ollama)",
    version="0.1.0",
    description="A minimal FastAPI server that calls a local TinyLlama model running in Ollama.",
)

@app.get("/health")
def health():
    # Quick check that Ollama is reachable
    try:
        r = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        r.raise_for_status()
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Ollama not reachable: {e}")

@app.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    payload = {
        "model": req.model,
        "prompt": (req.system + "\n\n" if req.system else "") + req.prompt,
        "stream": False,
        "options": {
                "temperature": req.temperature,
        },
    }
    if req.max_tokens is not None:
        # Ollama uses num_predict for max tokens to generate
        payload["options"]["num_predict"] = req.max_tokens

    try:
        r = requests.post(f"{OLLAMA_HOST}/api/generate", json=payload, timeout=120)
        r.raise_for_status()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Ollama error: {e}")

    data = r.json()
    return {"text": data.get("response", "")}
