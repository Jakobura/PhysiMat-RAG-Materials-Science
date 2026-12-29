# PhysiMat-RAG Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Interface]
    UI --> G[Input Guardrails]
    G --> S[Supervisor Agent]
    S --> R[Retrieval Agent]
    R --> VDB[(Chroma Vector Store)]
    D[PDF/TXT/CSV/Excel] --> P[Document Parsers]
    P --> C[Metadata-aware Chunking]
    C --> E[SentenceTransformer Embeddings]
    E --> VDB
    R --> RA[Reasoning Agent]
    RA --> PA[Physics Agent]
    RA --> FA[Falsification Agent]
    PA --> VA[Validation Agent]
    FA --> VA
    VA --> RESP[Response Agent]
    RESP --> UI
```

## Agent roles

- **Supervisor Agent**: plans the task and identifies required checks.
- **Retrieval Agent**: retrieves the most relevant document chunks.
- **Reasoning Agent**: synthesizes an evidence-grounded draft answer.
- **Physics Agent**: checks physical consistency and may call deterministic calculators.
- **Falsification Agent**: searches for contradicting evidence and weaknesses.
- **Validation Agent**: evaluates grounding, consistency, and whether the answer should be accepted.
- **Response Agent**: creates the final cited answer.
