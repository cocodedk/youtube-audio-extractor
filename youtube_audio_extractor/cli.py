"""
Command-line interface for YouTube Audio Extractor.
Contains all CLI commands and user interface logic.
"""

import math
import subprocess

import click
import yt_dlp

from .chapters import has_chapters, list_chapters
from .constants import FRAMES_FAILED_MESSAGE, MAX_FRAMES_PER_SECOND
from .core import download_audio, validate_youtube_url
from .formats import list_formats
from .frames import download_frames
from .help_text import show_bitrate_info
from .paths import resolve_output_dir
from .playlists import download_playlist, list_playlist_videos, validate_playlist_url


def _finite(ctx: click.Context, param: click.Parameter, value: float | None) -> float | None:
    """Reject nan, which a range check lets through."""
    if value is not None and math.isnan(value):
        raise click.BadParameter("must be a number")
    return value


@click.group()
def cli():
    """YouTube Audio Extractor - Download audio from YouTube videos and playlists."""


@cli.command()
@click.argument('url')
@click.option('--output-dir', '-o', default='downloads',
              help='Output directory name (will be created within downloads/ folder)')
@click.option('--format-id', '-f',
              help='Specific format ID to download (use list-formats to see available formats)')
@click.option('--quality', '-q', default='best',
              help='Audio quality (default: best)')
@click.option('--bitrate', '-b', default='192', type=click.Choice(['32', '64', '96', '128', '160', '192', '256', '320']),
              help='Audio bitrate in kbps (default: 192)')
@click.option('--split-large-files', '-s', is_flag=True,
              help='Automatically split files larger than 16MB into smaller chunks')
@click.option('--split-by-chapters', '-c', is_flag=True,
              help='Split audio according to YouTube video chapters')
@click.option('--frames', type=click.FloatRange(min=0, max=MAX_FRAMES_PER_SECOND, min_open=True), callback=_finite,
              help='Also save photos from the video: how many per second of video, up to 30 (0.2 = one every 5 seconds)')
def download(url, output_dir, format_id, quality, bitrate, split_large_files, split_by_chapters, frames):
    """Download audio from a YouTube video."""
    # Validate that only one splitting method is selected
    if split_large_files and split_by_chapters:
        click.echo("❌ Error: Cannot use both --split-large-files and --split-by-chapters at the same time")
        click.echo("   Choose one splitting method:")
        click.echo("   • --split-large-files: Split by file size (16MB chunks)")
        click.echo("   • --split-by-chapters: Split by video chapters")
        return

    if download_audio(url, output_dir, format_id, quality, bitrate, split_large_files, split_by_chapters) and frames:
        try:
            photos = download_frames(url, output_dir, frames)
        except (yt_dlp.utils.DownloadError, subprocess.SubprocessError, OSError, LookupError, StopIteration, TypeError) as error:
            click.echo(FRAMES_FAILED_MESSAGE.format(error=error))
            return
        where = photos[0].parent if photos else resolve_output_dir(output_dir)
        click.echo(f"📷 Saved {len(photos)} photos to {where}")


@cli.command()
@click.argument('url')
@click.option('--output-dir', '-o', default='downloads',
              help='Output directory name (will be created within downloads/ folder)')
@click.option('--quality', '-q', default='best',
              help='Audio quality (default: best)')
@click.option('--bitrate', '-b', default='192', type=click.Choice(['32', '64', '96', '128', '160', '192', '256', '320']),
              help='Audio bitrate in kbps (default: 192)')
@click.option('--split-large-files', '-s', is_flag=True,
              help='Automatically split files larger than 16MB into smaller chunks')
@click.option('--split-by-chapters', '-c', is_flag=True,
              help='Split audio according to YouTube video chapters')
@click.option('--start-index', '-start', default=1, type=int,
              help='Start downloading from this video index (default: 1)')
@click.option('--end-index', '-end', type=int,
              help='Stop downloading at this video index (default: all remaining videos)')
