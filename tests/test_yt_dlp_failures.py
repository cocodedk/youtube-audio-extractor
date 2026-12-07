from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from youtube_audio_extractor import chapters, core, formats, playlists

URL = "https://www.youtube.com/watch?v=abc"
PLAYLIST_URL = "https://www.youtube.com/playlist?list=PL1"
BOOM = RuntimeError("boom")


def _ydl(info: dict[str, Any] | None = None, error: Exception | None = None) -> MagicMock:
    """A mocked yt_dlp.YoutubeDL class whose instance returns info or raises error."""
    instance = MagicMock()
    instance.extract_info.side_effect = error
    instance.download.side_effect = error
    instance.extract_info.return_value = info
    cls = MagicMock()
    cls.return_value.__enter__.return_value = instance
    return cls


@pytest.fixture
def root(load_script: Callable[[str], ModuleType]) -> ModuleType:
    return load_script("youtube_audio_extractor")


def test_formats_helper_returns_none_pair_on_failure() -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        assert formats.get_audio_formats({}, URL) == (None, None)


def test_formats_helper_keeps_only_audio_streams() -> None:
    info = {"formats": [{"acodec": "mp3", "vcodec": "none"}, {"acodec": "mp3", "vcodec": "avc"}]}
    with patch("yt_dlp.YoutubeDL", _ydl(info=info)):
        assert len(formats.get_audio_formats({}, URL)[0]) == 1


def test_root_formats_helper_returns_none_pair_on_failure(root: ModuleType) -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        assert root.get_audio_formats({}, URL) == (None, None)


def test_chapters_helper_returns_none_pair_on_failure() -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        assert chapters.get_video_chapters(URL) == (None, None)


def test_playlist_info_returns_none_pair_on_failure() -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        assert playlists.get_playlist_info(PLAYLIST_URL) == (None, None)


def test_playlist_info_returns_title_for_collection() -> None:
    info = {"title": "Mix", "entries": [{"id": "a", "title": "A"}]}
    with patch("yt_dlp.YoutubeDL", _ydl(info=info)):
        assert playlists.get_playlist_info(PLAYLIST_URL)[0] == "Mix"


def test_playlist_info_rejects_single_video_without_entries() -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(info={"title": "One", "entries": []})):
        assert playlists.get_playlist_info(PLAYLIST_URL) == (None, None)


def test_core_progress_download_returns_false_on_failure() -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        assert core.download_audio_with_progress(URL, progress_hook=MagicMock()) is False


def test_core_progress_download_reports_failure_to_hook() -> None:
    hook = MagicMock()
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        core.download_audio_with_progress(URL, progress_hook=hook)
    assert hook.call_args.args[0]["status"] == "error"


def test_core_progress_download_reports_failure_to_console_without_hook(capsys: pytest.CaptureFixture[str]) -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        core.download_audio_with_progress(URL)
    assert "boom" in capsys.readouterr().out


def test_playlist_video_download_returns_false_on_failure(tmp_path: Path) -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        assert playlists.download_playlist_video(URL, str(tmp_path), "best", "192", False, False) is False


def test_playlist_video_progress_download_returns_false_on_failure(tmp_path: Path) -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        ok = playlists.download_playlist_video_with_progress(
            URL, str(tmp_path), "best", "192", False, False, MagicMock()
        )
    assert ok is False


def test_playlist_video_progress_download_reports_failure_to_hook(tmp_path: Path) -> None:
    hook = MagicMock()
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        playlists.download_playlist_video_with_progress(URL, str(tmp_path), "best", "192", False, False, hook)
    assert hook.call_args.args[0]["status"] == "error"


def test_playlist_video_progress_download_reports_failure_to_console_without_hook(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        playlists.download_playlist_video_with_progress(URL, str(tmp_path), "best", "192", False, False)
    assert "boom" in capsys.readouterr().out


def test_root_download_returns_false_on_failure(root: ModuleType, tmp_path: Path) -> None:
    with patch("yt_dlp.YoutubeDL", _ydl(error=BOOM)):
        assert root.download_audio(URL, output_dir=str(tmp_path)) is False


def test_root_url_validator_accepts_youtube_url(root: ModuleType) -> None:
    assert root.validate_youtube_url(URL) is True


def test_root_url_validator_rejects_other_domain(root: ModuleType) -> None:
    assert root.validate_youtube_url("https://example.com/x") is False
