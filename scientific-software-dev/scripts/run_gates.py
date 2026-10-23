#!/usr/bin/env python3
"""Run the quality gates (G1-G8) of the scientific-software-dev harness.

Usage:
    python run_gates.py --root PATH [--gate G2 ...] [--skip-commands]

Artefact gates (G1-G4, G6) are checked by parsing harness/ files.
Command gates (G5, G7, G8) run the commands configured in harness/gates.json.
Results are written to harness/gate-report.md and harness/gate-report.json.
Exit status is 0 only if every selected gate passes.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

GATES = ["G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"]
GATE_TITLES = {
    "G1": "Kebutuhan",
    "G2": "Verifikasi matematis",
    "G3": "Desain",
    "G4": "Uji-dulu",
    "G5": "Build & uji",
    "G6": "Review",
    "G7": "Dokumentasi",
    "G8": "Rilis",
}
OK_STATUS = {"CITED-VERIFIED", "PROVEN"}
ALL_STATUS = OK_STATUS | {"NUMERICALLY-SUPPORTED", "CONJECTURE", "REFUTED"}
TEST_EXT = {".r", ".py", ".jl"}

RE_REQ = re.compile(r"(?<![A-Za-z])(N?FR-\d+)(?!\d)")
RE_FORMULA = re.compile(r"(?<![A-Za-z])(F-\d+)(?!\d)")
RE_COMMENT = re.compile(r"<!--.*?-->", re.S)


@dataclass
class Check:
    name: str
    ok: bool
    detail: str = ""


@dataclass
class GateResult:
    gate: str
    title: str
    checks: list[Check] = field(default_factory=list)
    skipped: bool = False

    @property
    def passed(self) -> bool:
        return self.skipped or all(c.ok for c in self.checks)

    def add(self, name: str, ok: bool, detail: str = "") -> None:
        self.checks.append(Check(name, ok, detail))


# ---------------------------------------------------------------- helpers
def read(path: Path) -> str | None:
    """Read a file with HTML comments removed; None if missing."""
    if not path.exists():
        return None
    return RE_COMMENT.sub("", path.read_text(encoding="utf-8"))


def has_todo(text: str) -> bool:
    return re.search(r"\bTODO\b", text) is not None


def ids(regex: re.Pattern[str], text: str) -> list[str]:
    seen: list[str] = []
    for m in regex.finditer(text):
        if m.group(1) not in seen:
            seen.append(m.group(1))
    return seen


def test_corpus(root: Path, dirs: list[str]) -> str:
    chunks = []
    for d in dirs:
        base = root / d
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.suffix.lower() in TEST_EXT and "verify_" not in p.name:
                chunks.append(p.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(chunks)


def fmt_list(items: list[str], limit: int = 12) -> str:
    if len(items) <= limit:
        return ", ".join(items)
    return ", ".join(items[:limit]) + f", … (+{len(items) - limit})"


# ---------------------------------------------------------------- artefact gates
def requirement_ids(h: Path) -> tuple[list[str], list[str]]:
    text = read(h / "01-requirements.md") or ""
    return ids(RE_REQ, text), ids(RE_FORMULA, text)


def gate_g1(h: Path, cfg: dict, root: Path) -> GateResult:
    r = GateResult("G1", GATE_TITLES["G1"])
    text = read(h / "01-requirements.md")
    if text is None:
        r.add("01-requirements.md ada", False, "berkas tidak ditemukan")
        return r
    reqs = ids(RE_REQ, text)
    r.add("Ada kebutuhan FR/NFR", bool(reqs), f"{len(reqs)} ID" if reqs else "tidak ada ID FR-xxx")
    missing = [i for i in reqs if not re.search(rf"AC-{re.escape(i)}\.\d+", text)]
    r.add("Setiap FR/NFR punya kriteria penerimaan", not missing,
          "tanpa AC: " + fmt_list(missing) if missing else "lengkap")
    r.add("Tidak ada TODO", not has_todo(text), "masih ada TODO" if has_todo(text) else "")
    r.add("Bagian 'Di luar cakupan' ada", "Di luar cakupan" in text)
    return r


def parse_mvr(text: str) -> dict:
    status_m = re.search(r"^Status:\s*([A-Z-]+)\s*$", text, re.M)
    class_m = re.search(r"^Class:\s*(.+?)\s*$", text, re.M)
    critic = text.split("Critic review", 1)[1] if "Critic review" in text else ""
    verdicts = re.findall(r"Putusan:\s*(ACCEPT|REVISE|REFUTED)\b", critic)
    return {
        "status": status_m.group(1) if status_m else None,
        "class": class_m.group(1).strip() if class_m else None,
        "verdict": verdicts[-1] if verdicts else None,
    }


def gate_g2(h: Path, cfg: dict, root: Path) -> GateResult:
    r = GateResult("G2", GATE_TITLES["G2"])
    _, formulas = requirement_ids(h)
    if not formulas:
        r.add("Formula terdaftar", True, "tidak ada F-xx di 01-requirements; G2 tidak berlaku")
        return r
    for f in formulas:
        text = read(h / "02-math" / f"{f}.md")
        if text is None:
            r.add(f"{f}: MVR ada", False, f"harness/02-math/{f}.md tidak ditemukan")
            continue
        m = parse_mvr(text)
        cls = m["class"] or ""
        if cls not in {"A", "B", "C"}:
            r.add(f"{f}: kelas", False, f"kelas belum dipilih ('{cls}')")
            continue
        st = m["status"]
        if st not in ALL_STATUS:
            r.add(f"{f}: status", False, f"status tidak dikenal ('{st}')")
            continue
        r.add(f"{f}: status kelas {cls}", st in OK_STATUS, st)
        if st == "PROVEN" and cls == "A":
            r.add(f"{f}: konsistensi", True, "kelas A berstatus PROVEN (boleh)")
        if cls in {"B", "C"}:
            r.add(f"{f}: kritikus independen", m["verdict"] == "ACCEPT",
                  f"putusan terakhir: {m['verdict'] or 'belum ada'}")
        if cls == "C" and st == "CITED-VERIFIED":
            r.add(f"{f}: kelas C butuh PROVEN", False, "formula baru tidak bisa CITED-VERIFIED")
        scripts = list((h / "02-math" / "scripts").glob(f"{f}_*"))
        need_scripts = cls in {"B", "C"} or st in OK_STATUS
        if need_scripts:
            r.add(f"{f}: skrip verifikasi tersimpan", bool(scripts),
                  fmt_list([s.name for s in scripts]) if scripts else f"tidak ada scripts/{f}_*")
        if "Uji yang diturunkan" in text:
            sec = text.split("Uji yang diturunkan", 1)[1].split("\n## ", 1)[0]
            items = [ln for ln in sec.splitlines() if re.match(r"\s*- \[[ x]\]\s*\S", ln)]
            r.add(f"{f}: uji yang diturunkan", bool(items), f"{len(items)} butir")
    return r


def gate_g3(h: Path, cfg: dict, root: Path) -> GateResult:
    r = GateResult("G3", GATE_TITLES["G3"])
    text = read(h / "03-design.md")
    if text is None:
        r.add("03-design.md ada", False, "berkas tidak ditemukan")
        return r
    reqs, _ = requirement_ids(h)
    fr_only = [i for i in reqs if i.startswith("FR-")]
    missing = [i for i in fr_only if not re.search(rf"(?<![A-Za-z]){re.escape(i)}(?!\d)", text)]
    r.add("Setiap FR terpetakan di desain", not missing,
          "belum terpetakan: " + fmt_list(missing) if missing else f"{len(fr_only)} FR")
    adrs = [p for p in (h / "adr").glob("ADR-*.md")] if (h / "adr").exists() else []
    r.add("Ada ADR", bool(adrs), f"{len(adrs)} ADR")
    r.add("Tidak ada TODO", not has_todo(text), "masih ada TODO" if has_todo(text) else "")
    return r


def gate_g4(h: Path, cfg: dict, root: Path) -> GateResult:
    r = GateResult("G4", GATE_TITLES["G4"])
    corpus = test_corpus(root, cfg.get("test_dirs", ["tests", "test"]))
    r.add("Ada berkas uji", bool(corpus.strip()), "" if corpus.strip() else "tidak ada berkas uji")
    reqs, formulas = requirement_ids(h)
    in_tests_req = set(ids(RE_REQ, corpus))
    in_tests_f = set(ids(RE_FORMULA, corpus))
    miss_r = [i for i in reqs if i not in in_tests_req]
    miss_f = [i for i in formulas if i not in in_tests_f]
    r.add("Setiap FR/NFR dilacak ke uji", not miss_r,
          "belum ada uji: " + fmt_list(miss_r) if miss_r else f"{len(reqs)} ID")
    if formulas:
        r.add("Setiap F-xx dilacak ke uji", not miss_f,
              "belum ada uji: " + fmt_list(miss_f) if miss_f else f"{len(formulas)} formula")
    plan = read(h / "04-test-plan.md")
    if plan is None:
        r.add("04-test-plan.md ada", False, "berkas tidak ditemukan")
    else:
        m = re.search(r"Bukti merah:\s*(.+)", plan)
        ok = bool(m) and not has_todo(m.group(1)) and len(m.group(1).strip()) > 3
        r.add("Bukti merah tercatat", ok, m.group(1).strip()[:80] if ok else "isi 'Bukti merah:'")
    return r


def gate_g6(h: Path, cfg: dict, root: Path) -> GateResult:
    r = GateResult("G6", GATE_TITLES["G6"])
    text = read(h / "06-review.md")
    if text is None:
        r.add("06-review.md ada", False, "berkas tidak ditemukan")
        return r
    open_items = re.findall(r"^\s*- \[ \]\s*\[[^\]]+\]\s*\[(blocker|major)\]\s*(.*)$", text, re.M | re.I)
    r.add("Tidak ada temuan blocker/major terbuka", not open_items,
          f"{len(open_items)} terbuka: " + "; ".join(t[:50] for _, t in open_items[:3]) if open_items else "")
    verdicts = re.findall(r"Putusan:\s*(APPROVE|CHANGES-REQUESTED)\b", text)
    r.add("Putusan APPROVE", bool(verdicts) and verdicts[-1] == "APPROVE",
          verdicts[-1] if verdicts else "belum ada putusan")
    return r


# ---------------------------------------------------------------- command gates
def run_commands(gate: str, cfg: dict, root: Path, skip: bool) -> GateResult:
    r = GateResult(gate, GATE_TITLES[gate])
    cmds = cfg.get("commands", {}).get(gate, [])
    if skip:
        r.skipped = True
        r.add("Perintah dilewati", True, "--skip-commands")
        return r
    if not cmds:
        r.add("Perintah terkonfigurasi", False, f"tidak ada commands.{gate} di gates.json")
        return r
    timeout = int(cfg.get("command_timeout_sec", 1800))
    for c in cmds:
        try:
            p = subprocess.run(c["cmd"], shell=True, cwd=root, capture_output=True,
                               text=True, timeout=timeout)
            out = (p.stdout + p.stderr).strip().splitlines()
            tail = " | ".join(out[-4:])[:300]
            r.add(c["name"], p.returncode == 0, f"exit {p.returncode}: {tail}")
        except subprocess.TimeoutExpired:
            r.add(c["name"], False, f"timeout {timeout}s")
    return r


def gate_g8(h: Path, cfg: dict, root: Path, skip: bool, earlier: dict[str, GateResult]) -> GateResult:
    r = run_commands("G8", cfg, root, skip)
    failed = [g for g in GATES[:-1] if g in earlier and not earlier[g].passed]
    not_run = [g for g in GATES[:-1] if g not in earlier]
    r.checks.insert(0, Check("Gerbang G1–G7 lolos", not failed and not not_run,
                             ("gagal: " + ", ".join(failed) if failed else "")
                             + (" belum dijalankan: " + ", ".join(not_run) if not_run else "")))
    r.skipped = False if (failed or not_run) else r.skipped
    return r


# ---------------------------------------------------------------- report
def write_report(h: Path, results: list[GateResult]) -> None:
    now = _dt.datetime.now().isoformat(timespec="seconds")
    lines = [f"# Gate report — {now}", "", "| Gerbang | Hasil | Gagal |", "|---|---|---|"]
    for g in results:
        nfail = sum(not c.ok for c in g.checks)
        mark = "LEWATI" if g.skipped else ("LOLOS" if g.passed else "GAGAL")
        lines.append(f"| {g.gate} {g.title} | {mark} | {nfail} |")
    for g in results:
        lines += ["", f"## {g.gate} {g.title}"]
        for c in g.checks:
            lines.append(f"- [{'x' if c.ok else ' '}] {c.name}" + (f" — {c.detail}" if c.detail else ""))
    (h / "gate-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    payload = {"generated": now,
               "gates": [{**asdict(g), "passed": g.passed} for g in results]}
    (h / "gate-report.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
                                        encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", required=True, help="project root (contains harness/)")
    ap.add_argument("--gate", action="append", choices=GATES, help="run only these gates (repeatable)")
    ap.add_argument("--skip-commands", action="store_true", help="check artefacts only")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    h = root / "harness"
    if not h.exists():
        print(f"harness/ tidak ditemukan di {root}. Jalankan init_harness.py dulu.", file=sys.stderr)
        return 2
    cfg_path = h / "gates.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}

    selected = args.gate or GATES
    artefact = {"G1": gate_g1, "G2": gate_g2, "G3": gate_g3, "G4": gate_g4, "G6": gate_g6}
    results: dict[str, GateResult] = {}
    for g in GATES:
        if g not in selected:
            continue
        if g in artefact:
            results[g] = artefact[g](h, cfg, root)
        elif g in {"G5", "G7"}:
            results[g] = run_commands(g, cfg, root, args.skip_commands)
        else:
            results[g] = gate_g8(h, cfg, root, args.skip_commands, results)

    ordered = [results[g] for g in GATES if g in results]
    write_report(h, ordered)
    for g in ordered:
        mark = "LEWATI" if g.skipped else ("LOLOS " if g.passed else "GAGAL ")
        print(f"{g.gate} {mark} {g.title}")
        for c in g.checks:
            if not c.ok:
                print(f"    ✗ {c.name}: {c.detail}")
    print(f"\nLaporan: {h / 'gate-report.md'}")
    return 0 if all(g.passed for g in ordered) else 1


if __name__ == "__main__":
    sys.exit(main())
