# Agentic AI Email Assistant

An end-to-end **Agentic AI Email Assistant** built in Python using the `google-genai` SDK (`gemini-3.5-flash-lite`), SQLite, ChromaDB (semantic RAG), Gmail API (OAuth 2.0), and Streamlit.

## Architecture & Highlights
- **Manual Agent Loop:** Implements an explicit `Understand -> Decide -> Act -> Observe -> Respond` loop with `automatic_function_calling` disabled so every tool invocation and argument is transparent and controllable.
- **Hybrid Retrieval:** Combines structured SQLite queries (`functions.py`, `emails.db`) with semantic vector search (`rag.py` via ChromaDB).
- **Multi-Turn Conversation Memory:** Preserves conversational context and tool-call turn pairs (`memory.py`).
- **Human-in-the-Loop Permission Gate:** Prompts for explicit **Approve / Reject** confirmation (`SENSITIVE_TOOLS`) before state-changing actions such as starring, marking emails read, or creating drafts.
- **Live Gmail Integration:** Connects securely via OAuth 2.0 (`gmail_auth.py`, `gmail_tools.py`) to search, read labels, star, and create drafts.
- **Streamlit Web UI & Resilience:** Interactive chat workspace (`app.py`) with memory reset, approval buttons, and retry/fallback handling for transient `503` model spikes.

## Local Setup
1. Create and activate a virtual environment, then install dependencies: