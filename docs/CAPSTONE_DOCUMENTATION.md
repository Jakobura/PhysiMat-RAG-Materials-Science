# Capstone Documentation

## Project title

**PhysiMat-RAG: Physics-Grounded Falsification-Gated Multi-Agent Retrieval-Augmented Generation for Materials Science and Nanotechnology Decision Support**

## 1. Project objective

The application is an AI agent-based knowledge and decision-support system for materials science and nanotechnology. Users upload enterprise/scientific documents in PDF, TXT, CSV, and Excel formats and ask natural-language questions. The system retrieves relevant evidence using a vector database and generates grounded responses using an LLM.

## 2. System setup

1. Install Python 3.11+.
2. Create a virtual environment.
3. Install `requirements.txt`.
4. Copy `.env.example` to `.env`.
5. Add `GROQ_API_KEY`.
6. Run `streamlit run app.py`.

Windows and macOS/Linux helper scripts are included.

## 3. Architecture

The system implements the complete required workflow:

**Document upload → parsing → chunking → embeddings → vector database → semantic retrieval → RAG reasoning → multi-agent physics/falsification/validation → final grounded response.**

See `ARCHITECTURE.md`.

## 4. Document ingestion

Supported formats:

- PDF: PyMuPDF extracts text page-by-page and preserves page metadata.
- TXT: decoded as text.
- CSV: parsed with pandas; each data row becomes a semantically meaningful record.
- Excel: each worksheet is parsed; sheet name and row metadata are preserved.

## 5. Data preparation for semantic search

Long text records are split into overlapping chunks. Tabular rows are kept intact to preserve relationships among sample identifiers, experimental conditions, measurements, and units.

## 6. Vector-based knowledge store

The system uses SentenceTransformers to create normalized dense embeddings and ChromaDB as a persistent vector database.

## 7. Intelligent retrieval

User queries are embedded and matched against the ChromaDB collection using cosine-space semantic similarity. The top-k chunks are returned with source metadata.

## 8. Retrieval-Augmented Generation

The Reasoning Agent receives the user question and only the retrieved context. It is instructed not to fabricate unsupported scientific facts. Source labels are preserved for the final answer.

## 9. Agent roles

### Supervisor Agent
Plans the task and determines whether retrieval, physics checking, falsification, and validation are required.

### Retrieval Agent
Retrieves semantically relevant evidence.

### Reasoning Agent
Produces an initial answer using only retrieved evidence.

### Physics Agent
Checks physical consistency and can call deterministic tools. The included prototype supports photon energy, Bragg d-spacing, and Scherrer crystallite-size calculations.

### Falsification Agent
Attempts to disprove or weaken the initial answer by searching the retrieved evidence for contradictory observations, incompatible values, exceptions, and evidence gaps.

### Validation Agent
Checks source support, units/numbers, physics findings, and falsification findings. It returns ACCEPT, ACCEPT_WITH_CAUTION, INSUFFICIENT_EVIDENCE, or REJECT.

### Response Agent
Produces the final answer and cites retrieved source labels.

## 10. Reliability and safety controls

The prototype includes:

- allowed file-type validation,
- maximum upload size,
- empty-file rejection,
- question length checking,
- simple prompt-injection warning detection,
- source-constrained reasoning prompts,
- deterministic physics tools where applicable,
- falsification/contradiction analysis,
- final validation gate,
- insufficient-evidence behavior,
- source metadata in final output.

These controls reduce, but cannot eliminate, hallucination.

## 11. User interface

The Streamlit interface provides:

- multi-file upload,
- interactive document processing and clear-index controls,
- live knowledge-base, chunk, source, and LLM status cards,
- configurable top-k evidence retrieval,
- sample-question actions and conversational history,
- final grounded response,
- expandable retrieved evidence with source locations and similarity indicators,
- physics check,
- falsification output,
- validation output,
- expandable agent trace,
- downloadable JSON analysis records,
- responsive navy, blue, teal, and gold visual design.

## 12. Deployment

### Local
Run `streamlit run app.py`.

### Docker

```bash
docker build -t physimat-rag .
docker run -p 8501:8501 --env-file .env physimat-rag
```

Then open `http://localhost:8501`.

## 13. Limitations

- LLM responses depend on the configured Groq-hosted model.
- The physics checker covers only selected deterministic relationships.
- Complex equations, scanned PDFs, figures, and tables may not always be extracted perfectly.
- Semantic retrieval can miss evidence when terminology differs significantly.
- A retrieved statement can itself be scientifically incorrect; the system cannot guarantee truth.
- Falsification is limited to the uploaded/retrieved evidence.
- The system should not replace expert judgment or experimental verification.

## 14. Challenges addressed during development

- preserving source metadata across heterogeneous file formats,
- representing tabular scientific data for semantic retrieval,
- preventing unsupported LLM claims,
- coordinating multiple reasoning roles,
- combining symbolic/deterministic physics checks with LLM reasoning,
- making contradiction search explicit rather than assuming all retrieved evidence is consistent.

## 15. Files included

- `app.py`: Streamlit application.
- `src/physimat_rag/`: application source code.
- `agents/`: supervisor, retrieval, reasoning, physics, falsification, validation, response.
- `ingestion/`: document parsing and chunking.
- `rag/`: embeddings and vector store.
- `physics/`: deterministic scientific tools.
- `guardrails.py`: input and safety controls.
- `sample_data/`: demonstration TXT, CSV, and Excel files.
- `tests/`: basic unit tests.
- `Dockerfile`: deployment.
- `.env.example`: configuration template.
- `requirements.txt`: dependencies.

## 16. Required submission packaging

The folder contains the complete source code and documentation and can be compressed directly into a ZIP archive for submission.

The submission ZIP must exclude `.env`, API-key text files, `.venv`, local
Chroma data, caches, and generated ZIP files. Any key previously placed in an
archive must be revoked and replaced before deployment.


## 17. Groq implementation

This project edition uses Groq as its LLM inference provider. All agents share the `LLMClient` defined in `src/physimat_rag/llm.py`, which uses the official `groq` Python package and Groq Chat Completions.

Configuration is read from:

```env
GROQ_API_KEY=...
GROQ_MODEL=openai/gpt-oss-20b
```

No OpenAI API key is required. SentenceTransformer embeddings run locally.
