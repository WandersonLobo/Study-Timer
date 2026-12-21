"""Testes do script de pre-commit que bloqueia commits quando verificações falham."""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

import pytest

MODULE_PATH = Path(__file__).resolve().parent.parent / "packaging" / "pre_commit.py"


def _load_pre_commit() -> ModuleType:
    spec = importlib.util.spec_from_file_location("studytimer_pre_commit", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@dataclass
class _Result:
    returncode: int


def test_run_checks_executes_all_quality_steps_when_all_pass(tmp_path: Path) -> None:
    pre_commit = _load_pre_commit()
    calls: list[tuple[list[str], Path, dict[str, str], bool]] = []

    def runner(command: list[str], *, cwd: Path, env: dict[str, str], check: bool) -> _Result:
        calls.append((command, cwd, env, check))
        return _Result(returncode=0)

    exit_code = pre_commit.run_checks(
        "python-test", include_native=False, cwd=tmp_path, runner=runner
    )

    assert exit_code == 0
    expected_args = [args for _, args in pre_commit.build_steps(include_native=False)]
    assert [cmd[1:] for cmd, _, _, _ in calls] == expected_args
    assert all(
        cmd[0] == "python-test" and cwd == tmp_path and not check for cmd, cwd, _, check in calls
    )


def test_run_checks_stops_on_first_failure_and_blocks_commit(tmp_path: Path) -> None:
    pre_commit = _load_pre_commit()
    executed: list[list[str]] = []

    def runner(command: list[str], *, cwd: Path, env: dict[str, str], check: bool) -> _Result:
        executed.append(command)
        return _Result(returncode=1 if "ruff" in command else 0)

    exit_code = pre_commit.run_checks(
        "python-test", include_native=False, cwd=tmp_path, runner=runner
    )

    assert exit_code == 1
    assert len(executed) == 2
    assert executed[0][1:] == ["-m", "pip", "check"]
    assert executed[1][1:] == ["-m", "ruff", "check", "."]


def test_run_checks_includes_native_suite_when_requested(tmp_path: Path) -> None:
    pre_commit = _load_pre_commit()
    seen_env: list[str | None] = []
    executed: list[list[str]] = []

    def runner(command: list[str], *, cwd: Path, env: dict[str, str], check: bool) -> _Result:
        executed.append(command)
        seen_env.append(env.get("STUDYTIMER_NATIVE_UI"))
        return _Result(returncode=0)

    exit_code = pre_commit.run_checks(
        "python-test", include_native=True, cwd=tmp_path, runner=runner
    )

    assert exit_code == 0
    assert executed[-1][1:] == ["-m", "pytest", "-m", "native_ui and not build", "-q"]
    assert all(value == "1" for value in seen_env)


def test_hook_file_exists_with_lf_line_endings_and_invokes_pre_commit() -> None:
    hook = Path(__file__).resolve().parent.parent / ".githooks" / "pre-commit"
    raw = hook.read_bytes()
    assert b"\r\n" not in raw
    text = raw.decode("utf-8")
    assert text.startswith("#!/bin/sh\n")
    assert "packaging/pre_commit.py" in text


def test_main_reads_opt_in_env_for_native(monkeypatch: pytest.MonkeyPatch) -> None:
    pre_commit = _load_pre_commit()
    captured: list[bool] = []

    def fake_run_checks(*, include_native: bool = False) -> int:
        captured.append(include_native)
        return 0

    monkeypatch.setenv("STUDYTIMER_PRECOMMIT_NATIVE", "1")
    monkeypatch.setattr(pre_commit, "run_checks", fake_run_checks)
    assert pre_commit.main([]) == 0
    assert captured == [True]
