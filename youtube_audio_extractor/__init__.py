"""
YouTube Audio Extractor Package

A comprehensive tool for downloading audio from YouTube videos and playlists
with support for bitrate control, file splitting, and chapter-based splitting.
"""

from .chapters import (
    get_video_chapters,
    has_chapters,
    list_chapters,
    split_audio_by_chapters,
)
from .cli import cli
from .core import download_audio, validate_youtube_url
from .formats import get_audio_formats, list_formats
from .playlists import download_playlist, list_playlist_videos, validate_playlist_url
from .splitting import split_audio_file

__version__ = "1.0.0"
__author__ = "YouTube Audio Extractor"

__all__ = [
    'cli',
    'download_audio',
    'download_playlist',
    'get_audio_formats',
    'get_video_chapters',
    'has_chapters',
    'list_chapters',
    'list_formats',
    'list_playlist_videos',
    'split_audio_by_chapters',
    'split_audio_file',
    'validate_playlist_url',
    'validate_youtube_url'
]
