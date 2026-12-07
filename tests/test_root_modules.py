import sys
from collections.abc import Callable
from types import ModuleType
from unittest.mock import MagicMock

import pytest


def test_example_usage_defines_its_demo_without_running_it(load_script: Callable[[str], ModuleType]) -> None:
    assert callable(load_script("example_usage").example_basic_download)


def test_setup_script_declares_the_package(load_script: Callable[[str], ModuleType], monkeypatch: pytest.MonkeyPatch) -> None:
    fake = MagicMock()
    monkeypatch.setitem(sys.modules, "setuptools", fake)
    load_script("setup")
    assert fake.setup.call_args.kwargs["name"] == "youtube-audio-extractor"
