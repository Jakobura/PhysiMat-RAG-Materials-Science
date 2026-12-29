from pathlib import Path
import sys
import math

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from physimat_rag.physics.tools import photon_energy_ev, bragg_d_spacing_angstrom


def test_photon_energy_620nm():
    value = photon_energy_ev(620.0)
    assert math.isclose(value, 2.0, rel_tol=0.03)


def test_bragg_spacing_positive():
    value = bragg_d_spacing_angstrom(38.0)
    assert value > 0
