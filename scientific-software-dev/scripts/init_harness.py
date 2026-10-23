#!/usr/bin/env python3
"""Initialise the agent harness (harness/ folder) for a scientific software project.

Usage:
    python init_harness.py --root PATH --lang r|python|julia --name PKG [--mode full] [--force]

Creates harness/ with artefact templates, STATE.md, and a language-specific
gates.json. Existing files are kept unless --force is given, so the script is
safe to re-run.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import shutil
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL_DIR / "assets" / "templates"
MODES = ("full", "feature", "patch", "audit", "release")


def default_gates(lang: str, cov_total: int = 80, cov_core: int = 90) -> dict:
    """Return the default gates.json content for a language."""
    base = {
        "language": lang,
        "coverage_min_total": cov_total,
        "coverage_min_core": cov_core,
        "loop_budget": 3,
        "command_timeout_sec": 1800,
    }
    if lang == "r":
        base["test_dirs"] = ["tests"]
        base["commands"] = {
            "G5": [
                {"name": "tests",
                 "cmd": "Rscript -e \"devtools::test(stop_on_failure = TRUE)\""},
                {"name": "lint",
                 "cmd": "Rscript -e \"l <- lintr::lint_package(); print(l); "
                        "quit(status = as.integer(length(l) > 0))\""},
                {"name": "coverage",
                 "cmd": "Rscript -e \"cv <- covr::percent_coverage(covr::package_coverage()); "
                        f"cat('coverage', cv, '\\n'); quit(status = as.integer(cv < {cov_total}))\""},
            ],
            "G7": [
                {"name": "document", "cmd": "Rscript -e \"devtools::document()\""},
                {"name": "examples", "cmd": "Rscript -e \"devtools::run_examples(run_donttest = TRUE)\""},
            ],
            "G8": [
                {"name": "check-as-cran",
                 "cmd": "Rscript -e \"devtools::check(args = '--as-cran', error_on = 'note')\""},
            ],
        }
    elif lang == "python":
        base["test_dirs"] = ["tests"]
        base["commands"] = {
            "G5": [
                {"name": "tests+coverage",
                 "cmd": f"python -m pytest -q --cov=src --cov-fail-under={cov_total}"},
                {"name": "ruff-lint", "cmd": "ruff check ."},
                {"name": "ruff-format", "cmd": "ruff format --check ."},
                {"name": "mypy", "cmd": "mypy src"},
            ],
            "G7": [
                {"name": "doctest", "cmd": "python -m pytest -q --doctest-modules src"},
            ],
            "G8": [
                {"name": "build", "cmd": "python -m build"},
                {"name": "twine-check", "cmd": "twine check dist/*"},
            ],
        }
    elif lang == "julia":
        base["test_dirs"] = ["test"]
        base["commands"] = {
            "G5": [
                {"name": "tests",
                 "cmd": "julia --project -e \"using Pkg; Pkg.test(coverage=true)\""},
            ],
            "G7": [
                {"name": "docs", "cmd": "julia --project=docs docs/make.jl"},
            ],
            "G8": [
                {"name": "tests-clean-env",
                 "cmd": "julia --project -e \"using Pkg; Pkg.test()\""},
            ],
        }
    else:
        raise ValueError(f"unsupported language: {lang}")
    return base


def copy_template(src: Path, dst: Path, force: bool, subs: dict[str, str] | None = None) -> str:
    """Copy one template, applying {{KEY}} substitutions. Returns a status word."""
    if dst.exists() and not force:
        return "kept"
    text = src.read_text(encoding="utf-8")
    for key, val in (subs or {}).items():
        text = text.replace("{{" + key + "}}", val)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8")
    return "written"


def add_build_ignore(root: Path) -> str | None:
    """For R packages, keep harness/ out of the built tarball."""
    desc = root / "DESCRIPTION"
    if not desc.exists():
        return None
    rbi = root / ".Rbuildignore"
    lines = rbi.read_text(encoding="utf-8").splitlines() if rbi.exists() else []
    if "^harness$" in lines:
        return "kept"
    lines.append("^harness$")
    rbi.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "updated"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", required=True, help="project root")
    ap.add_argument("--lang", required=True, choices=["r", "python", "julia"])
    ap.add_argument("--name", required=True, help="package name")
    ap.add_argument("--mode", default="full", choices=MODES)
    ap.add_argument("--coverage", type=int, default=80, help="minimum total coverage (%)")
    ap.add_argument("--force", action="store_true", help="overwrite existing harness files")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    h = root / "harness"
    subs = {
        "NAME": args.name,
        "LANG": args.lang,
        "MODE": args.mode,
        "DATE": _dt.date.today().isoformat(),
    }

    report: list[tuple[str, str]] = []
    plan = [
        ("STATE.md", h / "STATE.md"),
        ("01-requirements.md", h / "01-requirements.md"),
        ("MVR.md", h / "02-math" / "_MVR-TEMPLATE.md"),
        ("03-design.md", h / "03-design.md"),
        ("ADR.md", h / "adr" / "_ADR-TEMPLATE.md"),
        ("04-test-plan.md", h / "04-test-plan.md"),
        ("06-review.md", h / "06-review.md"),
        ("08-release.md", h / "08-release.md"),
    ]
    for tpl, dst in plan:
        report.append((str(dst.relative_to(root)), copy_template(TEMPLATES / tpl, dst, args.force, subs)))
    (h / "02-math" / "scripts").mkdir(parents=True, exist_ok=True)

    gates_path = h / "gates.json"
    if gates_path.exists() and not args.force:
        report.append(("harness/gates.json", "kept"))
    else:
        gates_path.write_text(json.dumps(default_gates(args.lang, args.coverage), indent=2) + "\n",
                              encoding="utf-8")
        report.append(("harness/gates.json", "written"))

    if args.lang == "r":
        st = add_build_ignore(root)
        if st:
            report.append((".Rbuildignore", st))

    # Copy verification helpers next to where tests will live (never overwrite).
    vdir = SKILL_DIR / "assets" / "verification"
    targets = {
        "r": (root / "tests" / "testthat", ["verify_distribution.R", "verify_estimator.R"], "helper-"),
        "python": (root / "tests", ["verify_distribution.py", "verify_estimator.py"], ""),
        "julia": (root / "test", ["verify_distribution.jl"], ""),
    }[args.lang]
    tdir, files, prefix = targets
    for f in files:
        dst = tdir / (prefix + f)
        if dst.exists():
            report.append((str(dst.relative_to(root)), "kept"))
            continue
        tdir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(vdir / f, dst)
        report.append((str(dst.relative_to(root)), "written"))

    width = max(len(p) for p, _ in report)
    for path, status in report:
        print(f"{path.ljust(width)}  {status}")
    print(f"\nHarness siap di {h}. Langkah berikutnya: A1 mengisi harness/01-requirements.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
