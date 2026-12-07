import subprocess
import tempfile
from pathlib import Path

from youtube_audio_extractor.constants import (
    FRAME_FILENAME,
    FRAME_GLOB,
    FRAME_JPEG_QUALITY,
    FRAMES_DIR_SUFFIX,
    VIDEO_BASENAME,
    VIDEO_FORMAT,
)
from youtube_audio_extractor.paths import clean_directory_name, resolve_output_dir
from youtube_audio_extractor.ydl import open_ydl


def extract_frames(video_path: Path, out_dir: Path, fps: float) -> list[Path]:
    """Save JPEG frames from a local video at the given rate; return the written files.

    Frames left in out_dir by an earlier run are removed first.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in out_dir.glob(FRAME_GLOB):
        stale.unlink()
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-v", "error", "-i", str(video_path.resolve()),
            "-vf", f"fps={fps}", "-q:v", str(FRAME_JPEG_QUALITY),
            FRAME_FILENAME,
        ],
        cwd=out_dir,  # relative pattern: a '%' in the folder name must not reach ffmpeg's numbering
        check=True,
    )
    return sorted(out_dir.glob(FRAME_GLOB))


def download_frames(url: str, output_dir: str, fps: float) -> list[Path]:
    """Download the video-only stream and save photos of it next to the audio.

    The video lives in a temporary folder inside the output folder (snap ffmpeg cannot
    see /tmp) and is removed afterwards. Photos go to <title> <video id>_frames/ in the output folder.
    """
    target = resolve_output_dir(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        opts = {"format": VIDEO_FORMAT, "outtmpl": str(Path(tmp) / f"{VIDEO_BASENAME}.%(ext)s"), "quiet": True, "noplaylist": True}
        with open_ydl(opts) as ydl:
            info = ydl.extract_info(url, download=True)
        video = next(iter(Path(tmp).glob(f"{VIDEO_BASENAME}.*")))
        name = f"{clean_directory_name(info['title'])} {info['id']}"
        frames_dir = target / f"{name}{FRAMES_DIR_SUFFIX}"
        return extract_frames(video, frames_dir, fps)
