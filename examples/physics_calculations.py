"""Offline, deterministic scientific tools demo; no API key or external files."""
from pathlib import Path
import math
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from physimat_rag.physics.tools import photon_energy_ev, bragg_d_spacing_angstrom
energy = photon_energy_ev(620.0)
spacing = bragg_d_spacing_angstrom(38.0, 1.5406)
assert math.isclose(energy, 2.0, rel_tol=0.03)
assert math.isclose(spacing, 2.366, rel_tol=0.01)
print(f"620 nm photon: {energy:.4f} eV")
print(f"2theta=38 degrees, Cu K-alpha: {spacing:.4f} angstrom")
print("PASS: deterministic physics relationships; not a test of LLM scientific accuracy.")
