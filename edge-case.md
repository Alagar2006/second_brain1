# SecondSelf — Edge Cases & Failure Scenarios Document

This document identifies potential edge cases, failure modes, boundary conditions, and defensive mitigation strategies across all components of the **SecondSelf** project.

---

## 1. Phase 1: Capture Pipeline (`capture.py`)

| Edge Case / Scenario | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **Empty or Whitespace-Only Input** | Creates meaningless 0-byte or blank markdown files in `raw/`. | Validate CLI arguments; reject or prompt error if stripped string length is 0. |
| **Invalid / Inaccessible URLs** | Script crashes on DNS failure, 404/500 HTTP errors, SSL expiration, or request timeouts. | Wrap web requests in `try-except` blocks with a 5-second timeout; fallback to saving the raw URL as a plain text note if scraping fails. |
| **Login Walls / Paywalled URLs** | Web scraper fetches HTML containing only "Please log in" or JavaScript bundle. | Inspect scraped content length and status codes; save scraped text with an explicit warning metadata flag: `content_truncated: true`. |
| **Non-Text / Binary Files** | Passing images, audio, video, compiled binaries (`.exe`, `.bin`), or corrupted PDFs leads to Unicode decode errors. | Check MIME type / file extension before reading. Use dedicated extractors (e.g., `pypdf` for PDFs) or reject unsupported binary formats gracefully. |
| **Large Files (>10 MB text/PDFs)** | High memory consumption and subsequent LLM token overflow. | Enforce file size checks prior to ingestion; chunk or summarize large files before storing or flag for truncation. |
| **Special Characters & Encodings** | Non-UTF-8 encodings (e.g., Windows-1252, ISO-8859-1) or emojis causing file write exceptions. | Always open files with explicit `encoding="utf-8", errors="replace"`. Sanitize filenames to prevent invalid OS characters (`/`, `\`, `:`, `*`, `?`, `"`, `<`, `>`, `\|`). |
| **Concurrent Ingestion & ID Collisions** | Simultaneous CLI executions overwriting files if using timestamp-only IDs. | Generate UUID4 strings or append microsecond timestamps + random hashes to guarantee unique filenames. |

---

## 2. Phase 2: Classification & Enrichment (`classify.py`)

| Edge Case / Scenario | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **LLM API Rate Limits (429) & Downtime** | Batch classification fails midway, leaving `raw/` files unclassified. | Implement exponential backoff retry logic (e.g., using `tenacity` or custom retry loops). |
| **Missing or Invalid API Key** | Immediate unhandled exception on execution. | Check for `GROQ_API_KEY` / environment variables during script startup with clear user instructions if missing. |
| **Non-JSON / Malformed LLM Output** | Parsing failure when LLM includes conversational preambles (e.g., *"Sure, here is your JSON..."*). | Use structured output mode (JSON schema) if supported, or regex extraction to isolate JSON blocks enclosed in triple backticks. |
| **Token Limit Exceeded (Context Overflow)** | Notes longer than the LLM context window throw API exceptions. | Implement sliding-window truncation or extract the first and last $N$ tokens of the note for classification. |
| **Ambiguous / Unclassifiable Content** | LLM outputs invalid PARA categories (e.g., creating new categories outside Projects, Areas, Resources, Archives). | Constrain LLM via enum prompt validation; default unclassifiable items to `"Resources"` or `"Inbox"`. |
| **Re-running on Already Classified Notes** | Re-processing generates duplicate notes or overwrites manual user edits in `wiki/`. | Maintain a hash/status log of processed `raw/` IDs; do not overwrite existing `wiki/<ID>.md` without an explicit `--force` flag. |

---

## 3. Phase 2 & 4: Semantic Linking & Embeddings (`link.py`)

| Edge Case / Scenario | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **Empty / Single-Note Wiki (Cold Start)** | Attempting vector similarity with 0 or 1 note causes dimension mismatch or empty matrix errors. | Guard against `len(wiki_notes) < 2`; log informational message and exit gracefully without linking. |
| **Self-Linking & Duplication** | Notes linking to themselves or creating multiple identical link entries on repeated runs. | Explicitly exclude self-comparison ($id_A \neq id_B$); make link insertion **idempotent** by checking if `[Link Title](id.md)` already exists in the file before appending. |
| **Over-linking (Similarity Explosion)** | Low similarity threshold results in an over-connected "hairball" where every note links to every other note. | Tune cosine similarity threshold (e.g., $\ge 0.70$); limit maximum auto-links per note (e.g., top 3 to 5 most similar neighbors only). |
| **Memory Exhaustion on Low-Tier Hosting** | Loading heavy embedding models in memory exceeds the 1GB RAM limit on free hosting (Streamlit Cloud). | Use lightweight embedding models (e.g., `all-MiniLM-L6-v2`, ~80MB) and cache the model instance via `@st.cache_resource`. |
| **Multi-Language Notes** | English query vs non-English notes may produce lower semantic similarity. | Note this limitation or choose a multilingual embedding model (e.g., `paraphrase-multilingual-MiniLM-L12-v2`) if multi-language support is needed. |

---

## 4. Phase 3: Graph Construction (`build_graph.py`)

| Edge Case / Scenario | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **Dangling / Broken Links** | A note references an ID that was deleted, renamed, or failed classification. | Verify target IDs against the active node dictionary; either drop orphan edges or mark edges as `broken: true` without failing graph generation. |
| **Isolated / Orphan Nodes** | Notes with zero connections might break graph layout algorithms or disappear from visualization. | Ensure node arrays include all notes regardless of degree; force-directed layouts should support disjoint subgraphs. |
| **Graph Density Performance Bottlenecks** | Large number of nodes (>500) and edges causes severe browser lag and UI freeze. | Implement physics simulation stabilization (freeze physics after initial layout) and allow user filtering by PARA category or tags. |
| **Corrupted `graph.json`** | Streamlit UI crashes when attempting to read incomplete or malformed JSON. | Write `graph.json` using atomic file writes (write to temporary file, then rename/replace) to prevent partial reads during generation. |

---

## 5. Phase 4: Retrieval-Augmented Q&A (`ask.py`)

| Edge Case / Scenario | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **Out-of-Domain / Unanswerable Queries** | The user asks a question whose answer is not in their captured notes. | Instruct LLM via system prompt: *"Only answer using the provided context. If the answer is not present in the notes, state clearly that you do not have that information in your second brain."* |
| **Zero Relevant Notes Found (Low Similarity)** | All retrieved notes have very low cosine similarity scores (<0.3). | Add a minimum similarity cutoff. If no retrieved note meets the cutoff, return a fallback message without calling the LLM API. |
| **Prompt Injection via Note Content** | Malicious content in captured notes attempts to override system prompt instructions. | Delimit retrieved note content clearly with XML tags (e.g., `<context>...</context>`) and instruct the LLM to treat content strictly as untrusted data. |
| **Very Broad Questions** | Questions like *"Summarize everything I know"* exceed context window if all notes are stuffed into context. | Retrieve top-$K$ representative summaries (instead of full note bodies) or synthesize iteratively across PARA categories. |

---

## 6. Phase 5 & 8: UI & Deployment (`app.py`, Streamlit Cloud)

| Edge Case / Scenario | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **Streamlit State Reset on Interaction** | Clicking a graph node or submitting search resets the whole UI due to Streamlit execution model. | Store search history, selected nodes, and graph data in `st.session_state`. |
| **Exposing Secret Keys** | Accidental commit of `.env` or hardcoded API keys to public GitHub repository. | Add `.env`, `__pycache__/`, `*.pkl`, and credentials to `.gitignore`. Use `st.secrets` or environment variables in production. |
| **Cold Starts & Slow Graph Loading** | Embedding generation or graph construction triggered on every web request blocks UI. | Pre-build `graph.json` and embeddings; load static artifacts in Streamlit using `@st.cache_data`. |
| **Responsive Design / Mobile Layouts** | Large graph canvas overflows screen on mobile browsers. | Set responsive graph container widths (100%) and touch/zoom controls enabled in `vis-network` options. |
