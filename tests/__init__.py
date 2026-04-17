"""Test package bootstrap.

Adds the local ``src`` directory to ``sys.path`` so that
``python -m unittest discover tests`` works without installing the package.

Every test module also runs :func:`ensure_src_on_path` as an import-side-
effect so discovery works whether or not unittest treats ``tests`` as a
package (the default ``discover tests`` invocation does not, so we can't
rely solely on this ``__init__`` running).
"""

from __future__ import annotations

import sys
from pathlib import Path


def ensure_src_on_path() -> None:
    """Idempotently insert ``<repo>/src`` at the front of ``sys.path``."""
    src = Path(__file__).resolve().parent.parent / "src"
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))


ensure_src_on_path()
