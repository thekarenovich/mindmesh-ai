from __future__ import annotations

import argparse
import json
import random
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

COLLECTIONS = {
    "AI Product": ["RAG", "agents", "evaluation", "prompt engineering", "local AI", "guardrails"],
    "Machine Learning": ["embeddings", "classification", "clustering", "feature engineering", "MLOps", "datasets"],
    "Backend Architecture": ["FastAPI", "async Python", "caching", "observability", "API design", "security"],
    "UX Research": ["interviews", "onboarding", "accessibility", "design systems", "usability", "personas"],
    "Product Management": ["roadmap", "metrics", "experiments", "discovery", "prioritization", "retention"],
    "Career & Portfolio": ["case study", "GitHub", "technical writing", "interview", "demo", "personal brand"],
    "Research Library": ["papers", "literature review", "hypotheses", "evidence", "citations", "methodology"],
    "Meetings": ["planning", "retrospective", "stakeholders", "decisions", "risks", "follow-up"],
    "Learning": ["Python", "statistics", "system design", "algorithms", "testing", "cloud"],
    "Startup Ideas": ["market", "problem validation", "business model", "MVP", "competition", "pricing"],
    "Personal Productivity": ["weekly review", "focus", "habits", "automation", "timeboxing", "goals"],
    "Data Analytics": ["dashboards", "SQL", "cohorts", "funnels", "forecasting", "data quality"],
}
STATUSES = ["Idea", "Research", "In progress", "Done"]
SOURCES = ["Team meeting", "Research paper", "User interview", "Personal observation", "Technical article", "Book notes", "Conference talk", "Product experiment"]


def iso(days_ago: int, hours: int = 0) -> str:
    return (datetime.now(UTC) - timedelta(days=days_ago, hours=hours)).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def paragraph(collection: str, topic: str, index: int) -> str:
    return (
        f"This note explores {topic} in the context of {collection}. The main objective is to turn a broad concept into "
        f"a measurable product or engineering decision. Entry {index + 1} compares possible approaches, expected user value, "
        "implementation complexity, privacy constraints and long-term maintainability.\n\n"
        f"Current hypothesis: a focused workflow around {topic} will improve discovery speed and reduce cognitive load. "
        "The hypothesis should be validated with a small experiment, explicit success metrics and qualitative feedback. "
        "Potential risks include weak data quality, unclear ownership, excessive automation and poor explainability.\n\n"
        "Next steps: define the smallest useful experiment, prepare representative examples, document assumptions, implement "
        "instrumentation and review the result with stakeholders. What evidence would invalidate the current hypothesis? "
        "Which metric should be treated as the primary success criterion?"
    )


def build_note(i: int, rng: random.Random) -> dict:
    collection = list(COLLECTIONS)[i % len(COLLECTIONS)]
    topic = COLLECTIONS[collection][i % len(COLLECTIONS[collection])]
    created_days = (i * 3) % 180
    content = paragraph(collection, topic, i)
    title_patterns = [
        "{topic}: implementation strategy",
        "Research brief — {topic}",
        "Experiment #{number}: {topic}",
        "Architecture decision: {topic}",
        "Lessons learned about {topic}",
        "Product opportunity — {topic}",
    ]
    title = title_patterns[i % len(title_patterns)].format(topic=topic.title(), number=i + 1)
    tags = sorted({topic.lower().replace(" ", "-"), collection.lower().replace(" ", "-"), "portfolio", "knowledge-management"})
    action_items = [
        f"Define success metrics for {topic}",
        f"Create a prototype covering the primary {topic} workflow",
        "Interview three representative users",
        "Document risks and architectural trade-offs",
    ]
    questions = [
        f"Which user segment benefits most from {topic}?",
        "What is the simplest falsifiable experiment?",
        "How will privacy and explainability be evaluated?",
    ]
    note_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"mindmesh-note-{i}"))
    versions = []
    for v in range(i % 4):
        versions.append({
            "at": iso(created_days - v if created_days >= v else 0, v + 1),
            "title": title + (" — draft" if v == 0 else f" — revision {v}"),
            "content": content[: max(280, len(content) - (v + 1) * 120)],
        })
    return {
        "id": note_id,
        "title": title,
        "content": content,
        "createdAt": iso(created_days, i % 20),
        "updatedAt": iso(max(0, created_days - (i % 9)), i % 8),
        "status": STATUSES[i % len(STATUSES)],
        "collection": collection,
        "source": SOURCES[i % len(SOURCES)],
        "favorite": i % 9 == 0,
        "archived": i % 17 == 0,
        "tags": tags,
        "analysis": {
            "summary": f"A structured exploration of {topic} covering value, implementation, risks, validation and measurable outcomes.",
            "tags": tags,
            "action_items": action_items,
            "questions": questions,
            "sentiment": ["positive", "neutral", "neutral"][i % 3],
            "readability_score": 68 + (i % 25),
            "provider": "portfolio-seed",
        } if i % 5 != 0 else None,
        "versions": versions,
        "embedding": None,
        "embeddingSignature": None,
    }


def build_task(i: int, notes: list[dict]) -> dict:
    note = notes[i % len(notes)]
    verbs = ["Validate", "Design", "Implement", "Measure", "Document", "Review", "Test", "Present"]
    return {
        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"mindmesh-task-{i}")),
        "title": f"{verbs[i % len(verbs)]} {note['title'].lower()}",
        "status": ["todo", "doing", "done"][i % 3],
        "due": (datetime.now(UTC).date() + timedelta(days=(i % 45) - 10)).isoformat(),
        "noteId": note["id"],
        "priority": ["low", "medium", "high", "critical"][i % 4],
        "createdAt": iso((i * 2) % 100),
    }


def build_chat(i: int, notes: list[dict]) -> dict:
    note = notes[(i * 7) % len(notes)]
    if i % 2 == 0:
        return {"role": "user", "content": f"What are the strongest next steps from my notes about {note['collection']}?", "at": iso(i)}
    return {"role": "assistant", "content": f"Prioritize a small experiment, define one primary metric, document assumptions and connect the outcome to “{note['title']}”.", "at": iso(i)}


def generate(note_count: int, task_count: int, chat_count: int) -> dict:
    rng = random.Random(20260711)
    notes = [build_note(i, rng) for i in range(note_count)]
    return {
        "app": "MindMesh AI",
        "version": 2,
        "dataset": "portfolio-large",
        "generatedAt": iso(0),
        "notes": notes,
        "tasks": [build_task(i, notes) for i in range(task_count)],
        "chat": [build_chat(i, notes) for i in range(chat_count)],
        "activeId": notes[1]["id"] if len(notes) > 1 else notes[0]["id"],
        "theme": "dark",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a large MindMesh AI portfolio dataset")
    parser.add_argument("--notes", type=int, default=144)
    parser.add_argument("--tasks", type=int, default=108)
    parser.add_argument("--chat", type=int, default=36)
    parser.add_argument("--output", type=Path, default=Path("web/data/portfolio-seed.json"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    payload = generate(args.notes, args.tasks, args.chat)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Created {args.output}: {len(payload['notes'])} notes, {len(payload['tasks'])} tasks, {len(payload['chat'])} chat messages")


if __name__ == "__main__":
    main()
