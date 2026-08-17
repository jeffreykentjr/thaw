"""Pytest bootstrap for the openreward test suite.

test_local.py uses bare intra-package imports (``from sim_manager import ...``)
so it can also be run directly as a script from this directory. When pytest is
invoked from the repository root (``python3 -m pytest openreward/``) that
directory is not on sys.path, so those bare imports fail at collection. Adding
it here keeps both invocations working without rewriting the test imports.
"""

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
