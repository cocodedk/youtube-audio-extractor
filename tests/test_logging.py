import logging
from collections.abc import Iterator
from pathlib import Path

import pytest

from api import logging_utils


@pytest.fixture
def records(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[list[logging.LogRecord]]:
    monkeypatch.chdir(tmp_path)
    captured: list[logging.LogRecord] = []

    class Capture(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            captured.append(record)

    logger = logging_utils.setup_download_logger("abcdef12345")
    logger.addHandler(Capture())
    yield captured
    logging_utils.cleanup_download_logger("abcdef12345")


def test_download_logger_writes_a_timestamped_log_file(records: list[logging.LogRecord], tmp_path: Path) -> None:
    assert len(list((tmp_path / "logs").glob("download_*_abcdef12.log"))) == 1


def test_error_log_includes_context(records: list[logging.LogRecord]) -> None:
    logging_utils.log_download_error("abcdef12345", ValueError("bad"), "while testing")
    assert records[-2].getMessage() == "while testing: bad"


def test_error_log_without_context_says_error(records: list[logging.LogRecord]) -> None:
    logging_utils.log_download_error("abcdef12345", ValueError("bad"))
    assert records[-2].getMessage() == "Error: bad"


def test_error_log_attaches_the_error_traceback(records: list[logging.LogRecord]) -> None:
    error = ValueError("bad")
    logging_utils.log_download_error("abcdef12345", error)
    assert records[-1].exc_info[1] is error
