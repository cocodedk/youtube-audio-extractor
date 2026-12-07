import runpy
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock, patch

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ["dev_server", "start_web_app"]


@pytest.fixture(params=SCRIPTS)
def script(request: pytest.FixtureRequest, load_script: Callable[[str], ModuleType], monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> ModuleType:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "web").mkdir()
    return load_script(request.param)


def test_dependency_check_passes_when_node_and_npm_exist(script: ModuleType, fake_run: Callable[..., MagicMock]) -> None:
    with patch("subprocess.run", fake_run(stdout="v1")):
        assert script.check_dependencies() is True


def test_dependency_check_fails_when_node_exits_nonzero(script: ModuleType, fake_run: Callable[..., MagicMock]) -> None:
    with patch("subprocess.run", fake_run(returncode=1)):
        assert script.check_dependencies() is False


def test_dependency_check_fails_when_npm_exits_nonzero(script: ModuleType) -> None:
    results = [subprocess.CompletedProcess([], 0, "v1", ""), subprocess.CompletedProcess([], 1, "", "")]
    with patch("subprocess.run", side_effect=results):
        assert script.check_dependencies() is False


def test_install_succeeds_when_npm_install_works(script: ModuleType, fake_run: Callable[..., MagicMock]) -> None:
    with patch("subprocess.run", fake_run()):
        assert script.install_frontend_dependencies() is True


def test_install_fails_when_npm_install_exits_nonzero(script: ModuleType, fake_run: Callable[..., MagicMock]) -> None:
    with patch("subprocess.run", fake_run(returncode=1, stderr="x")):
        assert script.install_frontend_dependencies() is False


def test_install_fails_when_npm_cannot_start(script: ModuleType) -> None:
    with patch("subprocess.run", side_effect=OSError("no npm")):
        assert script.install_frontend_dependencies() is False


def test_flask_start_fails_when_app_cannot_be_imported(script: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "web_app", None)
    assert script.start_flask_server() is False


def test_flask_start_succeeds_when_app_runs(script: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "web_app", MagicMock())
    assert script.start_flask_server() is True


@pytest.mark.parametrize("name", SCRIPTS)
def test_entry_point_exits_1_on_unexpected_error(name: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    with patch("subprocess.run", side_effect=RuntimeError("boom")), pytest.raises(SystemExit) as exit_info:
        runpy.run_path(str(ROOT / f"{name}.py"), run_name="__main__")
    assert exit_info.value.code == 1


def test_build_succeeds_when_npm_build_works(load_script: Callable[[str], ModuleType], fake_run: Callable[..., MagicMock], monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "web").mkdir()
    with patch("subprocess.run", fake_run()):
        assert load_script("start_web_app").build_frontend() is True


def test_build_fails_when_npm_cannot_start(load_script: Callable[[str], ModuleType], monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "web").mkdir()
    with patch("subprocess.run", side_effect=OSError("no npm")):
        assert load_script("start_web_app").build_frontend() is False


def test_webpack_start_fails_when_process_exits_early(load_script: Callable[[str], ModuleType], monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "web").mkdir()
    process = MagicMock(poll=MagicMock(return_value=1), communicate=MagicMock(return_value=("", "err")))
    with patch("subprocess.Popen", return_value=process), patch("time.sleep"):
        assert load_script("dev_server").start_webpack_dev_server() is None


def test_webpack_start_fails_when_npm_cannot_start(load_script: Callable[[str], ModuleType], monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "web").mkdir()
    with patch("subprocess.Popen", side_effect=OSError("no npm")):
        assert load_script("dev_server").start_webpack_dev_server() is None
