from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .ai import (
    analyze_with_ollama,
    chat_with_ollama,
    extractive_summary,
    local_analysis,
    local_chat,
    summarize_with_ollama,
)
from .models import (
    AnalyzeRequest,
    AnalyzeResponse,
    ChatRequest,
    ChatResponse,
    SummarizeRequest,
    SummarizeResponse,
)

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"

app = FastAPI(
    title="MindMesh AI",
    version="2.0.0",
    description="Local-first AI knowledge operating system with a static GitHub Pages mode.",
)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "app": "MindMesh AI", "version": "2.0.0"}


@app.post("/api/summarize", response_model=SummarizeResponse)
async def summarize(request: SummarizeRequest) -> SummarizeResponse:
    try:
        summary, model = await summarize_with_ollama(request.text, request.language, request.max_points)
        return SummarizeResponse(summary=summary, provider="ollama", model=model)
    except Exception:
        return SummarizeResponse(summary=extractive_summary(request.text, request.max_points), provider="local-fallback")


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    try:
        payload, _ = await analyze_with_ollama(request.title, request.text)
        return AnalyzeResponse(**payload, provider="ollama")
    except Exception:
        return AnalyzeResponse(**local_analysis(request.text), provider="local-fallback")


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    history = [message.model_dump() for message in request.history]
    try:
        answer, model = await chat_with_ollama(request.question, request.context, history)
        return ChatResponse(answer=answer, provider="ollama", model=model)
    except Exception:
        return ChatResponse(answer=local_chat(request.question, request.context), provider="local-fallback")


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


app.mount("/assets", StaticFiles(directory=WEB_DIR / "assets"), name="assets")
app.mount("/data", StaticFiles(directory=WEB_DIR / "data"), name="data")
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
