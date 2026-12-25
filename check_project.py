"""Check the project before presenting it.

    python check_project.py

1. Imports every part of the package and lists its functions, marking the
   ones that are written and the ones still left as starter code.
2. Runs the team's tests (python -m pytest tests -q) if pytest is installed.

Needs Python 3.10+ and NumPy:   pip install numpy pytest
"""

from __future__ import annotations

import importlib
import inspect
import pkgutil
import ast
import subprocess
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

PACKAGE = "gearshift"


def is_written(source: str) -> bool:
    """Starter code is only a docstring and a NotImplementedError raise.

    A function with any other statement is written, even if the starter's
    raise line was left below the code (it never runs).
    """
    try:
        fn = ast.parse(textwrap.dedent(source)).body[0]
    except (SyntaxError, IndexError):
        return "NotImplementedError" not in source
    body = [
        s for s in getattr(fn, "body", [])
        if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))
        and not (isinstance(s, ast.Pass))
        and not (isinstance(s, ast.Raise) and "NotImplementedError" in ast.unparse(s))
    ]
    return bool(body)


def main() -> int:
    pkg = importlib.import_module(PACKAGE)
    missing = 0
    for info in sorted(pkgutil.iter_modules(pkg.__path__), key=lambda m: m.name):
        if info.name == "shared":
            continue
        print(f"\n{PACKAGE}/{info.name}.py")
        try:
            module = importlib.import_module(f"{PACKAGE}.{info.name}")
        except Exception as e:  # noqa: BLE001  (one broken part must not stop the check)
            missing += 1
            print(f"  could not be loaded: {type(e).__name__}: {e}")
            continue
        for name, fn in inspect.getmembers(module, inspect.isfunction):
            if fn.__module__ != module.__name__ or name.startswith("_"):
                continue
            try:
                source = inspect.getsource(fn)
            except OSError:
                source = ""
            written = is_written(source)
            missing += 0 if written else 1
            print(f"  {'written    ' if written else 'NOT WRITTEN'}  {name}")
    print(f"\n{missing} function(s) still left as starter code." if missing else "\nEvery function is written.")
    try:
        import pytest  # noqa: F401
    except ImportError:
        print("\npytest is not installed, so the tests were not run (pip install pytest).")
        return 0
    print("\nRunning the tests:\n")
    try:
        subprocess.call([sys.executable, "-m", "pytest", "tests", "-q"], cwd=HERE, timeout=300)
    except subprocess.TimeoutExpired:
        print("The tests ran for more than 5 minutes and were stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
