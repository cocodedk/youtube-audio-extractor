"""Open yt-dlp with JavaScript runtimes switched on, so it sees every YouTube format."""

import yt_dlp

from .constants import JS_RUNTIMES


def open_ydl(opts: dict) -> yt_dlp.YoutubeDL:
    """Return a YoutubeDL that may use deno or node to read YouTube pages."""
    return yt_dlp.YoutubeDL({"js_runtimes": {name: {} for name in JS_RUNTIMES}, **opts})
