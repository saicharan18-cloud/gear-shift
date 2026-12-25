# ──────────────────────────────────────────────────────────────────────────
# GearShift: the two-way gearbox engine, LG-7
# Part 5, written by: Gangula Vignesh
# Tickets: GS-10 (merged), GS-16 (merged)
# ──────────────────────────────────────────────────────────────────────────
"""Part 5: verification and the catalogue report. GS-10, GS-16 (and the notes GS-5, GS-16).

A root is only a root once it is checked: put it back into the equation, or
look where the curve crosses zero. The catalogue report then matches each
mill's request to a gear.
"""

from __future__ import annotations

import numpy as np

from gearshift.shared import BASE_SPEED, MATCH_LIMIT


# ── GS-10 ────────────────────────────────────────────────────────────────
# GS-10: Check a root: by putting it back, and on a graph. Written by Gangula Vignesh. Status: merged.
def residuals(coeffs, xs) -> list:
    c = np.asarray(coeffs, dtype=float)
    x = np.asarray(xs, dtype=float)
    vals = np.abs(np.polyval(c, x))
    return [float(v) for v in np.atleast_1d(vals)]

def is_root(coeffs, x: float, tol: float = 1e-6) -> bool:
    """True when |p(x)| <= tol times the sum of the sizes of the coefficients.

    Example:
        is_root([1, -2.5, 1], 0.5)  ->  True
    """
    c_arr = np.asarray(coeffs, dtype=float)
    residual = float(abs(np.polyval(c_arr, float(x))))
    scale = float(np.sum(np.abs(c_arr)))
    return bool(residual <= tol * scale)


def sign_change_roots(coeffs, lo: float, hi: float, steps: int = 1299) -> list:
    c_arr = np.asarray(coeffs, dtype=float)
    x = np.linspace(lo, hi, steps + 1)
    y = np.polyval(c_arr, x)
    roots = []

    for i in range(len(x)):
        if y[i] == 0:
            roots.append(float(x[i]))
        elif i < len(x) - 1 and y[i] * y[i + 1] < 0:
            roots.append(float((x[i] + x[i + 1]) / 2))
    return roots
    


# ── GS-16 ────────────────────────────────────────────────────────────────
# GS-16: The catalogue report: a gear for each mill request. Written by Gangula Vignesh. Status: merged.


def best_gear(speed: float, catalogue: dict, two_way: list):
    """The two-way gearbox gear closest to a requested belt speed, if close enough.

    Only gearboxes in `two_way`, in the catalogue's order, and only their
    forward-running gears (ratio above 0). A gear's speed is BASE_SPEED times
    its ratio. The gap is |gear speed - speed| / speed. Return
    {"gearbox", "ratio", "gap"} for the smallest gap if it is at most
    MATCH_LIMIT, else None. On a tie, the first one found wins.

    Example:
        best_gear(118, {"G1": {"name": "a", "ratios": [2, 0.5]}}, ["G1"])
            ->  {"gearbox": "G1", "ratio": 2.0, "gap": 0.01694915...}
    """
    if speed is None or float(speed) <=0:
        return None

    target_speed = float(speed)
    allowed = set(two_way)
    best = None

    for gearbox_id, info in catalogue.items():
        if gearbox_id not in allowed:
            continue

        ratios = info.get("ratios", []) if isinstance(info, dict) else []

        for ratio in ratios:
            ratio_val = float(ratio)

            if ratio_val <= 0:
                continue

            gear_speed = BASE_SPEED * ratio_val
            gap = abs(gear_speed - target_speed) / target_speed

            if gap <= MATCH_LIMIT:
                if best is None or gap < best["gap"]:
                    best = {
                        "gearbox": gearbox_id,
                        "ratio": ratio_val,
                        "gap": float(gap),
                    }
    return best



def match_requests(requests: list, catalogue: dict, two_way: list) -> dict:
    """{request id: gearbox id, or None when no two-way gear is within 5%}.

    `requests` is shared.read_requests's list.

    Example:
        match_requests([{"request": "M1", "mill": "a", "speed": 118}], {"G1": {"name": "a", "ratios": [2, 0.5]}}, ["G1"])
            ->  {"M1": "G1"}
    """
    result = {}

    for req in requests:
        req_id = req["request"]
        match = best_gear(req["speed"], catalogue, two_way)

        if match is None:
            result[req_id] = None
        else:
            result[req_id] = match["gearbox"] 
    return result

def unmet_requests(requests: list, catalogue: dict, two_way: list) -> list:
    """The request ids no two-way gear meets, in file order.

    Example:
        unmet_requests([{"request": "M1", "mill": "a", "speed": 300}], {"G1": {"name": "a", "ratios": [2, 0.5]}}, ["G1"])  ->  ["M1"]
    """
    unmet = []
    for req in requests:
        match = best_gear(req["speed"], catalogue, two_way)

        if match is None:
            unmet.append(req["request"])

        

    return unmet
