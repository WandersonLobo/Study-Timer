"""Verificações locais obrigatórias executadas antes de concluir um commit."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Protocol

ROOT = Path(__file__).resolve().parent.parent


class CommandResult(Protocol):
    """Resultado mínimo exigido para checar o código de saída."""

    @property
    def returncode(self) -> int: ...


class CommandRunner(Protocol):
    """Assinatura compatível com subprocess.run para injeção em testes."""

    def __call__(
        self,
        command: list[str],
        *,
        cwd: Path,
        env: dict[str, str],
        check: bool,
    ) -> CommandResult: ...


def build_steps(*, include_native: bool = False) -> list[tuple[str, list[str]]]:
    """Define a sequência mínima alinhada ao job quality (e native opcional)."""
    steps: list[tuple[str, list[str]]] = [
        ("Dependências (pip check)", ["-m", "pip", "check"]),
        ("Lint (ruff check)", ["-m", "ruff", "check", "."]),
        ("Formatação (ruff format)", ["-m", "ruff", "format", "--check", "."]),
        ("Tipagem (mypy)", ["-m", "mypy"]),
        ("Testes (quality)", ["-m", "pytest", "-m", "not native_ui and not build", "-q"]),
    ]
    if include_native:
        steps.append(
            (
                "Interface nativa (native_ui)",
                ["-m", "pytest", "-m", "native_ui and not build", "-q"],
            )
        )
    return steps


def _default_runner(
    command: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    check: bool,
) -> subprocess.CompletedProcess[Any]:
    return subprocess.run(command, cwd=cwd, env=env, check=check)


def run_checks(
    python_executable: str = sys.executable,
    *,
    include_native: bool = False,
    cwd: Path = ROOT,
    runner: CommandRunner = _default_runner,
) -> int:
    """Executa cada verificação em ordem e interrompe na primeira falha."""
    env = os.environ.copy()
    if include_native:
        env["STUDYTIMER_NATIVE_UI"] = "1"
    for label, args in build_steps(include_native=include_native):
        print(f"[pre-commit] {label}...", flush=True)
        result = runner([python_executable, *args], cwd=cwd, env=env, check=False)
        if result.returncode != 0:
            print(f"[pre-commit] Falha em: {label}. Commit bloqueado.", file=sys.stderr, flush=True)
            return result.returncode or 1
    print("[pre-commit] Todas as verificações passaram.", flush=True)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--with-native",
        action="store_true",
        default=os.environ.get("STUDYTIMER_PRECOMMIT_NATIVE") == "1",
        help="Inclui a suíte native_ui (exige Tk real no Windows).",
    )
    args = parser.parse_args(argv)
    return run_checks(include_native=args.with_native)


if __name__ == "__main__":
    raise SystemExit(main())
