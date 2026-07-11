# MindMesh AI 2.0

A portfolio-grade, local-first **AI knowledge operating system** built with Python, FastAPI and a polished vanilla HTML/CSS/JavaScript frontend. There is no React application and no frontend build step.

## Product modules

- **Notes workspace** — structured properties, collections, favorites, archive, tags and version snapshots.
- **AI analysis** — summary, topics, action items, open questions, sentiment and readability.
- **AI Copilot** — retrieval-style chat over the user's local knowledge base.
- **Knowledge Graph** — interactive canvas visualization with semantic or tag-based links.
- **Knowledge-to-Action Board** — drag-and-drop Kanban tasks, including actions extracted from notes.
- **Research Studio** — executive briefs, summaries, questions, flashcards and action-item extraction.
- **Insights** — activity chart, workspace health, collections, topics and knowledge metrics.
- **Command palette** — keyboard-first navigation with `Cmd/Ctrl + K`.
- **Local-first PWA** — import/export, offline cache, responsive UI and theme persistence.

## Two complete runtime modes

### Local FastAPI mode

FastAPI serves the same frontend and exposes:

- `GET /api/health`
- `POST /api/summarize`
- `POST /api/analyze`
- `POST /api/chat`

When Ollama is available, the API uses a local LLM. When it is unavailable, deterministic Python fallbacks keep the product functional.

### GitHub Pages mode

GitHub Pages cannot run Python, so the static deployment remains functional using:

- browser storage;
- client-side summaries and transformations;
- Transformers.js multilingual embeddings;
- cosine similarity and tag-based graph fallback;
- local retrieval-style Copilot fallback;
- Canvas charts and graph visualization.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python run.py
```

Open `http://127.0.0.1:8000`. API documentation is available at `http://127.0.0.1:8000/docs`.

## Optional Ollama integration

```bash
ollama pull qwen2.5:3b
ollama serve
cp .env.example .env
python run.py
```

## Deploy to GitHub Pages

1. Push the repository to the `main` branch.
2. In **Settings → Pages**, choose **GitHub Actions** as the source.
3. The included workflow publishes the `web/` directory.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Architecture

```text
Browser / GitHub Pages
├── Local knowledge, tasks, chat, versions: browser storage
├── Semantic embeddings: Transformers.js multilingual MiniLM
├── Retrieval and graph ranking: cosine similarity + tags
├── Visualizations: Canvas API
└── Offline experience: service worker

FastAPI local mode
├── Static frontend hosting
├── Pydantic API contracts
├── Ollama adapter
├── Extractive NLP fallback
├── Structured note analysis fallback
└── Retrieval-style chat fallback
```

## Portfolio talking points

The project demonstrates product thinking, API design, local-first architecture, progressive enhancement, RAG concepts, browser ML, graceful degradation, data visualization, offline support, responsive UX, testability and deployability.

## Large portfolio dataset

MindMesh includes a ready-made dataset with **144 notes, 108 Kanban tasks, 36 Copilot messages, AI analyses and note-version snapshots**.

Run the application and click **Portfolio dataset** in the left navigation. The dataset replaces the current browser workspace, so export your existing workspace first when needed.

You can also import it manually through **Import** by selecting:

```text
web/data/portfolio-seed.json
```

To regenerate a larger or smaller dataset from the PyCharm terminal:

```bash
python scripts/generate_portfolio_seed.py --notes 300 --tasks 220 --chat 80
```

Then refresh the application and click **Portfolio dataset** again. The generated data is deterministic and safe to commit to GitHub.
