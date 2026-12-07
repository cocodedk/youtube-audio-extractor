from youtube_audio_extractor import validate_youtube_url


def test_validate_youtube_url_accepts_watch_url() -> None:
    assert validate_youtube_url("https://www.youtube.com/watch?v=abc") is True


def test_validate_youtube_url_rejects_other_domain() -> None:
    assert validate_youtube_url("https://example.com/watch?v=abc") is False
