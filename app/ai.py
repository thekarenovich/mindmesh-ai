from __future__ import annotations

import json
import os
import re
from collections import Counter
from typing import Any

import httpx

STOP_WORDS = {
    "this", "that", "with", "from", "have", "will", "your", "into", "about", "there", "their",
    "which", "what", "when", "where", "для", "как", "что", "это", "или", "при", "так", "его",
    "она", "они", "была", "были", "есть", "этот", "того", "մի", "որ", "և", "այս", "համար",
}


def tokenize(text: str) -> list[str]:
    return re.findall(r"[\wА-Яа-яЁё-]{3,}", text.lower())


def extract_keywords(text: str, limit: int = 8) -> list[str]:
    counts = Counter(word for word in tokenize(text) if word not in STOP_WORDS and len(word) > 4)
    return [word for word, _ in counts.most_common(limit)]


def extractive_summary(text: str, max_points: int = 5) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if len(s.strip()) >= 25]
    if not sentences:
        return clean[:700]
    frequencies = Counter(word for word in tokenize(clean) if word not in STOP_WORDS)
    scored: list[tuple[float, int, str]] = []
    for index, sentence in enumerate(sentences):
        tokens = tokenize(sentence)
        score = sum(frequencies[token] for token in tokens) / max(len(tokens), 1)
        score *= 1.1 if index < 2 else 1.0
        scored.append((score, index, sentence))
    chosen = sorted(sorted(scored, reverse=True)[:max_points], key=lambda item: item[1])
    return "\n".join(f"• {sentence}" for _, _, sentence in chosen)


def local_analysis(text: str) -> dict[str, Any]:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    action_pattern = re.compile(r"\b(todo|must|need to|should|follow up|action|сделать|нужно|должен|задача)\b", re.I)
    actions = [s for s in sentences if action_pattern.search(s)][:6]
    questions = [s for s in sentences if s.endswith("?")][:5]
    if not questions:
        tags = extract_keywords(text, 3)
        questions = [f"How does {tag} connect to the main idea?" for tag in tags]
    positive = len(re.findall(r"\b(good|great|success|improve|positive|excellent|успех|хорош|улучш)\w*", text, re.I))
    negative = len(re.findall(r"\b(bad|risk|problem|fail|negative|issue|ошиб|проблем|риск)\w*", text, re.I))
    sentiment = "positive" if positive > negative else "negative" if negative > positive else "neutral"
    words = tokenize(text)
    average_sentence = len(words) / max(len(sentences), 1)
    readability = max(20, min(98, round(100 - max(0, average_sentence - 12) * 2.2)))
    return {
        "summary": extractive_summary(text),
        "tags": extract_keywords(text),
        "action_items": actions,
        "questions": questions,
        "sentiment": sentiment,
        "readability_score": readability,
    }


async def _ollama_generate(prompt: str) -> tuple[str, str]:
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(
            f"{base_url}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False, "options": {"temperature": 0.25}},
        )
        response.raise_for_status()
        return response.json()["response"].strip(), model


async def summarize_with_ollama(text: str, language: str, max_points: int) -> tuple[str, str]:
    prompt = (
        "Summarize the note as accurate bullet points. "
        f"Use the note language ({language}), no more than {max_points} bullets, and never invent facts.\n\nNOTE:\n{text}"
    )
    return await _ollama_generate(prompt)


async def analyze_with_ollama(title: str, text: str) -> tuple[dict[str, Any], str]:
    prompt = f"""Analyze this note. Return ONLY valid JSON with keys summary (string), tags (array of max 8 strings),
action_items (array), questions (array), sentiment (positive|neutral|negative), readability_score (integer 0-100).
Do not use markdown fences and do not invent facts.
TITLE: {title}\nNOTE:\n{text}"""
    raw, model = await _ollama_generate(prompt)
    payload = json.loads(raw.strip().removeprefix("```json").removesuffix("```").strip())
    return payload, model


async def chat_with_ollama(question: str, context: str, history: list[dict[str, str]]) -> tuple[str, str]:
    transcript = "\n".join(f"{item['role'].upper()}: {item['content']}" for item in history[-8:])
    prompt = f"""You are MindMesh Copilot. Answer only from the supplied knowledge-base context.
If context is insufficient, clearly say so. Be concise, structured and cite note titles when visible.
CONTEXT:\n{context or 'No context supplied.'}\n\nRECENT CHAT:\n{transcript}\n\nQUESTION: {question}"""
    return await _ollama_generate(prompt)


def local_chat(question: str, context: str) -> str:
    if not context.strip():
        return "I do not have enough knowledge-base context yet. Add notes or select relevant notes first."
    keywords = set(extract_keywords(question, 10))
    chunks = [chunk.strip() for chunk in re.split(r"\n(?=## )", context) if chunk.strip()]
    ranked = sorted(
        chunks,
        key=lambda chunk: len(keywords.intersection(tokenize(chunk))),
        reverse=True,
    )
    selected = ranked[:3]
    answer = extractive_summary(" ".join(selected), 4)
    return f"Based on your knowledge base:\n{answer}"
