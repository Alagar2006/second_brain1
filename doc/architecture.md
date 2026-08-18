# SecondSelf — Architecture Document

## 1. System Overview
SecondSelf is an end-to-end AI-powered "second brain" system designed to capture, automatically organize, visualize, and query personal knowledge. It moves away from manual tagging and folder structures, utilizing Large Language Models (LLMs) and vector embeddings to autonomously categorize notes, discover relationships, and answer natural language questions.

## 2. High-Level Architecture
The system is composed of four main layers: Data Layer, Processing Pipeline, Intelligence Layer, and Presentation Layer.

### 2.1 Data Layer (Storage & Persistence)
The file system acts as the primary database, ensuring the user's notes remain portable and accessible.
- **`raw/` Directory:** The landing zone for all incoming data (notes, links, files). Each entry is stored with a unique ID and timestamp.
- **`wiki/` Directory:** The structured repository containing processed notes. Files here include metadata such as PARA categorization, tags, summaries, and structural links to other notes.
- **`graph.json`:** A derived data artifact representing the knowledge base as a mathematical graph (nodes and edges) for UI rendering.

### 2.2 Processing Pipeline (ETL & Knowledge Graph Construction)
A series of modular Python scripts execute the data transformation lifecycle.
- **Ingestion (`capture.py`):** Captures raw text, links, or files via a CLI command and saves them with basic metadata (ID, timestamp) into `raw/`.
- **Classification (`classify.py`):** Reads from `raw/`, prompts an LLM to determine the appropriate PARA (Projects, Areas, Resources, Archives) category, extracts tags, writes a summary, and prepares the note for the wiki.
- **Semantic Auto-Linking (`link.py`):** Generates vector embeddings for notes and calculates cosine similarity against the existing `wiki/` database. Relationships crossing a similarity threshold are automatically inserted as links within the notes.
- **Graph Compilation (`build_graph.py`):** Parses the `wiki/` directory to map out all notes (nodes) and their relationships (edges), exporting the topology to `graph.json`.

### 2.3 Intelligence Layer (AI & Semantic Search)
This layer provides the cognitive capabilities of the system.
- **Embedding Engine:** Uses local, free `sentence-transformers` to generate dense vector representations of notes for similarity comparisons and retrieval.
- **Generative LLM:** Uses a fast, free LLM API (e.g., Groq / Llama 3) for zero-shot classification (PARA categorization) and natural language answer synthesis.
- **Retrieval-Augmented Generation (RAG) Engine (`ask.py`):** Orchestrates semantic search. It embeds the user's plain English query, retrieves the most relevant notes from `wiki/` based on vector similarity, and passes them as context to the Generative LLM to synthesize an accurate answer.

### 2.4 Presentation Layer (UI & Deployment)
The user-facing interface, combining visual exploration with conversational query capabilities.
- **Streamlit Application (`app.py`):** The main web application serving the UI components.
- **Interactive Knowledge Graph:** Uses a JavaScript graph library (`vis-network` or `Cytoscape.js`) embedded in Streamlit to render `graph.json` as a force-directed, interactive graph supporting hover, drag, and zoom capabilities.
- **Search & Q&A Interface:** A chat-like or search bar interface connected to `ask.py` that allows users to ask questions and receive answers synthesized purely from their personal knowledge base.
- **Deployment:** Hosted on Streamlit Cloud or Hugging Face Spaces to provide a publicly accessible URL.

## 3. Data Flow
1. **Capture:** User runs `python capture.py "My note"` → Saved to `raw/ID.md`.
2. **Organize:** `python classify.py` reads `raw/ID.md` → LLM assigns PARA/tags → Moved/Copied to `wiki/ID.md`.
3. **Link:** `python link.py` computes embedding for `wiki/ID.md` → Compares with existing wiki → Adds Markdown links to `wiki/ID.md`.
4. **Visualize:** `python build_graph.py` reads all of `wiki/` → Generates `graph.json`.
5. **Explore & Query:** User opens `app.py` → Views interactive graph rendered from `graph.json`. User asks a question → `ask.py` retrieves relevant notes from `wiki/` → LLM generates answer → Displayed in `app.py`.

## 4. Technology Stack
- **Backend/Scripts:** Python 3
- **Local Embeddings:** `sentence-transformers` (Hugging Face)
- **Cloud LLM API:** Groq (Llama 3) or similar fast/free inference API
- **Frontend Framework:** Streamlit
- **Graph Visualization:** `vis-network` or `Cytoscape.js` (via Streamlit components)
- **Deployment:** Streamlit Cloud / Hugging Face Spaces
