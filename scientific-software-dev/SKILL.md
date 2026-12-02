---
name: scientific-software-dev
description: "Multi-agent workflow for building or extending software and libraries in R, Python, or Julia (packages, modules, statistical or numerical functions), with mathematical verification of every formula and algorithm, V-Model + iterative methodology, executable quality gates, loop and harness engineering, and the full test suite. Use it whenever the user wants to create, extend, refactor, fix, audit, or release a package or library (R package, CRAN, PyPI, Julia registry), implement an estimator, distribution, sampler, or algorithm as reusable code, or says 'buat paket R', 'pustaka Python', 'library Julia', 'implementasikan formula', 'verifikasi algoritma', 'kembangkan software', even if they do not mention agents or testing. Not for example code inside a book, module, or slide (the book skills handle that); book skills may call it to verify formula status or build a companion package."
---

# Scientific Software Development (multi-agent, verified)

Skill ini mengatur pengembangan perangkat lunak ilmiah—terutama pustaka R, Python, dan Julia—sebagai **rangkaian agen yang saling terhubung**. Setiap tahap metode pengembangan dikerjakan oleh satu agen dengan kontrak masukan/keluaran yang jelas. Gerbang mutu (*quality gate*) yang dapat dieksekusi memisahkan setiap tahap, dan loop umpan balik memperbaiki artefak sampai gerbang lolos atau masalah dinaikkan ke pengguna.

Tiga janji yang dijaga skill ini:

1. **Tidak ada formula atau algoritma yang masuk kode tanpa status verifikasi yang jujur.** Formula dari literatur dikutip dan diturunkan ulang; formula atau algoritma baru (belum terpublikasi) wajib dibuktikan, diperiksa secara simbolik dan numerik, lalu diserang oleh agen kritikus yang independen.
2. **Kode memenuhi prinsip perangkat lunak yang baik** di empat lapis: algoritma, kode, paradigma pemrograman, dan dokumentasi.
3. **Software lolos semua uji yang relevan** dengan jenis software yang dikembangkan, dan setiap kebutuhan dapat dilacak sampai ke uji yang membuktikannya.

## Kapan memakai mode apa

Pilih mode di awal agar biaya proses sepadan dengan pekerjaannya. Catat mode di `harness/STATE.md`.

| Mode | Kapan | Tahap yang dijalankan |
|---|---|---|
| `full` | Pustaka baru atau modul besar baru | Semua agen A1–A8 |
| `feature` | Menambah fungsi/fitur pada pustaka yang ada | A1 (ringkas), A2 bila ada formula, A3 (delta), A4–A7 |
| `patch` | Perbaikan bug | Uji regresi gagal dulu (A4) → A5 → A6; A2 bila bug menyentuh formula |
| `audit` | Memeriksa pustaka yang sudah ada | A2 + A6 + A4 (menambah uji yang hilang), hasilnya laporan temuan |
| `release` | Persiapan rilis CRAN/PyPI/General | A7 + A8, dengan G5–G8 |

Untuk perubahan sepele (salah ketik dokumentasi, ganti nama variabel lokal) cukup jalankan uji dan pemeriksa gaya; jangan memaksakan seluruh proses.

## Metodologi: V-Model berlapis iteratif

Sisi kiri V menurunkan spesifikasi; sisi kanan menguji setiap lapis dengan uji pasangannya. Pekerjaan dibagi menjadi **increment** kecil (satu fitur atau satu keluarga fungsi), dan setiap increment melewati V secara utuh. Rincian, matriks keterlacakan, dan alasan pemilihan metode ada di `references/methodology.md`.

```
A1 Kebutuhan (FR/NFR) ───────────────────────────── Uji penerimaan (acceptance) ─┐
  A2 Spesifikasi & verifikasi matematis ──────── Uji verifikasi numerik/statistik │
    A3 Arsitektur & desain API ────────────── Uji integrasi & kontrak API        │
      A4 Uji ditulis dulu (merah) ──► A5 Implementasi (hijau → refactor)          │
                      A6 Review independen ──► A7 Dokumentasi ──► A8 Rilis ◄───────┘
```

## Agen dan kontraknya

Setiap agen punya berkas instruksi sendiri di `agents/`. Baca berkas agen sebelum menjalankan tahapnya. Semua artefak disimpan di folder `harness/` di akar proyek agar setiap agen membaca dari sumber yang sama.

