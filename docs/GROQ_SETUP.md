# Groq Setup for PhysiMat-RAG

## 1. Create a Groq API key

Go to the Groq Console and create an API key.

## 2. Configure the project

Copy:

`.env.example`

to:

`.env`

Then edit `.env`:

```env
GROQ_API_KEY=your_real_groq_key
GROQ_MODEL=openai/gpt-oss-20b
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
TOP_K=5
CHUNK_SIZE=1200
CHUNK_OVERLAP=200
```

Do not place quotes around the API key unless your shell requires them.

## 3. Run

Windows:

```bat
run_windows.bat
```

Manual:

```bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```

## 4. First test

Upload the files in `sample_data/`, process them, then ask:

> Which sample has the smallest reported particle size?

A grounded answer should identify Sample C using the uploaded evidence.

## 5. Security

`.env` is intentionally excluded by `.gitignore`. Never submit, email, publish, or commit the real API key.
