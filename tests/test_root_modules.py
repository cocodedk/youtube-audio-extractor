import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parent.parent


def test_example_basic_download_downloads_the_example_url(load_script: Callable[[str], ModuleType]) -> None:
    module = load_script("example_usage")
    module.download_audio = MagicMock(return_value=True)
    module.example_basic_download()
    assert module.download_audio.call_args.args[0].startswith("https://www.youtube.com/watch?v=")


def test_setup_script_declares_the_package(load_script: Callable[[str], ModuleType], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(ROOT)
    fake = MagicMock()
    monkeypatch.setitem(sys.modules, "setuptools", fake)
    load_script("setup")
    assert fake.setup.call_args.kwargs["name"] == "youtube-audio-extractor"
