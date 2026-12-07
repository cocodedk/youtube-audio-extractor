from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock, patch

import pytest

from youtube_audio_extractor import chapters, splitting

CHAPTER = {"start_time": 0, "duration": 1, "clean_title": "a", "index": 1}


@pytest.fixture
def root(load_script: Callable[[str], ModuleType]) -> ModuleType:
    return load_script("youtube_audio_extractor")


@pytest.fixture(params=["package", "root"])
def split(request: pytest.FixtureRequest, root: ModuleType) -> Callable[..., bool]:
    return splitting.split_audio_file if request.param == "package" else root.split_audio_file


def test_split_fails_when_ffprobe_fails(split: Callable[..., bool], fake_run: Callable[..., MagicMock], tmp_path: Path) -> None:
    with patch("subprocess.run", fake_run(returncode=1, stderr="bad")):
        assert split("in.mp3", str(tmp_path)) is False


def test_split_fails_when_bitrate_is_missing(split: Callable[..., bool], fake_run: Callable[..., MagicMock], tmp_path: Path) -> None:
    with patch("subprocess.run", fake_run(stdout="10")):
        assert split("in.mp3", str(tmp_path), 16, None) is False


def test_split_fails_when_ffprobe_output_is_not_a_number(split: Callable[..., bool], fake_run: Callable[..., MagicMock], tmp_path: Path) -> None:
    with patch("subprocess.run", fake_run(stdout="n/a")):
        assert split("in.mp3", str(tmp_path)) is False


def test_split_fails_when_ffmpeg_fails_on_a_chunk(split: Callable[..., bool], tmp_path: Path) -> None:
    from subprocess import CompletedProcess

    results = [CompletedProcess([], 0, "10", ""), CompletedProcess([], 1, "", "bad")]
    with patch("subprocess.run", side_effect=results):
        assert split("in.mp3", str(tmp_path)) is False


def test_chapter_split_fails_when_ffmpeg_fails(fake_run: Callable[..., MagicMock], tmp_path: Path) -> None:
    with patch("subprocess.run", fake_run(returncode=1, stderr="bad")):
        assert chapters.split_audio_by_chapters("in.mp3", str(tmp_path), [CHAPTER]) is False


def test_chapter_split_fails_when_chapter_is_malformed(tmp_path: Path) -> None:
    assert chapters.split_audio_by_chapters("in.mp3", str(tmp_path), [{}]) is False
