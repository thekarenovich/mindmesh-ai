from typing import Literal

from pydantic import BaseModel, Field


class SummarizeRequest(BaseModel):
    text: str = Field(min_length=20, max_length=30_000)
    language: str = Field(default="auto", max_length=20)
    max_points: int = Field(default=5, ge=3, le=10)


class SummarizeResponse(BaseModel):
    summary: str
    provider: str
    model: str | None = None


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=20, max_length=30_000)
    title: str = Field(default="Untitled", max_length=200)


class AnalyzeResponse(BaseModel):
    summary: str
    tags: list[str]
    action_items: list[str]
    questions: list[str]
    sentiment: Literal["positive", "neutral", "negative"]
    readability_score: int = Field(ge=0, le=100)
    provider: str


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=10_000)


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=5_000)
    context: str = Field(default="", max_length=30_000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    answer: str
    provider: str
    model: str | None = None


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=20, max_length=30_000)
    title: str = Field(default="Untitled", max_length=200)


class AnalyzeResponse(BaseModel):
    summary: str
    tags: list[str]
    action_items: list[str]
    questions: list[str]
    sentiment: Literal["positive", "neutral", "negative"]
    readability_score: int = Field(ge=0, le=100)
    provider: str


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=10_000)


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=5_000)
    context: str = Field(default="", max_length=30_000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    answer: str
    provider: str
    model: str | None = None
