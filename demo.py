"""Show the project working on the client's data.

    python demo.py            every part, in order
    python demo.py <part>     one part only, the part is its file name without .py

Each step calls the team's own code with the client's files in data/ and
prints what it returns. A part that is not written yet, or stops with an
error, is reported and the demo carries on with the next step.

Needs Python 3.10+ and NumPy:   pip install numpy
"""

from __future__ import annotations

import csv
import importlib
import io
import json
import os
import re
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.chdir(HERE)  # the client's files are read from data/
try:
    sys.stdout.reconfigure(errors="replace")  # Windows terminals that cannot show every character
except AttributeError:
    pass

MAX_ITEMS = 8  # longer lists and tables are cut short when printed
STEP_SECONDS = 60  # a step that runs longer is skipped, so the demo always finishes


def _run_step(run):
    """One step, with a time limit. A part that never returns, or quits Python, cannot stop the demo."""
    box = {}

    def go():
        try:
            box["value"] = run()
        except BaseException as e:  # noqa: BLE001
            box["error"] = e

    worker = threading.Thread(target=go, daemon=True)
    worker.start()
    worker.join(STEP_SECONDS)
    if worker.is_alive():
        raise TimeoutError(f"it ran for more than {STEP_SECONDS} seconds, so it was skipped")
    error = box.get("error")
    if isinstance(error, (SystemExit, KeyboardInterrupt)):
        raise RuntimeError("the code tried to stop Python")
    if error is not None:
        raise error
    return box.get("value")


def text(name: str) -> str:
    """The text of one of the client's files in data/."""
    return (HERE / "data" / name).read_text(encoding="utf-8")


def from_json(name: str):
    return json.loads(text(name))


def rows(name: str) -> list[dict]:
    """The rows of a CSV file in data/, as dicts of strings."""
    return list(csv.DictReader(io.StringIO(text(name))))


def part(name: str):
    """One part of the package, imported only when a step needs it."""
    return importlib.import_module(f"{PACKAGE}.{name}")


def _plain(value):
    if hasattr(value, "tolist"):
        value = value.tolist()
    if isinstance(value, tuple):
        value = list(value)
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_plain(v) for v in value]
    if isinstance(value, complex):
        return complex(round(value.real, 4), round(value.imag, 4))
    if isinstance(value, float):
        return round(value, 4) + 0.0  # never "-0.0"
    return value


def _short(value) -> str:
    if isinstance(value, list) and len(value) > MAX_ITEMS:
        return "[" + ", ".join(_short(v) for v in value[:MAX_ITEMS]) + f", ... ({len(value)} in all)]"
    if isinstance(value, list):
        return "[" + ", ".join(_short(v) for v in value) + "]"
    if isinstance(value, dict):
        items = list(value.items())
        body = ", ".join(f"{k!r}: {_short(v)}" for k, v in items[:MAX_ITEMS])
        return "{" + body + (f", ... ({len(items)} in all)" if len(items) > MAX_ITEMS else "") + "}"
    return repr(value)


def show(value) -> str:
    """A result as readable lines: tables row by row, everything else on one line."""
    value = _plain(value)
    if isinstance(value, list) and value and all(isinstance(r, list) for r in value):
        lines = [_short(r) for r in value[:MAX_ITEMS]]
        if len(value) > MAX_ITEMS:
            lines.append(f"... ({len(value)} rows in all)")
        return "\n".join(lines)
    if isinstance(value, dict) and len(value) > 1 and len(_short(value)) > 100:
        items = list(value.items())
        lines = [f"{k}: {_short(v)}" for k, v in items[:MAX_ITEMS]]
        if len(items) > MAX_ITEMS:
            lines.append(f"... ({len(items)} in all)")
        return "\n".join(lines)
    return _short(value)


def author(name: str) -> str:
    try:
        head = (HERE / PACKAGE / f"{name}.py").read_text(encoding="utf-8").splitlines()[:6]
    except OSError:
        return ""
    for line in head:
        m = re.match(r"#\s*(Part \d+|This file), written by:\s*(.+)", line)
        if m:
            return f"{m.group(1)}, written by {m.group(2).strip()}"
    return ""


def main() -> int:
    try:
        import numpy  # noqa: F401
    except ImportError:
        print("NumPy is not installed. Install it, then run this again:\n\n    pip install numpy\n")
        return 1
    only = sys.argv[1].removesuffix(".py") if len(sys.argv) > 1 else None
    parts = list(dict.fromkeys(step[0] for step in STEPS))
    if only and only not in parts:
        print(f"No part called {only}. The parts are: {', '.join(parts)}")
        return 1
    print(TITLE)
    print(INTRO)
    done = {"ran": 0, "todo": 0, "error": 0}
    current = None
    for name, ticket, title, run in STEPS:
        if only and name != only:
            continue
        if name != current:
            current = name
            who = author(name)
            print(f"\n=== {PACKAGE}/{name}.py" + (f"  ({who})" if who else ""))
        print(f"\n{ticket}: {title}")
        try:
            result = _run_step(run)
        except NotImplementedError:
            done["todo"] += 1
            print("   not written yet")
            continue
        except Exception as e:  # noqa: BLE001  (one broken step must not stop the demo)
            done["error"] += 1
            print(f"   stopped with an error: {type(e).__name__}: {e}")
            continue
        done["ran"] += 1
        for line in show(result).splitlines():
            print(f"   {line}")
    print(f"\n{done['ran']} step(s) ran, {done['todo']} not written yet, {done['error']} stopped with an error.")
    return 0


