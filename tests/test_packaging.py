# SPDX-License-Identifier: MIT
# Copyright 2025-2026 The Board of Trustees of the Leland Stanford Junior University

from pathlib import Path

import toml


def test_setuptools_excludes_tests_package():
    """Ensure the wheel's package discovery excludes the top-level tests namespace."""
    repo_root = Path(__file__).resolve().parent.parent
    data = toml.load(repo_root / "pyproject.toml")
    excluded = data["tool"]["setuptools"]["packages"]["find"].get("exclude", [])
    assert "tests" in excluded
    assert "tests.*" in excluded
