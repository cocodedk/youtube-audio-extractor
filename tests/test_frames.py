import subprocess
from pathlib import Path
from typing import Self

import pytest
import yt_dlp

from youtube_audio_extractor import frames
from youtube_audio_extractor.frames import download_frames, extract_frames

OPTS: list[dict] = []


def make_video(path: Path) -> Path:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=duration=3:size=160x120:rate=5", "-y", str(path)],
        check=True,
    )
    return path


def test_extract_frames_writes_one_jpeg_per_second(tmp_path: Path) -> None:
    video = make_video(tmp_path / "clip.mp4")

    frames = extract_frames(video, tmp_path / "frames", fps=1)

    assert len(frames) == 3


def test_extract_frames_returns_only_new_files_when_out_dir_has_earlier_frames(tmp_path: Path) -> None:
    video = make_video(tmp_path / "clip.mp4")
    out_dir = tmp_path / "frames"
    extract_frames(video, out_dir, fps=2)

    frames = extract_frames(video, out_dir, fps=1)

    assert len(frames) == 3


@pytest.fixture
def fake_ydl(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    class FakeYDL:
        def __init__(self, opts: dict) -> None:
            self.opts = opts
            OPTS.append(opts)

        title = "a/b"

        def __enter__(self) -> Self:
            return self

        def __exit__(self, *exc: object) -> None:
            return None

        def extract_info(self, url: str, download: bool) -> dict:
            make_video(Path(self.opts["outtmpl"].replace("%(ext)s", "mp4")))
            return {"title": self.title, "id": "vid1"}

    monkeypatch.setattr(frames.yt_dlp, "YoutubeDL", FakeYDL)
    monkeypatch.chdir(tmp_path)


def test_download_frames_saves_photos_in_cleaned_frames_folder(fake_ydl: None) -> None:
    photos = download_frames("https://youtu.be/x", "downloads", fps=1)

    assert [p.parent.name for p in photos] == ["a_b vid1_frames"] * 3


def test_download_frames_leaves_no_video_file(fake_ydl: None) -> None:
    download_frames("https://youtu.be/x", "downloads", fps=1)

    assert [p.name for p in Path("downloads").iterdir()] == ["a_b vid1_frames"]


def test_extract_frames_handles_percent_in_folder_name(tmp_path: Path) -> None:
    video = make_video(tmp_path / "clip.mp4")

    photos = extract_frames(video, tmp_path / "100% real_frames", fps=1)

    assert len(photos) == 3


def test_extract_frames_leaves_no_stray_file_for_percent_in_folder_name(tmp_path: Path) -> None:
    video = make_video(tmp_path / "clip.mp4")
    extract_frames(video, tmp_path / "100% real_frames", fps=1)

    assert sorted(p.name for p in tmp_path.iterdir()) == ["100% real_frames", "clip.mp4"]


def test_extract_frames_does_not_read_stdin(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    video = make_video(tmp_path / "clip.mp4")
    seen: list[dict] = []
    real_run = subprocess.run

    def spy(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess:
        seen.append({"cmd": cmd})
        return real_run(cmd, **kwargs)

    monkeypatch.setattr(frames.subprocess, "run", spy)
    extract_frames(video, tmp_path / "f", fps=1)

    assert "-nostdin" in seen[0]["cmd"]


def test_download_frames_disables_playlist_expansion(fake_ydl: None) -> None:
    OPTS.clear()
    download_frames("https://youtu.be/x", "downloads", fps=1)

    assert OPTS[0]["noplaylist"] is True


def test_download_frames_skips_av1_streams(fake_ydl: None) -> None:
    OPTS.clear()
    download_frames("https://youtu.be/x", "downloads", fps=1)

    assert "av01" in OPTS[0]["format"]


def test_download_frames_keeps_videos_with_same_long_title_start_apart(fake_ydl: None, monkeypatch: pytest.MonkeyPatch) -> None:
    long_title = "x" * 80
    monkeypatch.setattr(frames.yt_dlp.YoutubeDL, "title", long_title, raising=False)
    first = download_frames("https://youtu.be/x", "downloads", fps=1)
    monkeypatch.setattr(frames.yt_dlp.YoutubeDL, "extract_info", lambda self, url, download: (
        make_video(Path(self.opts["outtmpl"].replace("%(ext)s", "mp4"))), {"title": long_title, "id": "vid2"})[1])
    download_frames("https://youtu.be/y", "downloads", fps=1)

    assert all(p.exists() for p in first)


def test_download_frames_raises_when_yt_dlp_fails(fake_ydl: None, monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(self: object, url: str, download: bool) -> dict:
        raise yt_dlp.utils.DownloadError("no format")

    monkeypatch.setattr(frames.yt_dlp.YoutubeDL, "extract_info", boom)
    with pytest.raises(yt_dlp.utils.DownloadError):
        download_frames("https://youtu.be/x", "downloads", fps=1)
