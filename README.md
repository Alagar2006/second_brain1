# SecondSelf — Your Personal AI Second Brain

SecondSelf is an automated AI second brain that captures notes, links, and documents, automatically organizes them using the PARA framework, semantically links related concepts using dense vector embeddings, visualizes the entire knowledge network as an interactive force-directed graph, and lets you ask questions in natural language synthesized directly from your personal knowledge base.

---

## 📁 Repository Structure

```text
massai_pro1/
├── doc/                      # Architecture, Implementation Plan, Edge Cases, Problem Statement
│   ├── architecture.md
│   ├── Implementation-plan.md
│   ├── edge-case.md
│   └── problem_statement.md
├── raw/                      # Landing zone for raw captures (timestamp + unique ID)
├── wiki/                     # Enriched, PARA-categorized, and auto-linked knowledge base
├── capture.py                # Phase 1: One-command multi-modal capture CLI
├── classify.py               # Phase 2.1: PARA classification & summarization via LLM (Groq)
├── link.py                   # Phase 2.2: Embedding generation & auto-linking
├── build_graph.py            # Phase 3: Knowledge graph exporter (JSON nodes/edges)
├── ask.py                    # Phase 4: Retrieval-augmented Q&A engine
├── app.py                    # Phase 5: Interactive Streamlit UI (Graph + Search)
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
└── README.md                 # Project documentation
```

---

## 🚀 Quickstart & Setup (Phase 0)

### 1. Clone & Setup Environment
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy the sample environment file and provide your Groq API key:
```bash
cp .env.example .env
```
Add your free Groq API key in `.env`:
```ini
GROQ_API_KEY=gsk_...
```
*(Get a free Groq API key from [https://console.groq.com/keys](https://console.groq.com/keys))*

---

## 🛠️ Phases & Roadmap

- **Phase 0:** Setup & Scaffolding *(Completed)*
- **Phase 1:** Capture Pipeline (`capture.py`)
- **Phase 2:** AI Classification & Semantic Linking (`classify.py`, `link.py`)
- **Phase 3:** Graph Data Model (`build_graph.py`)
- **Phase 4:** Natural Language Search & RAG (`ask.py`)
- **Phase 5:** Interactive UI (`app.py`)
- **Phase 6 & 7:** Local Testing & Verification
- **Phase 8 & 9:** Deployment & Final Release
