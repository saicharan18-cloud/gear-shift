# ──────────────────────────────────────────────────────────────────────────
# GearShift: the two-way gearbox engine, LG-7
# Part 2, written by: B Ravi Teja
# Tickets: GS-2 (merged), GS-7 (merged), GS-13 (merged)
# ──────────────────────────────────────────────────────────────────────────
"""Part 2: recognising reciprocal equations. GS-2, GS-7, GS-13.

A two-way gearbox's equation is reciprocal: its coefficients read the same
forwards and backwards (symmetric), or the same with every sign flipped
(anti-symmetric).
"""

from __future__ import annotations

import numpy as np

from gearshift.shared import same_coeff, sorted_roots


# ── GS-2 ─────────────────────────────────────────────────────────────────
# GS-2: Is this equation reciprocal?. Written by B Ravi Teja. Status: merged.


def kind_of(coeffs):
    """"symmetric", "anti-symmetric" or "neither" (rule 4 for equal coefficients).

    Symmetric: c[i] equals c[n - i] for every i. Anti-symmetric: c[i] equals
    -c[n - i] for every i. Check symmetric first.

    Example:
        kind_of([1, -2.5, 1])            ->  "symmetric"
        kind_of([1, -3.5, 3.5, -1])      ->  "anti-symmetric"
        kind_of([1, -2.5, 1.5])          ->  "neither"
    """
    a = np.asarray(coeffs, dtype=float).flatten()

    if len(a) < 2:
        return "neither"

    if not np.all(np.isfinite(a)):
        return "neither"

    if np.allclose(a, 0):
        return "neither"

    a = np.trim_zeros(a, trim="f")

    if len(a) < 2:
        return "neither"

    reverse = a[::-1]

    if np.allclose(a, reverse):
        return "symmetric"

    if np.allclose(a, -reverse):
        return "anti-symmetric"

    return "neither"


def is_reciprocal(coeffs):
    """True when the equation is symmetric or anti-symmetric.

    Example:
        is_reciprocal([2, -5, 2])  ->  True
    """
    return kind_of(coeffs) != "neither"


# ── GS-7 ─────────────────────────────────────────────────────────────────
# GS-7: Odd degrees: divide out the root 1 or −1. Written by B Ravi Teja. Status: merged.
def kind_of(coeffs):
    a = list(coeffs)
    n = len(a)

    if n < 2:
        return "neither"

    if all(x == 0 for x in a):
        return "neither"

    # Check symmetric polynomial
    symmetric = all(
        a[i] == a[n - 1 - i]
        for i in range(n)
    )

    if symmetric:
        return "symmetric"

    # Check anti-symmetric polynomial
    anti_symmetric = all(
        a[i] == -a[n - 1 - i]
        for i in range(n)
    )

    if anti_symmetric:
        return "anti-symmetric"

    return "neither"

def is_reciprocal(coeffs):
    return kind_of(coeffs) != "neither"

def unit_root(coeffs):
    a = list(coeffs)
    n = len(a) - 1

    if n < 1:
        return None

    kind = kind_of(a)

    # Anti-symmetric polynomial
    # Guaranteed root = 1
    if kind == "anti-symmetric":
        return 1

    # Symmetric polynomial with odd degree
    # Guaranteed root = -1
    if kind == "symmetric" and n % 2 == 1:
        return -1

    return None

def remove_unit_root(coeffs):
    a = list(coeffs)

    root = unit_root(a)

    if root is None:
        return a

    # Synthetic polynomial division
    quotient = [a[0]]

    for i in range(1, len(a) - 1):
        quotient.append(
            a[i] + root * quotient[-1]
        )

    # Calculate remainder
    remainder = a[-1] + root * quotient[-1]

    scale = max(
        (abs(x) for x in a),
        default=0
    )

    # Check division accuracy
    if abs(remainder) > 1e-6 * scale:
        return a

    return quotient

if __name__ == "__main__":

    # GS-2 tests

    assert kind_of(
        [1, -2.5, 1]
    ) == "symmetric"

    assert kind_of(
        [1, -3.5, 3.5, -1]
    ) == "anti-symmetric"

    assert kind_of(
        [1, -2.5, 1.5]
    ) == "neither"

    assert is_reciprocal(
        [2, -5, 2]
    ) is True

    assert is_reciprocal(
        [1, 2, 3]
    ) is False

    # GS-7 tests

    assert unit_root(
        [1, 2, 2, 1]
    ) == -1

    assert unit_root(
        [1, 0, -1]
    ) == 1

    assert unit_root(
        [1, 2, 1]
    ) is None

    assert remove_unit_root(
        [1, 0, -1]
    ) == [1, 1]

    assert remove_unit_root(
        [1, 2, 2, 1]
    ) == [1, 1, 1]

    print("All local tests passed!")




# ── GS-13 ────────────────────────────────────────────────────────────────
# GS-13: Degree 6 by substitution. Written by B Ravi Teja. Status: merged.

def sextic_to_cubic(coeffs) -> list:
    """
    Convert a symmetric degree-6 equation
    into a cubic using y = x + 1/x.
    """
    a, b, c, d, _, _, _ = coeffs

    return [
        a,
        b,
        c - 3 * a,
        d - 2 * b
    ]


def solve_sextic(coeffs) -> list:
    """
    Solve a symmetric degree-6 equation.
    Return all six roots in the team's order.
    """
    import numpy as np
    from . import shared

    cubic_coeffs = sextic_to_cubic(coeffs)

    y_roots = np.roots(cubic_coeffs)

    x_roots = []

    for y in y_roots:
        quadratic_coeffs = [1, -y, 1]

        roots = np.roots(quadratic_coeffs)

        x_roots.extend(roots)

    return shared.sorted_roots(x_roots)