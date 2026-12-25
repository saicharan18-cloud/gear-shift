"""Shared helpers. READ-ONLY: every part uses these, so nobody edits them.

Nothing here does a ticket's work. It reads the client's files and fixes the
few rules the whole team must agree on.

The team's rules:

1. An equation is a list of its coefficients, highest power first, the way
   np.poly, np.roots, np.polyval and np.polydiv use them:
   x^2 - 2.5x + 1 is [1, -2.5, 1].
2. Roots and gear ratios are listed with ``sorted_roots``: largest real part
   first. A real root is a plain float. A root that is not real stays a
   complex number.
3. A forward gear r and a reverse gear s are a pair when
   |r * s - 1| <= PAIR_TOL. A direct gear (1) and a reverse direct gear (-1)
   are their own pair.
4. Two coefficients are equal when they differ by at most COEF_TOL times
   the size of the largest coefficient.
5. A belt speed is BASE_SPEED (60 metres a minute) times the gear ratio. A
   mill's request is met when a speed is within MATCH_LIMIT (5%) of it.
"""

from __future__ import annotations

import csv
import io

import numpy as np

BASE_SPEED = 60.0
PAIR_TOL = 0.001
COEF_TOL = 1e-6
IMAG_TOL = 1e-6
ZERO_TOL = 1e-9
MATCH_LIMIT = 0.05


def sorted_roots(values) -> list:
    """Roots in the team's order (rule 2): largest real part first, then largest imaginary part.

    Example:
        sorted_roots([0.5, 2.0])              ->  [2.0, 0.5]
        sorted_roots(np.roots([1, 0, 1]))     ->  [1j, -1j]
    """
    out = []
    for v in np.atleast_1d(np.asarray(values, dtype=complex)):
        re, im = float(v.real), float(v.imag)
        out.append(re + 0.0 if abs(im) <= IMAG_TOL else complex(re, im))
    return sorted(out, key=lambda z: (-round(complex(z).real, 9), -round(complex(z).imag, 9)))


def same_coeff(a: float, b: float, size: float) -> bool:
    """True when two coefficients are equal by rule 4. `size` is the largest coefficient's size."""
    return abs(float(a) - float(b)) <= COEF_TOL * max(1.0, float(size))


def read_catalogue(text: str) -> dict:
    """{gearbox id: {"name", "ratios"}} from the text of gearboxes.csv, in file order."""
    out = {}
    for r in csv.DictReader(io.StringIO(text)):
        out[r["gearbox"]] = {"name": r["name"], "ratios": [float(x) for x in r["ratios"].split("|")]}
    return out


def read_requests(text: str) -> list:
    """One dict per mill request from the text of mill_requests.csv: request, mill, speed (m/min)."""
    return [{"request": r["request"], "mill": r["mill"], "speed": float(r["speed_m_per_min"])}
            for r in csv.DictReader(io.StringIO(text))]
