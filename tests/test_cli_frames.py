"""CLI tests for the download --frames option."""

import importlib
import subprocess
from pathlib import Path

import pytest
import yt_dlp
from click.testing import CliRunner

cli_module = importlib.import_module("youtube_audio_extractor.cli")

URL = "https://www.youtube.com/watch?v=abc"


def _patch(monkeypatch: pytest.MonkeyPatch, audio_ok: bool = True) -> list[tuple[str, str, float]]:
    calls: list[tuple[str, str, float]] = []
    monkeypatch.setattr(cli_module, "download_audio", lambda *a: audio_ok)

    def fake_frames(url: str, output_dir: str, fps: float) -> list[Path]:
        calls.append((url, output_dir, fps))
        return [Path("out/t_frames/1.jpg"), Path("out/t_frames/2.jpg")]

    monkeypatch.setattr(cli_module, "download_frames", fake_frames)
    return calls


def test_frames_option_passes_fps_as_float(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _patch(monkeypatch)
    result = CliRunner().invoke(cli_module.cli, ["download", URL, "--frames", "2"])
    assert result.exit_code == 0
    assert calls == [(URL, "downloads", 2.0)]
    assert isinstance(calls[0][2], float)


def test_frames_option_reports_count_and_folder(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch(monkeypatch)
    result = CliRunner().invoke(cli_module.cli, ["download", URL, "--frames", "0.5"])
    assert "Saved 2 photos to out/t_frames" in result.output


def test_frames_option_with_no_photos_reports_output_dir(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch(monkeypatch)
    monkeypatch.setattr(cli_module, "download_frames", lambda *a: [])
    result = CliRunner().invoke(cli_module.cli, ["download", URL, "--frames", "1"])
    assert "Saved 0 photos to downloads" in result.output



def test_frames_option_with_no_photos_reports_resolved_custom_dir(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch(monkeypatch)
    monkeypatch.setattr(cli_module, "download_frames", lambda *a: [])
    result = CliRunner().invoke(cli_module.cli, ["download", URL, "--frames", "1", "-o", "music"])
    assert "Saved 0 photos to downloads/music" in result.output


def test_bitrates_command_lists_bitrate_table() -> None:
    result = CliRunner().invoke(cli_module.cli, ["bitrates"])
    assert result.exit_code == 0
    assert "Audio Quality Options" in result.output


def test_no_frames_option_skips_download_frames(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _patch(monkeypatch)
    CliRunner().invoke(cli_module.cli, ["download", URL])
    assert calls == []


def test_frames_skipped_when_audio_download_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _patch(monkeypatch, audio_ok=False)
    CliRunner().invoke(cli_module.cli, ["download", URL, "--frames", "2"])
    assert calls == []


def test_frames_zero_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _patch(monkeypatch)
    result = CliRunner().invoke(cli_module.cli, ["download", URL, "--frames", "0"])
    assert result.exit_code != 0
    assert calls == []


@pytest.mark.parametrize("value", ["nan", "inf"])
def test_frames_non_finite_rate_is_rejected(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    calls = _patch(monkeypatch)
    result = CliRunner().invoke(cli_module.cli, ["download", URL, "--frames", value])
    assert result.exit_code != 0
    assert calls == []


@pytest.mark.parametrize("error", [
    yt_dlp.utils.DownloadError("no format"),
    subprocess.CalledProcessError(1, "ffmpeg"),
    FileNotFoundError("ffmpeg"),
    KeyError("title"),
    StopIteration(),
    TypeError(),
])
def test_frames_failure_is_reported_without_traceback(monkeypatch: pytest.MonkeyPatch, error: Exception) -> None:
    _patch(monkeypatch)

    def boom(*a: object) -> list[Path]:
        raise error

    monkeypatch.setattr(cli_module, "download_frames", boom)
    result = CliRunner().invoke(cli_module.cli, ["download", URL, "--frames", "1"])
    assert "photos could not be saved" in result.output
    assert result.exception is None


def test_info_command_shows_frames_example() -> None:
    result = CliRunner().invoke(cli_module.cli, ["info"])
    assert "--frames 0.2" in result.output
