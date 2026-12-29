import math
import re

H_EV_S = 4.135667696e-15
C_M_S = 299792458.0


def photon_energy_ev(wavelength_nm: float) -> float:
    wavelength_m = wavelength_nm * 1e-9
    return H_EV_S * C_M_S / wavelength_m


def bragg_d_spacing_angstrom(two_theta_deg: float, wavelength_angstrom: float = 1.5406, order: int = 1) -> float:
    theta = math.radians(two_theta_deg / 2.0)
    return order * wavelength_angstrom / (2.0 * math.sin(theta))


def scherrer_size_nm(
    beta_deg: float,
    two_theta_deg: float,
    wavelength_nm: float = 0.15406,
    shape_factor: float = 0.9,
) -> float:
    theta = math.radians(two_theta_deg / 2.0)
    beta_rad = math.radians(beta_deg)
    return (shape_factor * wavelength_nm) / (beta_rad * math.cos(theta))


def detect_and_calculate(question: str):
    q = question.lower()
    results = []

    nm_matches = re.findall(r"(\d+(?:\.\d+)?)\s*nm", q)
    if ("photon" in q or "energy" in q) and nm_matches:
        wl = float(nm_matches[0])
        results.append(
            {
                "tool": "photon_energy",
                "input": {"wavelength_nm": wl},
                "result": {"energy_eV": photon_energy_ev(wl)},
                "relationship": "E = hc/lambda",
            }
        )

    two_theta_match = re.search(r"(?:2theta|2-theta|2θ)\s*(?:=|of)?\s*(\d+(?:\.\d+)?)", q)
    if ("bragg" in q or "d-spacing" in q or "d spacing" in q) and two_theta_match:
        val = float(two_theta_match.group(1))
        results.append(
            {
                "tool": "bragg_d_spacing",
                "input": {"two_theta_deg": val, "wavelength_angstrom": 1.5406},
                "result": {"d_angstrom": bragg_d_spacing_angstrom(val)},
                "relationship": "n lambda = 2 d sin(theta)",
            }
        )

    return results
