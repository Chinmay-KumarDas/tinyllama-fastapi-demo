import os
import uuid
import json
from typing import List
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import requests
from dotenv import load_dotenv

# Load env
load_dotenv()

# FastAPI app
app = FastAPI()

# Config
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

UPLOAD_DIR = "uploadedFiles"
CHAT_DIR = "chats"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CHAT_DIR, exist_ok=True)


# ==============================
# MODELS
# ==============================
class PromptRequest(BaseModel):
    prompt: str
    model: str = "tinyllama"


class QueryDocRequest(BaseModel):
    prompt: str
    filename: str
    model: str = "tinyllama"


class MessageRequest(BaseModel):
    message: str
    model: str = "tinyllama"


class ChatMessage(BaseModel):
    role: str
    content: str


# ==============================
# ROUTES
# ==============================

@app.get("/")
def health():
    return {"status": "ok", "ollama_host": OLLAMA_HOST}


# ---- Upload & List Files ----
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    filepath = os.path.join(UPLOAD_DIR, file.filename)
    with open(filepath, "wb") as f:
        f.write(await file.read())
    return {"status": "uploaded", "filename": file.filename}


@app.get("/files")
def list_files():
    return {"files": os.listdir(UPLOAD_DIR)}


# ---- Single Prompt ----
@app.post("/generate")
def generate(req: PromptRequest):
    response = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={"model": req.model, "prompt": req.prompt, "stream": False},
    )
    return response.json()


# ---- Query a Document ----
@app.post("/query-doc")
def query_doc(req: QueryDocRequest):
    filepath = os.path.join(UPLOAD_DIR, req.filename)
    if not os.path.exists(filepath):
        return {"error": "file not found"}

    with open(filepath, "r", errors="ignore") as f:
        context = f.read()

    response = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={
            "model": req.model,
            "prompt": f"Context: {context}\n\nQuestion: {req.prompt}",
            "stream": False,
        },
    )
    return response.json()


# ---- Chats ----
@app.get("/chats")
def list_chats():
    return {"chats": os.listdir(CHAT_DIR)}


@app.get("/chats/{chat_id}", response_model=List[ChatMessage])
def get_chat(chat_id: str):
    filepath = os.path.join(CHAT_DIR, chat_id)
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r") as f:
        data = json.load(f)
    # Ensure it matches ChatMessage format
    return [ChatMessage(**msg) for msg in data]


@app.post("/chats/{chat_id}/message")
def add_message(chat_id: str, req: MessageRequest):
    filepath = os.path.join(CHAT_DIR, chat_id)

    # Load or create chat history
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            history = json.load(f)
    else:
        history = []

    history.append({"role": "user", "content": req.message})

    # Call Ollama
    response = requests.post(
        f"{OLLAMA_HOST}/api/chat",
        json={"model": req.model, "messages": history, "stream": False},
    )

    data = response.json()
    ai_msg = data.get("message", {}).get("content", "")
    history.append({"role": "assistant", "content": ai_msg})

    with open(filepath, "w") as f:
        json.dump(history, f, indent=2)

    return {"reply": ai_msg, "chat_id": chat_id}


@app.post("/chats/new")
def create_chat():
    chat_id = f"{uuid.uuid4().hex}.json"
    filepath = os.path.join(CHAT_DIR, chat_id)
    with open(filepath, "w") as f:
        json.dump([], f)
    return {"chat_id": chat_id}
