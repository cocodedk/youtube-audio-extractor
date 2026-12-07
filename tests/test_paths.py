from pathlib import Path

from youtube_audio_extractor.paths import resolve_output_dir


def test_downloads_resolves_to_downloads_folder() -> None:
    assert resolve_output_dir("downloads") == Path("downloads")


def test_name_with_slash_resolves_to_cleaned_subfolder() -> None:
    assert resolve_output_dir("a/b") == Path("downloads") / "a_b"


def test_name_longer_than_limit_resolves_to_truncated_subfolder() -> None:
    assert resolve_output_dir("x" * 60) == Path("downloads") / ("x" * 47 + "...")