def playlist(url, output_dir, quality, bitrate, split_large_files, split_by_chapters, start_index, end_index):
    """Download entire YouTube playlist."""
    # Validate that only one splitting method is selected
    if split_large_files and split_by_chapters:
        click.echo("❌ Error: Cannot use both --split-large-files and --split-by-chapters at the same time")
        click.echo("   Choose one splitting method:")
        click.echo("   • --split-large-files: Split by file size (16MB chunks)")
        click.echo("   • --split-by-chapters: Split by video chapters")
        return

    # Validate playlist URL
    if not validate_playlist_url(url):
        click.echo("❌ Error: Invalid YouTube playlist URL provided!")
        click.echo("   Playlist URLs should contain 'playlist' or 'list=' parameter")
        return

    download_playlist(url, output_dir, quality, bitrate, split_large_files, split_by_chapters, start_index, end_index)


@cli.command()
@click.argument('url')
def list_playlist_cmd(url):
    """List all videos in a YouTube playlist."""
    if not validate_playlist_url(url):
        click.echo("❌ Error: Invalid YouTube playlist URL provided!")
        click.echo("   Playlist URLs should contain 'playlist' or 'list=' parameter")
        return

    list_playlist_videos(url)


@cli.command()
@click.argument('url')
def list_formats_cmd(url):
    """List available audio formats for a YouTube video."""
    list_formats(url)


@cli.command()
@click.argument('url')
def list_chapters_cmd(url):
    """List available chapters for a YouTube video."""
    list_chapters(url)


@cli.command()
@click.argument('url')
def check_chapters_cmd(url):
    """Check if a YouTube video has chapters."""
    if not validate_youtube_url(url):
        click.echo("❌ Invalid YouTube URL provided!")
        return

    if has_chapters(url):
        click.echo("✅ This video has chapters!")
        click.echo("💡 Use --split-by-chapters to split audio by chapters")
    else:
        click.echo("❌ This video doesn't have chapters")
        click.echo("💡 Use --split-large-files to split by file size instead")


@cli.command()
def bitrates():
    """Show available audio bitrates and their file sizes."""
    show_bitrate_info()


@cli.command()
def info():
    """Show information about the YouTube Audio Extractor."""
    click.echo("🎵 YouTube Audio Extractor")
    click.echo("=" * 40)
    click.echo("A command-line tool to extract audio from YouTube videos and playlists.")
    click.echo("\nUsage examples:")
    click.echo("  # Single video downloads:")
    click.echo("  python youtube_audio_extractor.py download <youtube_url>")
    click.echo("  python youtube_audio_extractor.py download <youtube_url> --output-dir music")
    click.echo("  python youtube_audio_extractor.py download <youtube_url> --bitrate 128")
    click.echo("  python youtube_audio_extractor.py download <youtube_url> --split-large-files")
    click.echo("  python youtube_audio_extractor.py download <youtube_url> --split-by-chapters")
    click.echo("  ./yae.sh download <youtube_url> --frames 0.2")
    click.echo("\n  # Playlist downloads:")
    click.echo("  python youtube_audio_extractor.py playlist <playlist_url>")
    click.echo("  python youtube_audio_extractor.py playlist <playlist_url> --bitrate 320")
    click.echo("  python youtube_audio_extractor.py playlist <playlist_url> --start-index 5 --end-index 10")
    click.echo("  python youtube_audio_extractor.py playlist <playlist_url> --split-by-chapters")
    click.echo("\n  # Information commands:")
    click.echo("  python youtube_audio_extractor.py list-formats <youtube_url>")
    click.echo("  python youtube_audio_extractor.py list-chapters <youtube_url>")
    click.echo("  python youtube_audio_extractor.py list-playlist <playlist_url>")
    click.echo("  python youtube_audio_extractor.py check-chapters <youtube_url>")
    click.echo("  python youtube_audio_extractor.py bitrates")
    click.echo("\nFor more help:")
    click.echo("  python youtube_audio_extractor.py --help")
