# Harness Engineering

"Harness" di sini punya dua arti yang saling melengkapi:
1. **Harness agen** — kerangka yang membuat rangkaian agen berjalan konsisten: state bersama, kontrak artefak, gerbang yang dapat dieksekusi, loop dengan anggaran, dan aturan eskalasi.
2. **Harness uji** — infrastruktur uji: fixture, nilai acuan, seed, kebijakan toleransi, dan perintah yang menjalankannya.

## 1. Struktur `harness/`
```
harness/
├── STATE.md            # sumber kebenaran: mode, increment, log putaran, tafsiran, keputusan
├── gates.json          # konfigurasi gerbang & perintah per bahasa
├── gate-report.md      # hasil run_gates.py terakhir (ditimpa setiap kali)
├── gate-report.json    # versi mesin
├── 01-requirements.md
├── 02-math/
│   ├── F-01.md ...     # MVR
│   └── scripts/        # skrip verifikasi simbolik/numerik/kritikus
├── 03-design.md
├── adr/ADR-001.md ...
├── 04-test-plan.md
├── 06-review.md
└── 08-release.md
```
Folder ini dimasukkan ke kontrol versi (untuk R, tambahkan `^harness$` ke `.Rbuildignore`; untuk Python, kecualikan dari distribusi di `pyproject.toml`).

## 2. Prinsip
- **State di berkas, bukan di ingatan.** Setiap agen memulai dengan membaca `STATE.md` dan artefak masukannya dari disk. Ini membuat proses dapat dilanjutkan di sesi lain dan membuat agen berkonteks bersih (A2c, A6) dapat bekerja.
- **Kontrak eksplisit.** Setiap agen hanya menulis ke berkas keluarannya. Pelanggaran kontrak (mis. A5 mengubah uji) dikembalikan.
- **Gerbang dapat dieksekusi.** Klaim "sudah selesai" harus didukung `gate-report.md`. Apa yang dapat diperiksa mesin diperiksa mesin; sisanya diperiksa agen review dengan daftar periksa.
- **Loop berbatas.** Setiap loop punya anggaran (bawaan 3 putaran). Habis anggaran = eskalasi, bukan mencoba terus.
- **Isolasi konteks untuk penilai.** Penilai tidak melihat penalaran pembuat.
- **Idempoten.** Menjalankan ulang `run_gates.py` tanpa perubahan memberi hasil sama.

## 3. `gates.json`
Dibuat oleh `init_harness.py`. Contoh untuk R:
```json
{
  "language": "r",
  "coverage_min_total": 80,
  "coverage_min_core": 90,
  "test_dirs": ["tests"],
  "loop_budget": 3,
  "commands": {
    "G5": [
      {"name": "tests",   "cmd": "Rscript -e \"devtools::test(stop_on_failure = TRUE)\""},
      {"name": "lint",    "cmd": "Rscript -e \"l <- lintr::lint_package(); print(l); quit(status = length(l) > 0)\""},
      {"name": "coverage","cmd": "Rscript -e \"cv <- covr::percent_coverage(covr::package_coverage()); cat(cv, '\\n'); quit(status = cv < 80)\""}
    ],
    "G7": [{"name": "document", "cmd": "Rscript -e \"devtools::document()\""}],
    "G8": [{"name": "check", "cmd": "Rscript -e \"devtools::check(args = '--as-cran', error_on = 'note')\""}]
  }
}
```
Perintah dapat diubah sesuai proyek. Setiap perintah lulus bila kode keluarnya 0.

## 4. Pemeriksaan artefak oleh `run_gates.py`
| Gerbang | Pemeriksaan otomatis |
|---|---|
| G1 | Ada ID `FR-\d+`/`NFR-\d+`; setiap ID punya baris `AC-<ID>`; tidak ada placeholder `TODO` |
| G2 | Setiap `F-xx` di 01 punya `02-math/F-xx.md`; baris `Status:` ∈ {CITED-VERIFIED, PROVEN}; kelas B/C punya `Putusan: ACCEPT` dari kritikus |
| G3 | Setiap FR muncul di `03-design.md`; folder `adr/` tidak kosong |
| G4 | Setiap FR dan F-xx muncul di berkas uji (konvensi tanda); `04-test-plan.md` memuat bukti merah |
| G5 | Perintah `commands.G5` lulus |
| G6 | `06-review.md` berisi `Putusan: APPROVE` dan tidak ada baris temuan `blocker`/`major` yang belum dicentang |
| G7 | Perintah `commands.G7` lulus |
| G8 | Semua gerbang sebelumnya lulus + perintah `commands.G8` lulus |

Gunakan `--skip-commands` untuk hanya memeriksa artefak (berguna bila perangkat bahasa belum terpasang), dan `--gate Gx` untuk satu gerbang.

## 5. Eskalasi yang baik
Saat menaikkan masalah ke pengguna, sajikan:
- apa yang gagal dan buktinya (kutipan gate-report atau temuan kritikus);
- 2–3 pilihan konkret beserta konsekuensinya;
- rekomendasi bila ada.
Contoh: "F-04 (estimator varians baru) belum terbukti tak bias; simulasi menunjukkan bias −2% pada n = 30. Pilihan: (a) pakai koreksi dari Rao (1985), terbukti; (b) pertahankan sebagai fungsi eksperimental non-bawaan; (c) saya coba strategi bukti lain (1 putaran lagi)."

## 6. Menjalankan tanpa subagen
Bila lingkungan tidak menyediakan subagen, simulasikan isolasi:
- Tulis artefak ke berkas, lalu mulai tahap review dengan membaca berkas itu dari awal.
- Kerjakan daftar periksa A2c/A6 butir demi butir dan tulis hasil setiap butir (bukan hanya kesimpulan).
- Nyatakan di laporan bahwa review tidak berkonteks terisolasi.
