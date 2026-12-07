"""Static help text for the CLI."""

import click


def show_bitrate_info() -> None:
    """Show information about available bitrates and their file sizes."""
    click.echo("🎚️  Audio Quality Options:")
    click.echo("=" * 40)
    click.echo("Bitrate | Quality    | File Size (per 1 min)")
    click.echo("-" * 40)

    bitrates = [
        ("32", "Very Low", "0.24 MB"),
        ("64", "Low", "0.48 MB"),
        ("96", "Fair", "0.72 MB"),
        ("128", "Good", "0.96 MB"),
        ("160", "Better", "1.2 MB"),
        ("192", "High", "1.44 MB"),
        ("256", "Very High", "1.92 MB"),
        ("320", "Maximum", "2.4 MB"),
    ]

    for bitrate, quality, size in bitrates:
        click.echo(f"{bitrate:>6} | {quality:<11} | {size}")

    click.echo("\n💡 Tips:")
    click.echo("  • 32-64 kbps: Podcasts, voice recordings")
    click.echo("  • 96-128 kbps: Music, good balance of quality/size")
    click.echo("  • 160-192 kbps: High-quality music")
    click.echo("  • 256-320 kbps: Lossless-like quality, larger files")
    click.echo("\n✂️  Large File Splitting:")
    click.echo("  • Use --split-large-files to automatically split files >16MB")
    click.echo("  • Split files are saved in a 'split_chunks' subfolder")
    click.echo("  • Works with any bitrate setting")
    click.echo("\n📚  Chapter-Based Splitting:")
    click.echo("  • Use --split-by-chapters to split by video chapters")
    click.echo("  • Chapter files are saved in a 'chapters' subfolder")
    click.echo("  • Perfect for albums, podcasts, and educational content")
    click.echo("\n📚  Playlist Downloads:")
    click.echo("  • Use playlist <url> to download entire playlists")
    click.echo("  • Videos are organized in numbered subfolders")
    click.echo("  • Supports all splitting options for individual videos")
