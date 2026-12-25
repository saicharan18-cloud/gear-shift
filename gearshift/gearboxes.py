# ──────────────────────────────────────────────────────────────────────────
# GearShift: the two-way gearbox engine, LG-7
# Part 1, written by: Bezawada Satya Rugved
# Tickets: GS-1 (merged), GS-6 (merged), GS-12 (merged)
# ──────────────────────────────────────────────────────────────────────────
"""Part 1: gearbox data (the lead). GS-1, GS-6, GS-12.

A gearbox's gear ratios are the roots of its equation. This file builds
equations from ratios, checks the whole catalogue, and designs new two-way
gearboxes.
"""

from __future__ import annotations

import numpy as np

from gearshift.shared import BASE_SPEED, PAIR_TOL, same_coeff, sorted_roots


# ── GS-1 ─────────────────────────────────────────────────────────────────
# GS-1: A gearbox's equation from its gear ratios. Written by Bezawada Satya Rugved. Status: merged.


def equation_from_ratios(ratios) -> list:
    """The equation whose roots are the gear ratios, as a list (rule 1).

    Form (x - r1)(x - r2)... with np.poly. Return plain floats.

    Example:
        equation_from_ratios([2, 0.5])  ->  [1.0, -2.5, 1.0]
    """
    return [float(c) for c in np.poly(ratios)]
    raise NotImplementedError("GS-1")


def ratios_from_equation(coeffs) -> list:
    """The gear ratios back from an equation: its roots, in the team's order (rule 2).

    Use np.roots, then shared.sorted_roots.

    Example:
        ratios_from_equation([1, -2.5, 1])  ->  [2.0, 0.5]
    """
    return list(sorted_roots(np.roots(coeffs)))
    raise NotImplementedError("GS-1")


def belt_speeds(ratios) -> list:
    """The belt speed of each gear, in metres a minute (rule 5), fastest first.

    Example:
        belt_speeds([0.5, 2])  ->  [120.0, 30.0]
    """
    return sorted((float(BASE_SPEED * r) for r in ratios), reverse=True)
    raise NotImplementedError("GS-1")


# ── GS-6 ─────────────────────────────────────────────────────────────────
# GS-6: Check all 40 gearboxes in the catalogue. Written by Bezawada Satya Rugved. Status: merged.


def is_two_way(ratios) -> bool:
    """True when every gear has its reverse in the same gearbox (rule 3).
    A gear r needs a gear s with |r * s - 1| <= PAIR_TOL. The gears 1 and -1
    are their own reverse.
    Example:
        is_two_way([2, 1, 0.5])   ->  True
        is_two_way([2, 0.55])     ->  False
    """
    ratios = list(ratios)
    for i, r in enumerate(ratios):
        if r == 1 or r == -1:
            continue
        if not any(abs(r * s - 1) <= PAIR_TOL
                    for j, s in enumerate(ratios) if j != i):
            return False
    return True
    raise NotImplementedError("GS-6")


def check_catalogue(catalogue: dict) -> dict:
    """Every gearbox's equation and whether it is two-way.

    `catalogue` is shared.read_catalogue's dict. Return
    {gearbox id: {"equation": list, "two_way": bool}}, in the catalogue's order.

    Example:
        check_catalogue({"G1": {"name": "x", "ratios": [2, 0.5]}})
            ->  {"G1": {"equation": [1.0, -2.5, 1.0], "two_way": True}}
    """
    return {
        gid: {
            "equation": equation_from_ratios(box["ratios"]),
            "two_way": is_two_way(box["ratios"]),
        }
        for gid, box in catalogue.items()
    }
    raise NotImplementedError("GS-6")


def not_two_way(catalogue: dict) -> list:
    """The ids of the gearboxes that are NOT two-way, sorted.

    Example:
        not_two_way({"G1": {"name": "a", "ratios": [2, 0.5]}, "G2": {"name": "b", "ratios": [4, 0.3]}})  ->  ["G2"]
    """
    return sorted(
        gid for gid, box in catalogue.items() if not is_two_way(box["ratios"])
    )
    raise NotImplementedError("GS-6")


# ── GS-12 ────────────────────────────────────────────────────────────────
# GS-12: The gearbox designer. Written by Bezawada Satya Rugved. Status: merged.


def design_ratios(forward) -> list:
    """A two-way design: each forward ratio and its reverse 1/r, fastest first.

    Example:
        design_ratios([4, 2])  ->  [4.0, 2.0, 0.5, 0.25]
    """
    ratios = []
    for r in forward:
        r_float = float(r)
        ratios.append(r_float)
        ratios.append(1.0 / r_float)
    return list(sorted_roots(ratios))
    raise NotImplementedError("GS-12")


def design_equation(forward) -> list:
    """The equation of the two-way design, as a list (rule 1).

    Example:
        design_equation([2])  ->  [1.0, -2.5, 1.0]
    """
    
    return equation_from_ratios(design_ratios(forward))
    raise NotImplementedError("GS-12")


def design_is_reciprocal(forward) -> bool:
    """True when the design's equation reads the same forwards and backwards (rule 4).

    Example:
        design_is_reciprocal([2, 4])  ->  True
    """
    eq = design_equation(forward)
    flat_eq = [
        float(x) if not isinstance(x, (list, tuple)) else float(x[0])
        for x in eq
        ]
    scale = max((abs(c) for c in flat_eq), default=0.0)
    return all(same_coeff(a, b, scale) for a, b in zip(flat_eq, reversed(flat_eq)))
    raise NotImplementedError("GS-12")
