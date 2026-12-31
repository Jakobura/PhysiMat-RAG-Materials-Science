# PhysiMat-RAG

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25817627.svg)](https://doi.org/10.5281/zenodo.25817627)

**Physics-Grounded Falsification-Gated Multi-Agent Retrieval-Augmented Generation for Materials Science and Nanotechnology Decision Support**

PhysiMat-RAG is a capstone-ready Generative AI application that allows users to upload enterprise/scientific documents in PDF, TXT, CSV, and Excel formats and ask natural-language questions. The system ingests and chunks documents, generates embeddings, stores them in a vector database, retrieves semantically relevant evidence, uses an LLM to reason over the retrieved context, applies multiple agent roles, checks physics consistency, searches for contradictory evidence, validates the final answer, and returns a grounded response with sources.

## Capstone requirement coverage

1. **Project foundation** — Python package, configuration, dependency file, tests, launch scripts.
2. **User interaction layer** — responsive seven-color Streamlit workspace with
   live status cards, guided questions, retrieval and answer-view controls, chat history,
   evidence exploration, agent tracing, index management, Instructor Test tab, and JSON export.
3. **Document ingestion** — PDF, TXT, CSV, XLSX/XLS.
4. **Semantic preparation** — metadata-aware chunking.
5. **Vector knowledge store** — ChromaDB with SentenceTransformer embeddings.
6. **Intelligent retrieval** — semantic similarity retrieval.
7. **RAG pipeline** — retrieved context is supplied to the LLM.
8. **Agent-based reasoning** — Supervisor, Retrieval, Reasoning, Physics, Falsification, Validation, and Response agents.
9. **Reliability and safety controls** — file validation, prompt-injection checks, grounding rules, contradiction search, physics checks, insufficient-evidence behavior.
10. **Deployment and documentation** — Dockerfile, run scripts, architecture and setup documentation.

## Quick start

### Windows

1. Install **Python 3.11 or 3.12** (recommended for the most reliable ML-package compatibility).
2. Open Command Prompt or PowerShell in this folder.
3. Copy `.env.example` to a local `.env` file and set your own `GROQ_API_KEY`. Never commit credentials.
4. Run:

```bash
run_windows.bat
```

### macOS / Linux

```bash
chmod +x run_mac_linux.sh
./run_mac_linux.sh
```

### Manual installation

```bash
python -m venv .venv
```

Activate it, then:

```bash
pip install -r requirements.txt
```

Create a local `.env` from `.env.example`, set your own `GROQ_API_KEY`, then run:

```bash
streamlit run app.py
```

## How to use

1. Upload one or more PDF, TXT, CSV, XLSX, or XLS files.
2. Click **Process documents**.
3. Ask a materials-science or nanotechnology question.
4. Inspect:
   - final answer,
   - source evidence,
   - physics consistency check,
   - falsification/contradiction findings,
   - validation result.
5. Download the complete analysis and trace as JSON when an auditable record is needed.

The **Evidence library** tab reports the indexed sources and chunk counts. The
**Agent workflow** tab explains the seven-agent sequence. Use the sidebar slider
to control how many evidence passages are supplied to the agents.

## Example questions

- Which synthesis condition produced the smallest reported nanoparticle size?
- What evidence supports the reported UV-Vis peak shift?
- Do the uploaded documents contain evidence that contradicts the proposed trend?
- Is a reported XRD d-spacing physically consistent with the given 2-theta value?
- What conclusions are supported across both the PDF report and the Excel dataset?

## Important scientific limitation

PhysiMat-RAG is a decision-support prototype. It does not replace expert scientific judgment. Its physics checker currently implements a limited set of deterministic relationships and cannot validate every scientific claim.

See `docs/CAPSTONE_DOCUMENTATION.md` for the complete architecture, agent roles, deployment steps, limitations, and challenges.

For instructor evaluation, open
`docs/INSTRUCTOR_PROJECT_REPORT.docx`. It documents the enhanced interactive UI,
step-by-step installation and access instructions, functional acceptance tests,
automated verification commands, failure-path tests, troubleshooting, and the
project file map.


## Groq configuration

This edition of PhysiMat-RAG does **not require an OpenAI API key**.

The LLM layer uses Groq:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

The embedding layer remains local through SentenceTransformers, so document embeddings do not require an OpenAI embedding API.

### Getting a Groq API key

Create/sign in to a GroqCloud account, generate an API key from the Groq Console, copy `.env.example` to `.env`, and paste the key after `GROQ_API_KEY=`.

For instructor evaluation, provision the credential through a secure, private channel; do not package or publish any active key. Revoke exposed credentials immediately.

## LinkedIn portfolio

**Project title:** PhysiMat-RAG — Physics-Grounded Multi-Agent RAG for Materials Science

Listed in the Projects section of [John Onyango Agumba’s LinkedIn profile](https://www.linkedin.com/in/john-agumba-jakobura/).


## Research collaboration and reuse

- [Research profile and related projects](https://github.com/Jakobura) · [ORCID](https://orcid.org/0000-0003-1990-9137)
- [Contributing and research collaboration](CONTRIBUTING.md)
- [Data access, provenance and limitations](DATA.md)
- [Machine-readable citation](CITATION.cff)


## Reproducibility and examples

See [reproducible examples and verification guidance](examples/README.md). These demonstrate the documented workflow and do not establish independent scientific validation.


## Research pre-release and collaboration

- Versioned source archive: [v0.1.0-alpha.1](https://github.com/Jakobura/PhysiMat-RAG-Materials-Science/releases/tag/v0.1.0-alpha.1).
- Independent reproducibility and collaboration: [open research issue](https://github.com/Jakobura/PhysiMat-RAG-Materials-Science/issues/1).

This is a research pre-release, not a production-ready or independently validated release. Existing licensing terms remain unchanged.

## Archived software citation

The exact GitHub release [v0.1.0-alpha.1](https://github.com/Jakobura/PhysiMat-RAG-Materials-Science/releases/tag/v0.1.0-alpha.1) is archived on Zenodo: **[10.5281/zenodo.25817627](https://doi.org/10.5281/zenodo.25817627)**. Cite this DOI when using that specific software archive.