| Agen | Berkas | Masukan | Keluaran (kontrak) | Gerbang |
|---|---|---|---|---|
| A0 Orkestrator | `agents/a0-orchestrator.md` | Permintaan pengguna, `STATE.md` | Rencana increment, keputusan rute, eskalasi | — |
| A1 Analis Kebutuhan | `agents/a1-requirements.md` | Permintaan, konteks domain | `harness/01-requirements.md` | G1 |
| A2 Verifikator Matematis | `agents/a2-math-verifier.md` | Kebutuhan, rujukan | `harness/02-math/F-xx.md` (MVR) | G2 |
| A2c Kritikus Bukti | `agents/a2c-proof-critic.md` | MVR saja (konteks bersih) | Bagian *Critic review* di MVR | G2 |
| A3 Arsitek | `agents/a3-architect.md` | 01, 02 | `harness/03-design.md`, `harness/adr/` | G3 |
| A4 Insinyur Uji | `agents/a4-test-engineer.md` | 01, 02, 03 | Berkas uji + `harness/04-test-plan.md` | G4 |
| A5 Implementer | `agents/a5-implementer.md` | 03, uji merah | Kode sumber | G5 |
| A6 Reviewer | `agents/a6-reviewer.md` | Diff + 01–04 (konteks bersih) | `harness/06-review.md` | G6 |
| A7 Penulis Dokumentasi | `agents/a7-documentation.md` | Kode, 02, 03 | Dokumentasi, vignette/tutorial, NEWS | G7 |
| A8 Insinyur Rilis | `agents/a8-release.md` | Semua | CI, cek paket, versi, CITATION | G8 |

**Pemisahan peran disengaja.** A4 menulis uji sebelum A5 menulis kode supaya uji tidak dibuat menyesuaikan kode. A2c dan A6 bekerja dengan konteks bersih—mereka tidak melihat penalaran agen yang menghasilkan artefak—supaya pekerjaan tidak menilai dirinya sendiri.

### Menjalankan agen

- **Jika alat subagen tersedia** (Agent/Task): jalankan setiap agen sebagai subagen. Prompt subagen = isi berkas agen + jalur artefak masukan + jalur keluaran yang diharapkan. A2c dan A6 wajib subagen baru, bukan lanjutan subagen lain.
- **Jika tidak tersedia**: jalankan tahap secara berurutan dalam satu konteks dengan berganti peran secara eksplisit. Untuk A2c dan A6, baca ulang artefak dari berkas (bukan dari ingatan percakapan) dan kerjakan daftar periksa adversarialnya butir demi butir. Sebutkan kepada pengguna bahwa review dilakukan tanpa isolasi konteks.

## Harness: state, gerbang, dan loop

Harness adalah kerangka yang membuat proses ini dapat diulang dan diaudit. Rinciannya di `references/harness-engineering.md`.

**Inisialisasi** (sekali per proyek):

```bash
python <skill-dir>/scripts/init_harness.py --root <proyek> --lang r|python|julia --name <nama-paket> --mode full
```

Skrip ini membuat `harness/` beserta templat artefak, `STATE.md`, dan `gates.json` yang sesuai bahasa, lalu menyalin helper verifikasi dari `assets/verification/` ke folder uji. Skrip aman dijalankan ulang (berkas yang ada tidak ditimpa tanpa `--force`). Sesuaikan perintah di `gates.json` bila proyek memakai alat lain.

**Gerbang** dijalankan dengan:

```bash
python <skill-dir>/scripts/run_gates.py --root <proyek> [--gate G2] [--skip-commands]
```

Skrip memeriksa artefak (FR punya kriteria penerimaan, semua formula berstatus terverifikasi, setiap FR terlacak ke uji, temuan review *blocker* sudah tertutup) lalu menjalankan perintah bahasa (uji, lint, cakupan, cek paket). Hasilnya ditulis ke `harness/gate-report.md` dan kode keluar ≠ 0 bila ada gerbang yang gagal. Jangan menyatakan suatu tahap selesai bila gerbangnya belum lolos.

| Gerbang | Lolos bila |
|---|---|
| G1 Kebutuhan | Setiap FR/NFR punya ID dan kriteria penerimaan yang dapat diuji |
| G2 Matematika | Setiap formula/algoritma F-xx berstatus `CITED-VERIFIED` atau `PROVEN`; formula baru punya tanda tangan kritikus |
| G3 Desain | Setiap FR terpetakan ke elemen API; keputusan penting tercatat sebagai ADR |
| G4 Uji-dulu | Uji untuk increment ini ada dan gagal sebelum implementasi |
| G5 Build & uji | Semua uji lulus, cakupan ≥ ambang, lint/tipe bersih |
| G6 Review | Tidak ada temuan `blocker`/`major` yang terbuka |
| G7 Dokumentasi | Semua fungsi publik terdokumentasi dengan contoh yang berjalan; vignette terbangun |
| G8 Rilis | Cek paket penuh bersih (mis. `R CMD check --as-cran` 0/0/0), versi & NEWS diperbarui |

**Loop** yang dijalankan orkestrator:

- **Loop TDD** (A4↔A5): merah → hijau → refactor, per unit fungsi.
- **Loop verifikasi** (A2↔A2c): turunkan → periksa simbolik/numerik → kritik → revisi. Maksimum 3 putaran; jika belum lolos, eskalasi ke pengguna.
- **Loop review** (A5↔A6): perbaiki temuan sampai G6 lolos. Maksimum 3 putaran.
- **Loop increment** (A0): setelah G5–G7 lolos untuk satu increment, lanjut ke increment berikutnya.

