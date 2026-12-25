# ──────────────────────────────────────────────────────────────────────────
# GearShift: the two-way gearbox engine, LG-7
# Part 4, written by: Kyama Ramacharan Teja
# Tickets: GS-4 (merged), GS-9 (merged), GS-15 (merged)
# ──────────────────────────────────────────────────────────────────────────
"""Part 4: transformations. GS-4, GS-9, GS-15.

Changing a gearbox changes its equation's roots in a fixed way: reversing it
turns every ratio r into 1/r, running it backwards turns r into -r, and a
bigger pulley turns r into k r. Each is a simple change to the coefficients.
"""

from __future__ import annotations

import numpy as np

from gearshift.shared import IMAG_TOL, sorted_roots


# ── GS-4 ─────────────────────────────────────────────────────────────────
# GS-4: Turn a gearbox round: the reciprocal transformation. Written by Kyama Ramacharan Teja. Status: merged.


def reciprocal_transform(coeffs) -> list:
    """The equation whose roots are 1/r for every root r: the coefficients reversed.

    Reverse the list, then divide by its first number so it starts with 1.

    Example:
        reciprocal_transform([1, -5, 6])  ->  [1.0, -0.8333333333, 0.1666666667]   (roots 1/2 and 1/3)
    """
    reversed_coeffs = list(coeffs)[::-1]
    frist = reversed_coeffs[0]
    return [c / frist for c in reversed_coeffs]



def roots_become_reciprocals(coeffs) -> bool:
    """True when the transformed equation's roots are exactly 1/r for the original roots r (to 4 places).

    Example:
        roots_become_reciprocals([1, -5, 6])  ->  True
    """
    
    if not coeffs or coeffs[-1] == 0:
        return false
    original_roots = np.roots(coeffs)
    if np.any(np.isclose(original_roots, 0)):
        return false


    transformed_coeffs = reciprocal_transform(coeffs)
    transformed_roots = np.roots(transformed_coeffs)

    expected_roots = np.sort_complex(1.0 / original_roots)
    actual_roots = np.sort_complex(transformed_roots)

    if expected_roots.shape != actual_roots.shape:
        return false
    return bool(np.allclose(expected_roots, actual_roots, atol=1e-4, rtol=1e-4))


# ── GS-9 ─────────────────────────────────────────────────────────────────
# GS-9: Run it backwards, make it faster. Written by Kyama Ramacharan Teja. Status: merged.


def negate_roots(coeffs) -> list:
    """The equation whose roots are -r: the gearbox run backwards.

    Put -x for x: the coefficient of x^p is multiplied by (-1)^p. With the
    list highest power first, entry i is the power n - i. Then divide by the
    first number so the list starts with 1.

    Example:
        negate_roots([1, -5, 6])  ->  [1.0, 5.0, 6.0]   (roots -2 and -3)
    """
    if not coeffs:
        return []
    n = len(coeffs) - 1
    negated = [c * ((-1) ** (n - i)) for i, c in enumerate(coeffs)]
    first = negated[0]
    return [c / first for c in negated]


def scale_roots(coeffs, k: float) -> list:
    """The equation whose roots are k r: every gear made k times faster.

    Put x/k for x and multiply through by k^n: entry i is multiplied by k^i.

    Example:
        scale_roots([1, -5, 6], 2)  ->  [1.0, -10.0, 24.0]   (roots 4 and 6)
    """
    if not coeffs:
        return []
    scaled = [c * (k**i) for i, c in enumerate(coeffs)]
    first = scaled[0]
    return [c / first for c in scaled]

# ── GS-15 ────────────────────────────────────────────────────────────────
# GS-15: Gears nobody can build: roots that are not real. Written by Kyama Ramacharan Teja. Status: merged.


def nonreal_roots(coeffs) -> list:
    """The roots that are not real (imaginary part bigger than IMAG_TOL), in the team's order.

    Example:
        nonreal_roots([1, -2, 2])  ->  [(1+1j), (1-1j)]
    """
    roots = np.roots(np.array(coeffs, dtype=float))
    return sorted_roots([r for r in roots if abs(r.imag) > IMAG_TOL])


def conjugates_paired(coeffs) -> bool:
    """True when every non-real root a + bi comes with a - bi (to 4 places).

    Example:
        conjugates_paired([1, -2, 2])  ->  True
    """
    found = nonreal_roots(coeffs)
    wanted = [z.conjugate() for z in found]
    return sorted_roots(np.round(found, 4)) == sorted_roots(np.round(wanted, 4))


def cannot_be_built(equations: dict) -> list:
    """The ids of the equations with a root that is not real (a gear nobody can make), sorted.

    `equations` is {id: coeffs}.

    Example:
        cannot_be_built({"A": [1, -2, 2], "B": [1, -2.5, 1]})  ->  ["A"]
    """
    return [eid for eid, coeffs in equations.items() if nonreal_roots(coeffs)]