# ── This project's steps ─────────────────────────────────────────────────

PACKAGE = "gearshift"
TITLE = "GearShift: the two-way gearbox engine"
INTRO = "Which gearboxes run both ways, the gear ratios behind each equation, and the gear that best meets each rice mill's belt speed."


def _s():
    return part("shared")


def _catalogue():
    return _s().read_catalogue(text("gearboxes.csv"))


def _eqs(name, key="equations"):
    return from_json(name)[key]


def _first(d, n=5):
    return dict(list(d.items())[:n])


STEPS = [
    ("gearboxes", "GS-1", "The gear ratios back from each practice gearbox's equation",
     lambda: [part("gearboxes").ratios_from_equation(part("gearboxes").equation_from_ratios(g["ratios"] if isinstance(g, dict) else g))
              for g in from_json("practice_gearboxes.json")["gearboxes"][:4]]),
    ("gearboxes", "GS-1", "Belt speed of each gear of the first gearbox in the catalogue (m/min, fastest first)",
     lambda: part("gearboxes").belt_speeds(next(iter(_catalogue().values()))["ratios"])),
    ("gearboxes", "GS-6", "Gearboxes in the catalogue that are NOT two-way",
     lambda: part("gearboxes").not_two_way(_catalogue())),
    ("gearboxes", "GS-12", "A two-way design for the first mill's request: ratios and its equation",
     lambda: (lambda d: {"mill": d["mill"], "ratios": part("gearboxes").design_ratios(d["forward"]),
                         "equation": part("gearboxes").design_equation(d["forward"])})(from_json("design_requests.json")["designs"][0])),
    ("reciprocal", "GS-2", "Kind of each test equation, first ones",
     lambda: _first({e["id"]: part("reciprocal").kind_of(e["coeffs"]) for e in _eqs("test_polynomials.json", "polynomials")}, 6)),
    ("reciprocal", "GS-7", "Odd-degree equations with the unit root divided out",
     lambda: _first({e["id"]: part("reciprocal").remove_unit_root(e["coeffs"]) for e in _eqs("odd_equations.json")}, 4)),
    ("reciprocal", "GS-13", "All six roots of each degree-6 equation",
     lambda: _first({e["id"]: part("reciprocal").solve_sextic(e["coeffs"]) for e in _eqs("sextics.json")}, 3)),
    ("substitution", "GS-3", "The gear and its reverse for each speed sum",
     lambda: {k: part("substitution").pair_from_sum(k) for k in from_json("speed_sums.json")["sums"][:5]}),
    ("substitution", "GS-8", "All four roots of each degree-4 equation",
     lambda: _first({e["id"]: part("substitution").solve_quartic(e["coeffs"]) for e in _eqs("quartics.json")}, 4)),
    ("substitution", "GS-14", "Every test equation solved, checked against NumPy",
     lambda: {"agree": sum(part("substitution").agrees_with_numpy(e["coeffs"]) for e in _eqs("test_equations.json")),
              "out of": len(_eqs("test_equations.json"))}),
    ("transforms", "GS-4", "Each equation turned into the one whose roots are the reverses (1/r)",
     lambda: {e["id"]: part("transforms").reciprocal_transform(e["coeffs"]) for e in _eqs("transform_cases.json")}),
    ("transforms", "GS-9", "Each equation with every gear made k times faster",
     lambda: {e["id"]: part("transforms").scale_roots(e["coeffs"], e["k"]) for e in _eqs("transform_cases.json")}),
    ("transforms", "GS-15", "Suppliers' proposed gearboxes that cannot be built (a gear that is not a real number)",
     lambda: part("transforms").cannot_be_built({e["id"]: e["coeffs"] for e in _eqs("proposed_equations.json")})),
    ("verify", "GS-10", "How far each proposed root is from making its equation true",
     lambda: {e["id"]: part("verify").residuals(e["coeffs"], e["proposed"]) for e in _eqs("root_checks.json")}),
    ("verify", "GS-16", "The two-way gearbox that meets each mill's request (None: no gear within 5%)",
     lambda: part("verify").match_requests(_s().read_requests(text("mill_requests.csv")), _catalogue(),
                                           from_json("two_way.json")["gearboxes"])),
]


if __name__ == "__main__":
    raise SystemExit(main())
