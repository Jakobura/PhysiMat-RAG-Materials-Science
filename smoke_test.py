import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from physimat_rag.ingestion.loaders import load_document
from physimat_rag.ingestion.chunking import chunk_records
from physimat_rag.physics.tools import photon_energy_ev

sample = ROOT / "sample_data" / "agnp_characterization.csv"
records = load_document(sample.name, sample.read_bytes())
chunks = chunk_records(records, 1200, 200)

assert len(records) == 3
assert len(chunks) == 3
assert 1.9 < photon_energy_ev(620) < 2.1

print("PhysiMat-RAG smoke test passed.")
print(f"Loaded records: {len(records)}")
print(f"Chunks: {len(chunks)}")
