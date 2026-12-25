#!/usr/bin/env bash
# Runs the project:  bash RUN_DEMO_MAC_LINUX.sh            (the whole project)
#                    bash RUN_DEMO_MAC_LINUX.sh <part>     (one part: gearboxes, reciprocal, substitution, transforms, verify)
cd "$(dirname "$0")"
PY=$(command -v python3 || command -v python)
if [ -z "$PY" ]; then
  echo "Python is not installed. Install Python 3.10 or newer from https://www.python.org/downloads/"
  exit 1
fi
if ! "$PY" -c "import numpy" >/dev/null 2>&1; then
  echo "Installing NumPy, needed once..."
  "$PY" -m pip install --quiet numpy pytest || "$PY" -m pip install --quiet --user numpy pytest
fi
"$PY" demo.py "$@"
