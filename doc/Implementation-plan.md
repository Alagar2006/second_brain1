# Phase-Wise Implementation Plan

This document outlines the step-by-step execution plan for the **SecondSelf** project. It translates the requirements from the `problem_statement.md` and the system design in `architecture.md` into 10 structured phases, ensuring a logical progression from initial setup to final deployment.

## Phase 0: Setup & Scaffolding
**Goal:** Establish the project environment and folder structure.
- [x] Initialize a new Python environment (e.g., venv or conda).
- [x] Create the base directory structure:
  - `raw/` (for raw captures)
  - `wiki/` (for processed/linked notes)
- [x] Create a `requirements.txt` file including dependencies: `sentence-transformers`, `streamlit`, `groq` (or openai), `pyvis` or `streamlit-cytoscape`, etc.
- [x] Install dependencies / configure environment templates.
- [x] Set up environment variables (.env.example, .gitignore).

## Phase 1: Implement Capture Pipeline (The Archivist)
**Goal:** Build the system to ingest scattered information.
- [x] Create `capture.py`.
- [x] Implement a command-line interface (CLI) to accept a text note, a URL, or a file path.
- [x] Generate a unique ID (e.g., UUID or timestamp-based hash) and capture the current timestamp.
- [x] Save the raw content into `raw/<ID>.md` along with its metadata.
- [x] Test with 10+ items across text, URLs, and files.

## Phase 2: Implement Classification & Auto-Linking (The Librarian)
**Goal:** Automate organization and relationship discovery.
- [ ] **2.1 Auto-Classify:** Create `classify.py`.
  - Read a file from `raw/`.
  - Send content to the chosen LLM (e.g., Groq API) with a prompt to categorize it via the PARA method, generate tags, and write a summary.
  - Move/save the enriched note into `wiki/<ID>.md`.
- [ ] **2.2 Auto-Link:** Create `link.py`.
  - Load a local embedding model using `sentence-transformers`.
  - Compute embeddings for all notes in `wiki/`.
  - Compare the embedding of new notes against existing ones using cosine similarity.
  - Automatically append Markdown links to related notes within `wiki/<ID>.md` if similarity crosses a predefined threshold.

## Phase 3: Implement Graph Data Model (The Cartographer)
**Goal:** Convert the wiki into a structured mathematical graph.
- [ ] Create `build_graph.py`.
- [ ] Parse all markdown files in the `wiki/` directory.
- [ ] Extract each note as a **node** (ID, title, tags, PARA category).
- [ ] Extract all internal markdown links as **edges** (Source Node ID → Target Node ID).
- [ ] Export the generated structure as a clean JSON file (`graph.json`).

## Phase 4: Implement Retrieval-Augmented Q&A (The Oracle)
**Goal:** Enable natural language search over the personal knowledge base.
- [ ] Create `ask.py`.
- [ ] Implement an `ask(query)` function.
- [ ] Compute the embedding for the user's natural language query.
- [ ] Retrieve the top-K most relevant notes from `wiki/` using vector similarity.
- [ ] Pass the retrieved notes and the user query to the Generative LLM to synthesize an answer.

## Phase 5: Implement UI Integration (The App)
**Goal:** Combine the visual graph and search into a single user interface.
- [ ] Create `app.py` using Streamlit.
- [ ] **Visual Graph:** Load `graph.json` and render an interactive force-directed graph (using a library like `vis-network` or `Cytoscape.js` mapped to Streamlit). Add hover-to-preview functionality.
- [ ] **Search Bar:** Embed a text input field for the user's question, wire it to the `ask()` function in `ask.py`, and display the synthesized answer below it.

## Phase 6: Local Component Testing
**Goal:** Verify individual components against real data.
- [ ] Run `capture.py` on 10+ real pieces of personal data (notes, articles, bookmarks) to populate `raw/`.
- [ ] Run `classify.py` to ensure valid PARA formatting and reasonable summaries.
- [ ] Run `link.py` and inspect the `wiki/` directory to ensure semantic links actually make sense.
- [ ] Run `ask.py` directly from the CLI to verify the LLM grounds its answers in the retrieved notes.

## Phase 7: Local End-to-End Testing
**Goal:** Verify the continuous pipeline and the UI.
- [ ] Wipe the `wiki/` and `graph.json` state for a fresh run.
- [ ] Run the complete batch process: `capture` → `classify` → `link` → `build_graph`.
- [ ] Launch `streamlit run app.py`.
- [ ] Test the Streamlit UI: Verify the graph renders, nodes are draggable, and zoom works. Test the Q&A search bar from within the UI.

## Phase 8: Deployment
**Goal:** Ship the application to the web.
- [ ] Ensure `requirements.txt` is complete and up-to-date.
- [ ] Commit the codebase to a public GitHub repository (excluding `raw/` and `wiki/` data if preferred, though the test data needs to be present for the live demo, or upload the `wiki/` and `graph.json` artifacts to the repo).
- [ ] Connect the GitHub repository to Streamlit Community Cloud (or Hugging Face Spaces).
- [ ] Configure environment variables (LLM API keys) on the deployment platform.
- [ ] Deploy the app and obtain a public URL.

## Phase 9: Final Testing & Documentation
**Goal:** Validate the live production environment and finalize project delivery.
- [ ] Open the public URL on multiple devices (desktop, mobile).
- [ ] Test graph interactivity and perform a search query to ensure the cloud backend functions correctly.
- [ ] Write a clean, comprehensive `README.md` detailing the project, its architecture, and setup instructions.
- [ ] Mark the project as complete.
