"""Make the OpenReward SDK importable beside this package.

This package and the OpenReward SDK share the top-level name ``openreward``.
Whichever comes first on ``sys.path`` wins, and from the repository root that
is always this package, so ``from openreward.environments import ...`` used to
fail and ``server.py`` fell back to its local stubs even with the SDK
installed.

Importing this module appends the installed SDK's package directory to this
package's ``__path__``. A submodule this package does not have
(``environments``, ``api``, ``log_utils`` and the rest of the SDK) then loads
from the SDK, and the SDK's own absolute imports resolve the same way. None
of this package's module names collide with the SDK's;
``test_sdk_import.py`` checks that. The SDK's top-level names
(``openreward.OpenReward`` and so on) are not re-exported; import them from
their submodules. ``server.py`` imports this module before the SDK.
"""

from __future__ import annotations

import importlib.machinery
import os
import sys


def _sdk_package_dirs() -> list[str]:
    """Return the installed SDK's package directories, or [] when absent.

    Searches ``sys.path`` without the directory that holds this package, so
    the search cannot find this package again.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    own_root = os.path.dirname(here)
    search = []
    for entry in sys.path:
        resolved = os.path.abspath(entry or os.getcwd())
        if resolved != own_root:
            search.append(entry)
    spec = importlib.machinery.PathFinder.find_spec("openreward", search)
    if spec is None or spec.submodule_search_locations is None:
        return []
    return [
        path
        for path in spec.submodule_search_locations
        if os.path.abspath(path) != here
    ]


def install() -> None:
    """Add the SDK to this package's path. Idempotent.

    Does nothing when this package is imported under another name, where
    the SDK needs no help.
    """
    if __name__ != "openreward._sdk":
        return
    package = sys.modules["openreward"]
    for path in _sdk_package_dirs():
        if path not in package.__path__:
            package.__path__.append(path)


install()
