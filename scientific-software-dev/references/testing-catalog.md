# Katalog Uji

## Daftar isi
1. Matriks: jenis software → uji wajib
2. Kebijakan toleransi
3. Uji statistik tanpa *flaky test*
4. Cakupan dan mutasi
5. Templat di `assets/verification/`

---

## 1. Matriks: jenis software → uji wajib

| Jenis software | Uji wajib (selain unit, kasus tepi, integrasi) |
|---|---|
| **Distribusi probabilitas** (d/p/q/r, logpdf, cdf, ppf, rand) | Integral densitas = 1; CDF = ∫densitas; `q(p(x)) = x`, `p(q(u)) = u`; monoton CDF; batas dukungan (0 / −Inf di luar); kasus khusus tereduksi ke distribusi mapan; nilai acuan; akurasi ekor vs presisi tinggi; pembangkit acak: uji KS/AD + momen; argumen `log`/`lower.tail` konsisten; daur ulang vektor (R) / *broadcasting* (Python, Julia) |
| **Estimator / model** (fit, MLE, regresi) | Replikasi hasil acuan (artikel, paket mapan, data sintetis dengan parameter diketahui); skor/gradien = beda hingga; Hessian/galat baku vs bootstrap/beda hingga; simulasi bias, RMSE, cakupan; invariansi (ulang urutan baris, skala ulang) sesuai teori; kasus data degeneratif (kolinear, n < p, semua sama) |
| **Uji hipotesis** | Ukuran (tipe I) di bawah H0 ≈ α lewat simulasi; nilai-p seragam di bawah H0; kuasa naik dengan n; nilai acuan |
| **Sampler MCMC / Bayes** | SBC; kasus konjugat vs posterior analitik; diagnostik R̂/ESS pada model uji; reproduktibilitas dengan seed |
| **Algoritma numerik** (optimisasi, akar, integrasi, aljabar linear) | Masalah dengan solusi diketahui; kondisi buruk; kriteria berhenti; batas iterasi; galat relatif vs oracle presisi tinggi |
| **Small Area Estimation / survei** | Konsistensi agregasi (benchmarking), perbandingan dengan estimator langsung pada area besar, MSE/RRMSE lewat simulasi, penanganan bobot desain |
| **Pengolahan data / ETL** | Skema masukan/keluaran, nilai hilang, tipe, idempotensi, ukuran besar (uji asap) |
| **Antarmuka (CLI/Shiny/web)** | Uji *snapshot* keluaran; uji end-to-end (shinytest2, playwright) bila ada |
| **Kode C/C++/Fortran terkompilasi** | Uji sama dengan versi bahasa tingkat tinggi (oracle); sanitizer/valgrind bila tersedia |

## 2. Kebijakan toleransi
Tulis alasan toleransi di komentar uji.

| Kasus | Toleransi tipikal |
|---|---|
| Fungsi elementer halus vs acuan presisi tinggi | relatif 1e-12 – 1e-14 |
| Fungsi khusus (gamma tak lengkap, Bessel) | relatif 1e-10 |
| Hasil kuadratur numerik | galat yang dilaporkan integrator × 10 |
| Gradien beda hingga terpusat | relatif ~1e-6 (langkah ~1e-5 × skala) |
| Optimisasi | toleransi konvergensi optimizer × 10 |
| Statistik Monte Carlo | k × MCSE (lihat §3) |

Uji untuk `NaN`/`Inf` dengan fungsi khusus (`expect_identical`, `np.isnan`, `isnan`), bukan perbandingan numerik.

## 3. Uji statistik tanpa *flaky test*
Uji acak yang kadang gagal merusak kepercayaan pada rangkaian uji.

- **Seed tetap** di setiap uji stokastik.
- **Toleransi dari MCSE**: untuk rata-rata, MCSE = s/√R. Gunakan |estimasi − target| < k·MCSE dengan k = 4 (peluang gagal palsu ≈ 6e-5 per uji, di bawah normalitas).
- **Uji goodness-of-fit** (KS, χ²): pakai α kecil (mis. 1e-4) karena seed sudah tetap; tujuan uji adalah mendeteksi kesalahan kasar, bukan menguji hipotesis.
- **Banyak uji sekaligus**: koreksi Bonferroni pada α bila satu uji memeriksa banyak sel parameter.
- **Pisahkan** simulasi besar (skrip MVR, dijalankan manual/terjadwal) dari uji unit cepat (< ~1 menit total untuk satu fungsi). Di R, uji berat diberi `skip_on_cran()`.

## 4. Cakupan dan mutasi
- Ambang bawaan: 90% baris untuk inti numerik, 80% keseluruhan (atur di `harness/gates.json`).
- Cakupan tinggi bukan bukti uji yang baik. Untuk inti numerik, gunakan *mutation testing* (mutmut untuk Python) atau mutasi manual oleh A6: ubah operator/konstanta dan pastikan ada uji yang gagal.

## 5. Templat di `assets/verification/`
| Berkas | Isi |
|---|---|
| `verify_distribution.R` | Fungsi pemeriksa d/p/q/r: integral, CDF, invers kuantil, KS, momen, gradien |
| `verify_estimator.R` | Kerangka studi simulasi: bias, RMSE, cakupan dengan MCSE |
| `verify_distribution.py` | Setara Python berbasis NumPy/SciPy |
| `verify_estimator.py` | Setara Python |
| `verify_distribution.jl` | Setara Julia (QuadGK, HypothesisTests) |

`init_harness.py` menyalin templat ini ke folder uji proyek; panggil dari uji dengan tanda FR/F-xx yang sesuai.

Catatan penting untuk uji integral: kuadratur adaptif pada rentang tak hingga dapat melewatkan densitas yang sangat terkonsentrasi dan mengembalikan ≈ 0. Karena itu helper menerima fungsi kuantil (`qfun` di R, `ppf` di Python; di Julia otomatis lewat `quantile`) untuk memecah integral pada titik-titik kuantil. Fungsi kuantil milik paket sendiri boleh dipakai di sini, karena ia hanya menentukan titik pecah, bukan nilai integral.
