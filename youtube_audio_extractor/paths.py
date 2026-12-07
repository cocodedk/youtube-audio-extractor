"""Output-folder helpers shared by audio and frame extraction."""

import re
from pathlib import Path

from .constants import DOWNLOADS_DIR, MAX_DIR_NAME_LENGTH, TRUNCATION_SUFFIX


def clean_directory_name(name: str) -> str:
    """Clean directory name for safe file system usage."""
    # Remove or replace problematic characters
    clean = re.sub(r'[<>:"/\\|?*]', '_', name)
    clean = re.sub(r'\s+', ' ', clean)  # Replace multiple spaces with single space
    clean = clean.strip()

    # Limit length to avoid extremely long directory names
    if len(clean) > MAX_DIR_NAME_LENGTH:
        clean = clean[:MAX_DIR_NAME_LENGTH - len(TRUNCATION_SUFFIX)] + TRUNCATION_SUFFIX

    return clean


def resolve_output_dir(output_dir: str) -> Path:
    """Return downloads/ or downloads/<clean name>; always inside the downloads folder."""
    if output_dir == DOWNLOADS_DIR:
        return Path(DOWNLOADS_DIR)
    return Path(DOWNLOADS_DIR) / clean_directory_name(output_dir)
