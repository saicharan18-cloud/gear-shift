# ──────────────────────────────────────────────────────────────────────────
# GearShift: the two-way gearbox engine, LG-7
# Part 3, written by: Agolu Sai Charan
# Tickets: GS-3 (merged), GS-8 (merged), GS-14 (merged)
# ──────────────────────────────────────────────────────────────────────────
"""Part 3: the substitution method. GS-3, GS-8, GS-14.

A reciprocal equation is solved by halving its degree: put y = x + 1/x,
solve for y, then turn each y back into a gear and its reverse.
"""

from __future__ import annotations

import numpy as np

from gearshift.shared import ZERO_TOL, sorted_roots


# ── GS-3 ─────────────────────────────────────────────────────────────────
# GS-3: A gear and its reverse from their sum. Written by Agolu Sai Charan. Status: merged.
import math

def pair_from_sum(k: float):
    """The gear and its reverse whose sum is k: the roots of x + 1/x = k.

    Multiply by x: x² - k x + 1 = 0, so x = (k ± √(k² - 4)) / 2. Return
    [larger, smaller] as plain floats. When |k| < 2 there is no real gear:
    return None.

    Example:
        pair_from_sum(2.5)  ->  [2.0, 0.5]
        pair_from_sum(1.5)  ->  None
    """
    discriminant = k*k - 4.0
    if discriminant< 0:
        return None
    sqrt_disc = math.sqrt(discriminant)
    larger = float((k + sqrt_disc)/ 2.0)
    smaller = float((k - sqrt_disc) / 2.0)
    return [larger ,smaller]
    


def sum_of_pair(r: float) -> float:
    """The sum r + 1/r of a gear and its reverse.

    Example:
        sum_of_pair(4)  ->  4.25
    """
    return float(r + 1.0 / r)
   


# ── GS-8 ─────────────────────────────────────────────────────────────────
# GS-8: Degree 4 by substitution. Written by Agolu Sai Charan. Status: merged.


def quartic_to_quadratic(coeffs) -> list:
    """The quadratic in y = x + 1/x for a symmetric degree-4 equation [a, b, c, b, a].

    Divide by x²: a(x² + 1/x²) + b(x + 1/x) + c = 0. With x² + 1/x² = y² - 2
    this is a y² + b y + (c - 2a) = 0.

    Example:
        quartic_to_quadratic([1, -6.75, 12.625, -6.75, 1])  ->  [1.0, -6.75, 10.625]
    """
    a, b, c, _, _ = coeffs
    return [float(a), float(b), float(c-2*a)]


def solve_quartic(coeffs) -> list:
    """All four roots of a symmetric degree-4 equation, in the team's order.

    Solve the quadratic in y (np.roots). Each y gives x² - y x + 1 = 0: solve
    that too. Return shared.sorted_roots of all four.

    Example:
        solve_quartic([1, -6.75, 12.625, -6.75, 1])  ->  [4.0, 2.0, 0.5, 0.25]
    """
    quad = quartic_to_quadratic(coeffs)
    y_roots = np.roots(quad)

    x_roots = []
    for y in y_roots:
        x_roots.extend(np.roots([1, -y, 1]))

    return sorted_roots(x_roots)


# ── GS-14 ────────────────────────────────────────────────────────────────
# GS-14: The solver: any reciprocal equation up to degree 6. Written by Agolu Sai Charan. Status: merged.



def solve_reciprocal(coeffs) -> list:
    """All the roots of any reciprocal equation up to degree 6, in the team's order.

    Steps:
      1. While x = 1 or x = -1 is a root (np.polyval is 0 there, within
         ZERO_TOL times the largest coefficient), keep it and divide it out
         with np.polydiv.
      2. What is left is symmetric of even degree 2m. Build its polynomial in
         y = x + 1/x: with T0 = 2, T1 = y and T(k) = y T(k-1) - T(k-2),
         x^k + x^-k = T(k), so the equation is c[m] + sum over k of c[m-k] T(k).
      3. Solve for y with np.roots, then each x² - y x + 1 = 0.

    Example:
        solve_reciprocal([1, -3.5, 3.5, -1])  ->  [2.0, 1.0, 0.5]
    """

    p = np.trim_zeros(np.array(coeffs, dtype=float), "f")
    if p.size == 0:
        raise ValueError("zero polynomial")
    tol = ZERO_TOL * np.max(np.abs(p))
    roots = []

    # Step 1: keep x = 1 / x = -1 while they are roots, divide them out
    found = True
    while found and len(p) > 1:
        found = False
        for r, divisor in ((1.0, [1.0, -1.0]), (-1.0, [1.0, 1.0])):
            if abs(np.polyval(p, r)) <= tol:
                roots.append(r)
                p, _rem = np.polydiv(p, divisor)  # remainder ~ 0: root verified by polyval
                found = True
                break

    # Step 2: even-degree symmetric part -> polynomial in y = x + 1/x
    n = len(p) - 1
    if n > 0:
        m = n // 2
        T = [np.array([2.0]), np.array([1.0, 0.0])]  # T0 = 2, T1 = y
        for k in range(2, m + 1):
            T.append(np.polysub(np.polymul([1.0, 0.0], T[k - 1]), T[k - 2]))
        poly_y = np.array([p[m]])
        for k in range(1, m + 1):
            poly_y = np.polyadd(poly_y, p[m - k] * T[k])

        # Step 3: solve for y, then x^2 - y x + 1 = 0
        for y in np.roots(poly_y):
            roots.extend(np.roots([1.0, -y, 1.0]))

    return sorted_roots(roots)



def agrees_with_numpy(coeffs) -> bool:

    """True when solve_reciprocal gives the same roots as np.roots, to 4 decimal places.

    Example:
        agrees_with_numpy([1, -2.5, 1])  ->  True

    """
    mine = sorted_roots(np.round(solve_reciprocal(coeffs), 4))
    theirs = sorted_roots(np.round(np.roots(np.trim_zeros(np.array(coeffs, dtype=float), "f")), 4))
    return len(mine) == len(theirs) and mine == theirs

