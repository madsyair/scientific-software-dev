# scientific-software-dev

Skill Claude untuk mengembangkan perangkat lunak ilmiah—terutama pustaka R, Python, dan Julia—sebagai rangkaian agen yang saling terhubung, dengan verifikasi matematis untuk setiap formula dan algoritma, gerbang mutu yang dapat dieksekusi, serta uji lengkap.

## Isi

| Bagian | Isi |
|---|---|
| Metode | V-Model berlapis yang dijalankan iteratif per *increment*, dengan TDD di dasarnya |
| Agen | A0 orkestrator, A1 kebutuhan, A2 verifikator matematis, A2c kritikus bukti, A3 arsitek, A4 insinyur uji, A5 implementer, A6 reviewer, A7 dokumentasi, A8 rilis |
| Verifikasi matematis | Kelas A (mapan), B (terpublikasi), C (baru); status `CITED-VERIFIED`, `PROVEN`, `NUMERICALLY-SUPPORTED`, `CONJECTURE`, `REFUTED` |
| Harness | `init_harness.py` (membuat `harness/`), `run_gates.py` (gerbang G1–G8 + `gate-report.md`) |
| Helper verifikasi | R, Python, Julia: integral densitas, CDF/kuantil, KS, momen, gradien, studi simulasi bias/RMSE/cakupan |

## Struktur

```
scientific-software-dev/      # folder skill (inilah yang dipasang)
├── SKILL.md
├── agents/                   # instruksi per agen
├── references/               # metodologi, protokol verifikasi, katalog uji, rujukan bahasa
├── scripts/                  # init_harness.py, run_gates.py
└── assets/                   # templat artefak dan helper verifikasi
tests/                        # uji mandiri untuk skrip dan helper
.github/workflows/ci.yml      # CI: uji Python & R, lalu membangun berkas .skill
```

## Memasang

**Claude.ai / aplikasi Claude**: unduh `scientific-software-dev.skill` dari halaman [Releases](https://github.com/madsyair/scientific-software-dev/releases/latest), lalu unggah lewat pengaturan skill.

**Claude Code**: salin folder skill ke direktori skill Anda.

```bash
git clone https://github.com/madsyair/scientific-software-dev.git
cp -r scientific-software-dev/scientific-software-dev ~/.claude/skills/
```

## Memakai harness secara langsung

```bash
python scientific-software-dev/scripts/init_harness.py --root path/ke/paket --lang r --name namapaket
python scientific-software-dev/scripts/run_gates.py --root path/ke/paket
```

## Menjalankan uji

```bash
pip install pytest numpy scipy
python -m pytest -q tests

cd tests/testthat
Rscript -e 'testthat::test_file("test-verify-r.R")'   # butuh testthat, withr, numDeriv
```

Helper Julia (`assets/verification/verify_distribution.jl`) belum masuk CI.

## Lisensi

MIT

## Merilis versi baru

Ubah isi berkas `VERSION` (mis. `0.2.0`) lalu *push* ke `main`. Workflow *Release* akan membuat tag `v0.2.0`, membangun `scientific-software-dev.skill`, dan melampirkannya ke halaman Releases.
