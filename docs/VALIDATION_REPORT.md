# Validation Report

## Packaging validation

- Clean submission created without `.venv`, `.env`, caches, compiled bytecode, populated Chroma data, or generated ZIPs.
- `.env.example` contains only a placeholder API key.
- Text-file scan found no Groq key pattern and no stale Groq model reference.
- Groq fallback configuration was updated to `openai/gpt-oss-20b`; evaluators can run `check_groq.py` and substitute any model available to their account.

## Code validation performed in the packaging environment

- `python -m compileall -q app.py src tests`: **PASS**.
- `python smoke_test.py`: **PASS** (`Loaded records: 3`, `Chunks: 3`).
- `pytest`: test collection reached the RAG pipeline but could not complete in the packaging sandbox because `sentence-transformers` and related runtime dependencies are not installed there and outbound package installation is blocked. These dependencies are declared in `requirements.txt` and are installed by the documented clean-machine setup before instructor testing.

## Functional coverage inspection

The source was inspected against all ten capstone tasks. The implementation includes:

1. project/environment foundation;
2. Streamlit user interaction;
3. PDF/TXT/CSV/Excel ingestion;
4. metadata-aware chunking;
5. SentenceTransformer embeddings and Chroma vector storage;
6. top-k cosine semantic retrieval;
7. evidence-grounded RAG;
8. seven-agent reasoning workflow;
9. input guardrails, prompt-injection refusal, deterministic physics checks, falsification, validation and insufficient-evidence handling;
10. local/Docker deployment artifacts and complete documentation.

For independent verification, follow `docs/INSTRUCTOR_TEST_GUIDE.md` after installing `requirements.txt` in a clean Python 3.11/3.12 environment.
