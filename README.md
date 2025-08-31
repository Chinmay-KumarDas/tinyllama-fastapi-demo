# TinyLlama FastAPI Demo (runs locally via Ollama)

This is the simplest possible Python API server that talks to a local LLM (TinyLlama) using [Ollama].
It exposes a `/generate` endpoint you can call from curl, Postman, or your app.

## Prerequisites (Windows 10/11)
1. **Install Python 3.11+** from https://www.python.org/downloads/ — check "Add Python to PATH" during setup.
2. **Install Ollama**:
   - Using winget (Start > type "Terminal", right-click "Run as administrator"):
     ```powershell
     winget install Ollama.Ollama
     ```
   - Or download from https://ollama.com/download
3. **Pull the model** (after install):
   ```powershell
   ollama pull tinyllama
   ```

## Setup
```powershell
cd tinyllama_fastapi_demo
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run the API
In one terminal, make sure Ollama is running (it usually starts automatically). If needed:
```powershell
ollama serve
```

In another terminal (with the venv active), start the API server:
```powershell
uvicorn main:app --reload
```

Open the interactive docs: http://127.0.0.1:8000/docs

## Test with curl
```powershell
curl -X POST "http://127.0.0.1:8000/generate" ^
     -H "Content-Type: application/json" ^
     -d "{\"prompt\": \"Write a haiku about Bengaluru rains\"}"
```

## Files
- `main.py` — FastAPI app that proxies to Ollama’s `/api/generate`.
- `requirements.txt` — Python dependencies.

## Notes
- Set `OLLAMA_HOST` in your environment if Ollama runs on another machine or port (default is `http://localhost:11434`).

## Stop
- Press `Ctrl+C` in the Uvicorn terminal.
- To exit the virtual environment: `deactivate`
