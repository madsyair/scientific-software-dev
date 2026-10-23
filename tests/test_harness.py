"""Self-tests for scripts/init_harness.py and scripts/run_gates.py."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / "scientific-software-dev"
INIT = SKILL / "scripts" / "init_harness.py"
GATES = SKILL / "scripts" / "run_gates.py"


def run(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(script), *args],
                          capture_output=True, text=True)


def fill_passing(root: Path) -> None:
    h = root / "harness"
    (h / "01-requirements.md").write_text(
        "# 01\n### FR-001 — densitas\n- AC-FR-001.1  dnn(0) = 0.3989423\n"
        "### NFR-001 — akurasi\n- AC-NFR-001.1  galat relatif <= 1e-12\n"
        "| F-01 | densitas normal | buku teks | FR-001 |\n## Di luar cakupan\n- multivariat\n")
    (h / "02-math" / "F-01.md").write_text(
        "# F-01\nClass: A\nStatus: CITED-VERIFIED\n"
        "## 8. Uji yang diturunkan (untuk A4)\n- [x] integral = 1\n")
    (h / "02-math" / "scripts" / "F-01_numeric.R").write_text("integrate(dnorm, -Inf, Inf)\n")
    (h / "03-design.md").write_text("| dnn | FR-001 | F-01 |\n")
    (h / "adr" / "ADR-001.md").write_text("# ADR-001\n")
    plan = h / "04-test-plan.md"
    plan.write_text(plan.read_text().replace("Bukti merah: TODO", "Bukti merah: 2 gagal sebelum implementasi"))
    (h / "06-review.md").write_text("- [x] [R1][major] diperbaiki\n- [ ] [R2][nit] gaya\nPutusan: APPROVE\n")
    tdir = root / "tests" / "testthat"
    tdir.mkdir(parents=True, exist_ok=True)
    (tdir / "test-dnn.R").write_text("# FR-001, NFR-001, F-01\ntest_that('x', expect_true(TRUE))\n")
    cfg = json.loads((h / "gates.json").read_text())
    cfg["commands"] = {g: [{"name": "ok", "cmd": "true"}] for g in ("G5", "G7", "G8")}
    (h / "gates.json").write_text(json.dumps(cfg))


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    (tmp_path / "DESCRIPTION").write_text("Package: toy\nVersion: 0.0.1\n")
    res = run(INIT, "--root", str(tmp_path), "--lang", "r", "--name", "toy")
    assert res.returncode == 0, res.stderr
    return tmp_path


@pytest.mark.parametrize("lang", ["r", "python", "julia"])
def test_init_creates_harness(tmp_path: Path, lang: str) -> None:
    res = run(INIT, "--root", str(tmp_path), "--lang", lang, "--name", "toy")
    assert res.returncode == 0, res.stderr
    h = tmp_path / "harness"
    for f in ["STATE.md", "01-requirements.md", "03-design.md", "04-test-plan.md",
              "06-review.md", "gates.json", "02-math/_MVR-TEMPLATE.md"]:
        assert (h / f).exists(), f
    assert json.loads((h / "gates.json").read_text())["language"] == lang


def test_init_is_idempotent(project: Path) -> None:
    state = project / "harness" / "STATE.md"
    state.write_text("edited")
    run(INIT, "--root", str(project), "--lang", "r", "--name", "toy")
    assert state.read_text() == "edited"
    assert (project / ".Rbuildignore").read_text().count("^harness$") == 1


def test_fresh_harness_fails(project: Path) -> None:
    assert run(GATES, "--root", str(project), "--skip-commands").returncode == 1


def test_filled_harness_passes(project: Path) -> None:
    fill_passing(project)
    res = run(GATES, "--root", str(project))
    assert res.returncode == 0, res.stdout
    assert (project / "harness" / "gate-report.md").exists()


def test_missing_acceptance_criterion_fails_g1(project: Path) -> None:
    fill_passing(project)
    req = project / "harness" / "01-requirements.md"
    req.write_text(req.read_text().replace("- AC-NFR-001.1  galat relatif <= 1e-12\n", ""))
    res = run(GATES, "--root", str(project), "--gate", "G1")
    assert res.returncode == 1 and "NFR-001" in res.stdout


def test_novel_formula_needs_critic(project: Path) -> None:
    fill_passing(project)
    mvr = project / "harness" / "02-math" / "F-01.md"
    mvr.write_text(mvr.read_text().replace("Class: A", "Class: C").replace("CITED-VERIFIED", "PROVEN"))
    assert run(GATES, "--root", str(project), "--gate", "G2").returncode == 1
    mvr.write_text(mvr.read_text() + "\n## Critic review (A2c)\nPutusan: REVISE\n"
                   "## Critic review (A2c) — putaran 2\nPutusan: ACCEPT\n")
    assert run(GATES, "--root", str(project), "--gate", "G2").returncode == 0


def test_numerically_supported_does_not_open_g2(project: Path) -> None:
    fill_passing(project)
    mvr = project / "harness" / "02-math" / "F-01.md"
    mvr.write_text(mvr.read_text().replace("CITED-VERIFIED", "NUMERICALLY-SUPPORTED"))
    assert run(GATES, "--root", str(project), "--gate", "G2").returncode == 1


def test_open_major_finding_fails_g6(project: Path) -> None:
    fill_passing(project)
    rev = project / "harness" / "06-review.md"
    rev.write_text(rev.read_text().replace("- [x] [R1][major]", "- [ ] [R1][major]"))
    assert run(GATES, "--root", str(project), "--gate", "G6").returncode == 1


def test_untraced_formula_fails_g4(project: Path) -> None:
    fill_passing(project)
    (project / "tests" / "testthat" / "test-dnn.R").write_text("# FR-001, NFR-001\n")
    res = run(GATES, "--root", str(project), "--gate", "G4")
    assert res.returncode == 1 and "F-01" in res.stdout


def test_failing_command_fails_g5(project: Path) -> None:
    fill_passing(project)
    cfg_path = project / "harness" / "gates.json"
    cfg = json.loads(cfg_path.read_text())
    cfg["commands"]["G5"] = [{"name": "tests", "cmd": "false"}]
    cfg_path.write_text(json.dumps(cfg))
    assert run(GATES, "--root", str(project), "--gate", "G5").returncode == 1
