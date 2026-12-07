from unittest.mock import MagicMock, patch

from youtube_audio_extractor.ydl import open_ydl


def test_open_ydl_lets_yt_dlp_use_deno_or_node() -> None:
    with patch("yt_dlp.YoutubeDL", MagicMock()) as ydl:
        open_ydl({"quiet": True})

    assert ydl.call_args.args[0]["js_runtimes"] == {"deno": {}, "node": {}}
