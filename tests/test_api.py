import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from flask.testing import FlaskClient
from flask.wrappers import Response

from api import downloads, shared
from web_app import app

URL = "https://www.youtube.com/watch?v=abc"
DOWNLOAD_KEY = "download_id"


class InlineThread:
    """Thread stand-in that runs its target immediately."""

    def __init__(self, target: Callable[[], None], **_kwargs: Any) -> None:
        self.target = target
        self.daemon = False

    def start(self) -> None:
        self.target()


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FlaskClient:
    monkeypatch.chdir(tmp_path)
    return app.test_client()


@pytest.fixture
def inline_downloads(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(downloads.threading, "Thread", InlineThread)
    monkeypatch.setattr(downloads, "create_cleanup_thread", MagicMock())


def _last_step(response: Response) -> str:
    return shared.download_progress[response.get_json()[DOWNLOAD_KEY]]["current_step"]


def test_download_route_returns_500_without_json_body(client: FlaskClient) -> None:
    assert client.post("/api/download").status_code == 500


def test_playlist_route_returns_500_without_json_body(client: FlaskClient) -> None:
    assert client.post("/api/playlist").status_code == 500


def test_download_task_records_failure(client: FlaskClient, inline_downloads: None) -> None:
    with patch.object(downloads, "download_audio_with_progress", side_effect=RuntimeError("boom")):
        response = client.post("/api/download", json={"url": URL})
    assert _last_step(response) == "Error: boom"


def test_playlist_task_records_failure(client: FlaskClient, inline_downloads: None) -> None:
    with patch.object(downloads, "download_playlist_with_progress", side_effect=RuntimeError("boom")):
        response = client.post("/api/playlist", json={"url": "https://www.youtube.com/playlist?list=PL1"})
    assert _last_step(response) == "Error: boom"


def test_chapters_route_returns_500_on_failure(client: FlaskClient) -> None:
    with patch("api.utils.get_video_chapters", side_effect=RuntimeError("boom")):
        assert client.get(f"/api/chapters/{URL}").status_code == 500


def test_formats_route_returns_500_on_failure(client: FlaskClient) -> None:
    with patch("api.utils.list_formats", side_effect=RuntimeError("boom")):
        assert client.get(f"/api/formats/{URL}").status_code == 500


def test_downloads_route_returns_500_when_downloads_is_not_a_folder(client: FlaskClient, tmp_path: Path) -> None:
    (tmp_path / "downloads").write_text("not a folder")
    assert client.get("/api/downloads").status_code == 500


def test_location_route_returns_500_on_failure(client: FlaskClient) -> None:
    shared.download_progress["loc1"] = {"status": "completed"}
    with patch("api.utils.os.path.abspath", side_effect=RuntimeError("boom")):
        assert client.get("/api/downloads/loc1/location").status_code == 500


def test_open_folder_route_returns_500_without_json_body(client: FlaskClient) -> None:
    assert client.post("/api/open-folder").status_code == 500


def test_open_folder_route_reports_missing_file_browser(client: FlaskClient, tmp_path: Path) -> None:
    (tmp_path / "downloads").mkdir()
    with patch("api.utils.subprocess.run", side_effect=FileNotFoundError):
        response = client.post("/api/open-folder", json={"path": str(tmp_path / "downloads")})
    assert response.status_code == 500


def test_open_folder_route_reports_failed_file_browser(client: FlaskClient, tmp_path: Path) -> None:
    (tmp_path / "downloads").mkdir()
    error = subprocess.CalledProcessError(1, "open")
    with patch("api.utils.platform.system", return_value="Darwin"), patch("api.utils.subprocess.run", side_effect=error):
        response = client.post("/api/open-folder", json={"path": str(tmp_path / "downloads")})
    assert "Failed to open file browser" in response.get_json()["error"]
