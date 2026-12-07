import queue
from collections.abc import Callable, Iterator
from types import ModuleType
from typing import Any
from unittest.mock import MagicMock

import pytest

from api import shared
from youtube_audio_extractor import core

HOOK_MODULES = ["core", "root"]


@pytest.fixture(params=HOOK_MODULES)
def hook(request: pytest.FixtureRequest, load_script: Callable[[str], ModuleType]) -> Callable[[dict[str, Any]], None]:
    return core.progress_hook if request.param == "core" else load_script("youtube_audio_extractor").progress_hook


def test_cli_hook_shows_percent_when_total_known(hook: Callable[[dict[str, Any]], None], capsys: pytest.CaptureFixture[str]) -> None:
    hook({"status": "downloading", "downloaded_bytes": 50, "total_bytes": 100})
    assert "50.0%" in capsys.readouterr().out


def test_cli_hook_shows_bytes_when_total_is_zero(hook: Callable[[dict[str, Any]], None], capsys: pytest.CaptureFixture[str]) -> None:
    hook({"status": "downloading", "downloaded_bytes": 50, "total_bytes": 0})
    assert "50 bytes" in capsys.readouterr().out


def test_cli_hook_reports_processing_when_finished(hook: Callable[[dict[str, Any]], None], capsys: pytest.CaptureFixture[str]) -> None:
    hook({"status": "finished"})
    assert "Processing audio" in capsys.readouterr().out


@pytest.fixture
def download_id() -> Iterator[str]:
    shared.download_queues["t1"] = queue.Queue()
    yield "t1"
    shared.download_queues.pop("t1", None)


def test_api_hook_queues_percent_when_total_known(download_id: str) -> None:
    shared.progress_hook({"status": "downloading", "downloaded_bytes": 25, "total_bytes": 100}, download_id)
    assert shared.download_queues[download_id].get_nowait()["percent"] == 25.0


def test_api_hook_queues_zero_percent_when_total_is_none(download_id: str) -> None:
    shared.progress_hook({"status": "downloading", "downloaded_bytes": 25, "total_bytes": None}, download_id)
    assert shared.download_queues[download_id].get_nowait()["percent"] == 0


def test_api_hook_queues_full_percent_when_finished(download_id: str) -> None:
    shared.progress_hook({"status": "finished"}, download_id)
    assert shared.download_queues[download_id].get_nowait()["percent"] == 100


def test_api_hook_survives_queue_failure(download_id: str) -> None:
    shared.download_queues[download_id] = MagicMock(put=MagicMock(side_effect=RuntimeError("closed")))
    shared.progress_hook({"status": "finished"}, download_id)


def test_api_hook_ignores_unknown_download() -> None:
    shared.progress_hook({"status": "finished"}, "missing")


def test_end_signal_queues_end_status(download_id: str) -> None:
    shared.send_end_signal(download_id)
    assert shared.download_queues[download_id].get_nowait()["status"] == "end"


def test_end_signal_survives_queue_failure(download_id: str) -> None:
    shared.download_queues[download_id] = MagicMock(put=MagicMock(side_effect=RuntimeError("closed")))
    shared.send_end_signal(download_id)


def test_end_signal_ignores_unknown_download() -> None:
    shared.send_end_signal("missing")