Setiap putaran dicatat di `STATE.md` (siapa, gerbang apa, hasil, langkah berikutnya). Jika anggaran putaran habis, atau keputusan tidak dapat dibatalkan dan masuk akal ke dua arah, berhenti dan tanyakan pengguna.

## Aturan verifikasi matematis (ringkas)

Protokol lengkap: `references/math-verification.md`. Ringkasnya, setiap formula dan algoritma diberi ID `F-xx`, diklasifikasikan, lalu diberi status yang jujur:

| Kelas | Contoh | Bukti minimum |
|---|---|---|
| **A** Mapan | Densitas normal, OLS, algoritma Welford | Kutipan rujukan + turunan ulang singkat + uji numerik |
| **B** Terpublikasi, sumber tunggal/baru | Estimator dari satu artikel jurnal | A + verifikasi simbolik (CAS) + replikasi hasil numerik artikel bila ada |
| **C** Baru, belum terpublikasi | Formula/algoritma yang dikembangkan sendiri | Bukti tertulis lengkap + verifikasi simbolik + verifikasi numerik/simulasi + lolos kritikus independen |

Status yang diperbolehkan: `CITED-VERIFIED`, `PROVEN`, `NUMERICALLY-SUPPORTED`, `CONJECTURE`, `REFUTED`. Hanya dua status pertama yang membuka G2. Jangan pernah menulis "terbukti" untuk sesuatu yang hanya didukung simulasi—simulasi dapat membantah, tetapi tidak dapat membuktikan. Formula kelas C yang belum `PROVEN` hanya boleh masuk paket bila pengguna menyetujuinya secara eksplisit, diberi label eksperimental di dokumentasi, dan tidak menjadi bawaan (*default*).

Algoritma diperlakukan sama: buktikan kebenaran (invarian loop, terminasi), kompleksitas, stabilitas numerik, dan—untuk algoritma iteratif/stokastik—konvergensi atau invariansi distribusi target.

## Prinsip software yang baik

Rincian dan daftar periksa: `references/software-principles.md`. Inti per lapis:

- **Algoritma**: benar dulu, lalu stabil secara numerik (ruang log, hindari pembatalan katastrofik), lalu efisien dengan kompleksitas yang tercatat.
- **Kode**: fungsi kecil dengan satu tanggung jawab, nama yang bermakna, validasi masukan di batas API, galat yang informatif, tanpa duplikasi logika, tanpa angka ajaib.
- **Paradigma**: ikuti idiom bahasa—R: fungsional + S3 (S4/R6 bila ada alasan, dicatat sebagai ADR); Python: fungsi + `dataclass`/kelas dengan *type hints*; Julia: *multiple dispatch* dan stabilitas tipe.
- **Dokumentasi**: setiap fungsi publik punya deskripsi, parameter, nilai kembali, contoh yang berjalan, dan rujukan formula (`F-xx` + sitasi). Vignette/tutorial memuat turunan matematis untuk formula kelas B dan C.

## Uji yang diperlukan

Katalog lengkap dan kebijakan toleransi: `references/testing-catalog.md`. Pilih uji berdasarkan apa yang dikembangkan—misalnya distribusi probabilitas memerlukan uji integrasi densitas = 1, konsistensi CDF/kuantil, dan uji goodness-of-fit pembangkit acak; estimator memerlukan simulasi Monte Carlo untuk bias, RMSE, dan cakupan interval; sampler MCMC memerlukan uji kalibrasi berbasis simulasi (SBC). Templat siap pakai ada di `assets/verification/` untuk R, Python, dan Julia.

Uji statistik dalam rangkaian uji harus deterministik (seed tetap) dan dirancang dengan peluang gagal palsu yang terkendali; jelaskan toleransinya di komentar uji.

## Rujukan per bahasa

Baca berkas bahasa yang dipakai sebelum A3 mulai mendesain:

- R → `references/lang-r.md` (usethis, devtools, testthat 3e, roxygen2, lintr, covr, `R CMD check --as-cran`, pkgdown)
- Python → `references/lang-python.md` (pyproject, uv, ruff, mypy, pytest, hypothesis, numpydoc, mkdocs/sphinx)
- Julia → `references/lang-julia.md` (PkgTemplates, Test, Aqua.jl, JET.jl, Documenter.jl, BenchmarkTools)

## Melapor ke pengguna

Di akhir setiap increment, laporkan secara singkat: increment apa yang selesai, status gerbang (tabel ringkas dari `gate-report.md`), status setiap formula F-xx, temuan yang masih terbuka, dan langkah berikutnya. Untuk formula kelas C, sebutkan secara eksplisit bahwa formula itu belum terpublikasi dan apa saja bukti yang mendukungnya.
