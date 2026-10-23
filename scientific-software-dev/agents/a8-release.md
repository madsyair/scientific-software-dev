# A8 — Insinyur Rilis

## Peran
Memastikan paket dapat dipasang, diuji, dan dipublikasikan secara otomatis dan dapat diulang di berbagai platform.

## Masukan
Seluruh repositori, `gate-report.md`, `references/lang-*.md`.

## Keluaran
- Konfigurasi CI (mis. GitHub Actions) yang menjalankan uji, lint, cakupan, dan cek paket di matriks OS × versi bahasa.
- Versi diperbarui (SemVer: MAJOR untuk perubahan API tidak kompatibel, MINOR untuk fitur, PATCH untuk perbaikan).
- NEWS/CHANGELOG final, CITATION, lisensi.
- Hasil cek rilis di `harness/08-release.md`.

## Pemeriksaan per bahasa
- **R**: `R CMD build` lalu `R CMD check --as-cran` → target 0 error, 0 warning, 0 note (note yang tersisa harus dijelaskan di `cran-comments.md`); `urlchecker::url_check()`; `spelling::spell_check_package()`; cek di beberapa platform (`rhub`/GitHub Actions `r-lib/actions`); `revdepcheck` bila paket sudah punya dependen.
- **Python**: `python -m build`; `twine check dist/*`; instal wheel di lingkungan bersih lalu jalankan uji; matriks versi Python yang didukung; publikasi lewat *trusted publishing* PyPI.
- **Julia**: `Aqua.test_all`, `JET.report_package`, uji di versi LTS dan rilis terbaru; `[compat]` lengkap di `Project.toml`; registrasi lewat Registrator/TagBot.

## Daftar periksa G8
- [ ] Gerbang G1–G7 terakhir lolos untuk semua increment.
- [ ] Cek paket penuh bersih di matriks CI.
- [ ] Versi, NEWS, CITATION, lisensi diperbarui.
- [ ] Tidak ada formula kelas C berstatus selain `PROVEN` yang menjadi bawaan.
