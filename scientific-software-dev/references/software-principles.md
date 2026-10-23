# Prinsip Software yang Baik (empat lapis)

Dipakai A3 saat mendesain, A5 saat menulis kode, dan A6 sebagai daftar periksa review.

## 1. Algoritma
- **Benar → stabil → cepat**, dalam urutan itu. Optimisasi tanpa uji kebenaran adalah taruhan.
- **Stabilitas numerik**
  - Kerjakan di ruang log untuk perkalian peluang/likelihood; sediakan argumen `log`/`log.p` seperti konvensi R.
  - Gunakan `log1p`, `expm1`, `logsumexp`, `log1mexp`, bentuk komplemen `lower.tail = FALSE` untuk peluang ekor.
  - Selesaikan sistem linear dengan faktorisasi (Cholesky/QR), bukan inversi eksplisit.
  - Varians/kovarians: algoritma Welford atau dua-lintasan, bukan `E[X²] − E[X]²`.
  - Penjumlahan panjang yang sensitif: Kahan/pairwise.
  - Bandingkan bilangan riil dengan toleransi relatif + absolut, bukan `==`.
- **Kompleksitas** dicatat di dokumentasi untuk fungsi yang berat; hindari O(n²) memori bila O(n) cukup.
- **Determinisme**: hasil sama untuk seed sama, lintas platform sejauh mungkin.

## 2. Kode
- **Satu tanggung jawab** per fungsi; fungsi > ~50 baris biasanya perlu dipecah.
- **DRY**: satu formula diimplementasikan di satu tempat; fungsi lain memanggilnya.
- **KISS & YAGNI**: jangan menambah parameter atau abstraksi untuk kebutuhan yang belum ada di 01-requirements.
- **Nama bermakna** yang mengikuti notasi domain bila jelas (`sigma`, `log_lik`), konsisten di seluruh paket.
- **Validasi masukan di batas API** dengan pesan galat yang menyebut argumen, nilai yang diterima, dan yang diharapkan.
- **Tanpa angka ajaib**: konstanta diberi nama dan didokumentasikan.
- **Tanpa efek samping tersembunyi**: jangan mengubah opsi global, seed global, atau direktori kerja tanpa mengembalikannya (R: `withr`/`on.exit`).
- **Kode mati, kode dikomentari, dan `print` debug** dihapus.
- **Gaya** mengikuti pemformat standar bahasa (styler/air untuk R, ruff format untuk Python, JuliaFormatter untuk Julia).

## 3. Paradigma dan bentuk pemrograman
Pilih idiom yang dikenal pengguna bahasa tersebut—itulah yang membuat API mudah dipelajari.

| | R | Python | Julia |
|---|---|---|---|
| Bawaan | Fungsional, vektorisasi, S3 | Fungsi + `dataclass`, NumPy vektorisasi | *Multiple dispatch*, tipe parametrik |
| Objek formal | S4 (validitas, dispatch ganda) | ABC/`Protocol` | Tipe abstrak + antarmuka |
| Objek berubah | R6 (bila benar-benar perlu) | Kelas biasa | `mutable struct` (jarang) |
| Konvensi | `d/p/q/r`, generik `print/summary/coef/predict` | `scipy.stats`, scikit-learn `fit/predict` | `Distributions.jl`, `StatsAPI.jl` |
| Kinerja | Vektorisasi; C++ via Rcpp bila terbukti perlu | NumPy/Numba/Cython bila terbukti perlu | Stabilitas tipe, hindari global tak bertipe |

Prinsip lintas bahasa:
- **Komposisi > pewarisan** dalam.
- **Imutabilitas** sebagai bawaan untuk objek hasil (hasil fit tidak berubah setelah dibuat).
- **Antarmuka kecil dan stabil**; fungsi internal tidak diekspor.
- **Fungsi murni** untuk inti numerik—mudah diuji, mudah diparalelkan.

## 4. Dokumentasi
- Setiap fungsi publik: apa, parameter (tipe, domain, bawaan), nilai kembali, galat, rumus + F-xx + sitasi, contoh yang berjalan.
- README dengan contoh minimal yang dapat disalin.
- Vignette pemakaian dan vignette metodologi.
- NEWS/CHANGELOG, CITATION, LICENSE.
- Komentar kode menjelaskan **mengapa**, bukan **apa**.

## 5. Proses
- Kontrol versi dengan komit kecil dan pesan bermakna (Conventional Commits disarankan: `feat:`, `fix:`, `test:`, `docs:`).
- CI menjalankan semua gerbang otomatis.
- Versi semantik.
- Tidak ada rilis dengan gerbang merah.
