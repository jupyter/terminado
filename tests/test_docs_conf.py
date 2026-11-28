"""Tests for Sphinx documentation configuration."""

from __future__ import annotations

import importlib.machinery
import runpy
import sys
from pathlib import Path

import pytest


def test_conf_inserts_str_repo_root_for_autodoc() -> None:
    """Verify doc/conf.py adds the repo root as a str so autodoc can import terminado."""
    repo_root = Path(__file__).resolve().parent.parent
    conf_path = repo_root / "doc" / "conf.py"
    local_init = repo_root / "terminado" / "__init__.py"
    if not conf_path.is_file() or not local_init.is_file():
        pytest.skip("Requires repository checkout containing doc/conf.py and terminado/")

    original_sys_path = sys.path.copy()
    try:
        sys.path[:] = [p for p in sys.path if Path(p).resolve() != repo_root]
        runpy.run_path(str(conf_path))
        inserted = sys.path[0]
        assert isinstance(inserted, str)
        assert Path(inserted).resolve() == repo_root

        # PathFinder ignores non-str entries on sys.path; verify it locates local terminado.
        spec = importlib.machinery.PathFinder.find_spec("terminado", sys.path)
        assert spec is not None
        assert spec.origin is not None
        assert Path(spec.origin).resolve() == local_init
    finally:
        sys.path[:] = original_sys_path
