from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .agent.dialogue_manager import DialogueManager, analyze_message

app = FastAPI(title="LEXORA AI Support", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

dialogue_manager = DialogueManager()


class MessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    conversation_id: str | None = None
    selected_language: str | None = None
    language: str | None = None


class ResetRequest(BaseModel):
    conversation_id: str = Field(min_length=1, max_length=128)


@app.get("/")
def root() -> dict[str, str]:
    return {"name": "LEXORA AI", "message": "Regex-based customer support API"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/predict")
def predict(request: MessageRequest) -> dict[str, object]:
    conversation_id = request.conversation_id or str(uuid4())
    selected_language = request.selected_language or request.language
    return dialogue_manager.respond(
        conversation_id,
        request.message,
        selected_language,
    )


@app.post("/api/v1/nlp/analyze")
def analyze(request: MessageRequest) -> dict[str, object]:
    result = analyze_message(request.message)
    return {**result, "conversation_id": request.conversation_id}


@app.post("/api/v1/conversation/reset")
def reset_conversation(request: ResetRequest) -> dict[str, object]:
    dialogue_manager.reset(request.conversation_id)
    return {
        "message": "Conversation reset.",
        "conversation_id": request.conversation_id,
        "reset": True,
    }
