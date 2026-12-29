from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from physimat_rag.ingestion.chunking import chunk_text


def test_chunk_text_splits_long_text():
    text = "Materials science sentence. " * 200
    chunks = chunk_text(text, 500, 50)
    assert len(chunks) > 1
    assert all(len(c) > 0 for c in chunks)
