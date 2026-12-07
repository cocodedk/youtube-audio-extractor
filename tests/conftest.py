import importlib.util
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parent.parent
LOAD_ERROR = "cannot load script"


def pytest_configure(config: pytest.Config) -> None:
    """Keep test scratch in the repo (snap ffmpeg cannot read /tmp), whatever the working directory."""
    if not config.option.basetemp:
        config.option.basetemp = ROOT / ".pytest-tmp"


@pytest.fixture
def load_script() -> Callable[[str], ModuleType]:
    """Load a root script by file name (the package of the same name wins a plain import)."""

    def _load(name: str) -> ModuleType:
        spec = importlib.util.spec_from_file_location(f"script_{name}", ROOT / f"{name}.py")
        if spec is None or spec.loader is None:
            raise ImportError(LOAD_ERROR)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module

    return _load


@pytest.fixture
def fake_run() -> Callable[..., MagicMock]:
    """Build a stand-in for subprocess.run with a given return code."""

    def _make(returncode: int = 0, stdout: str = "", stderr: str = "") -> MagicMock:
        return MagicMock(return_value=subprocess.CompletedProcess([], returncode, stdout, stderr))

    return _make
