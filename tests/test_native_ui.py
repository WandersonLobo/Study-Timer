"""Cada cenário Tk usa seu próprio processo e diretório de dados temporário."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from tests.native_manifest import NATIVE_SCENARIOS

pytestmark = [
    pytest.mark.native_ui,
    pytest.mark.skipif(
        sys.platform != "win32" or os.environ.get("STUDYTIMER_NATIVE_UI") != "1",
        reason="Aceite Tk real exige Windows e STUDYTIMER_NATIVE_UI=1.",
    ),
]


def run_scenario(scenario: str, mode: str, tmp_path: Path) -> subprocess.CompletedProcess[str]:
    stdout_path = tmp_path / f"{scenario}-{mode}-stdout.log"
    stderr_path = tmp_path / f"{scenario}-{mode}-stderr.log"
    timed_out: subprocess.TimeoutExpired | None = None
    with (
        stdout_path.open("w", encoding="utf-8") as stdout_file,
        stderr_path.open("w", encoding="utf-8") as stderr_file,
    ):
        process = subprocess.Popen(
            [sys.executable, "-m", "tests.native_ui_scenarios", scenario, str(tmp_path), mode],
            cwd=Path(__file__).resolve().parent.parent,
            stdout=stdout_file,
            stderr=stderr_file,
            text=True,
        )
        try:
            process.wait(timeout=120 if scenario == "visual" else 45)
        except subprocess.TimeoutExpired as error:
            timed_out = error
            # O redirector da venv pode ter filhos que ainda mantêm os arquivos abertos.
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=10,
                check=False,
            )
            process.kill()
            process.wait(timeout=5)
    stdout_text = stdout_path.read_text(encoding="utf-8", errors="replace")
    stderr_text = stderr_path.read_text(encoding="utf-8", errors="replace")
    if timed_out is not None:
        details = (stderr_text + stdout_text).strip()
        if details:
            timed_out.add_note(details)
        raise timed_out
    return subprocess.CompletedProcess(process.args, process.returncode, stdout_text, stderr_text)


@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("scenario", NATIVE_SCENARIOS)
def test_native_scenario(scenario: str, mode: str, tmp_path: Path) -> None:
    # CTk/Tcl mantêm estado global. Produção também cria uma raiz por processo.
    result = run_scenario(scenario, mode, tmp_path)
    assert result.returncode == 0, result.stderr + result.stdout
    if result.stdout.strip():
        print(result.stdout.strip())
    if scenario == "types_themes":
        reopened = run_scenario("reopened_types", mode, tmp_path)
        assert reopened.returncode == 0, reopened.stderr + reopened.stdout
