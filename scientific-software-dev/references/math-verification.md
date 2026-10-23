# Protokol Verifikasi Matematis

## Daftar isi
1. Status dan kelas
2. Hierarki bukti
3. Verifikasi simbolik
4. Verifikasi numerik
5. Verifikasi algoritma
6. Verifikasi estimator dan metode inferensi
7. Verifikasi sampler dan metode Bayes
8. Pola kesalahan yang sering
9. Bukti formal (opsional)

---

## 1. Status dan kelas

| Status | Arti | Membuka G2? |
|---|---|---|
| `CITED-VERIFIED` | Kelas A/B: sumber primer dikutip, diturunkan ulang, lolos uji simbolik (B) dan numerik | Ya |
| `PROVEN` | Bukti deduktif lengkap tertulis + lolos uji simbolik & numerik + kritikus ACCEPT | Ya |
| `NUMERICALLY-SUPPORTED` | Lolos uji numerik/simulasi luas, tetapi belum ada bukti | Tidak (hanya eksperimental dengan izin pengguna) |
| `CONJECTURE` | Diduga benar, bukti dan dukungan numerik belum memadai | Tidak |
| `REFUTED` | Ada kontra-contoh | Tidak; formula harus diganti |

Kelas A = mapan; B = terpublikasi tetapi sumber tunggal/baru; C = baru (belum terpublikasi). Modifikasi formula terpublikasi—mengganti distribusi, menambah parameter, mengubah penaksir—adalah kelas C untuk bagian yang diubah.

## 2. Hierarki bukti
Semakin tinggi kelas, semakin banyak lapis yang wajib.

| Lapis | A | B | C |
|---|---|---|---|
| L1 Kutipan sumber primer + turunan ulang | ✓ | ✓ | (sumber untuk lema yang dipakai) |
| L2 Verifikasi simbolik (CAS) | anjuran | ✓ | ✓ |
| L3 Verifikasi numerik/simulasi | ✓ | ✓ + replikasi angka di artikel bila ada | ✓ (lebih luas: grid parameter, ekor) |
| L4 Bukti deduktif tertulis | — | — | ✓ |
| L5 Kritikus independen (A2c) | — | ✓ | ✓ |
| L6 Bukti formal mesin (Lean/Isabelle) | — | — | opsional, untuk hasil kunci |

Bukti tertulis (L4) ditulis seperti di artikel: **Proposisi** (pernyataan presisi dengan asumsi) → **Bukti** (langkah bernomor, setiap langkah dengan pembenaran: definisi, lema, teorema bernama, aljabar) → ∎. Teorema yang dipakai (Fubini, konvergensi terdominasi, teorema limit pusat, metode delta, Slutsky) disebut namanya dan syaratnya diperiksa.

## 3. Verifikasi simbolik
Tujuannya memeriksa langkah aljabar/kalkulus secara mekanis.

**Python (SymPy)**
```python
import sympy as sp
x, mu = sp.symbols("x mu", real=True)
s = sp.symbols("sigma", positive=True)
f = sp.exp(-(x - mu)**2 / (2*s**2)) / (s*sp.sqrt(2*sp.pi))
assert sp.simplify(sp.integrate(f, (x, -sp.oo, sp.oo)) - 1) == 0
score = sp.diff(sp.log(f), mu)
assert sp.simplify(score - (x - mu)/s**2) == 0
```

**R (caracas, antarmuka SymPy; atau Ryacas)**
```r
library(caracas)
x <- symbol("x"); mu <- symbol("mu"); s <- symbol("s", positive = TRUE)
f <- exp(-(x - mu)^2 / (2 * s^2)) / (s * sqrt(2 * pi))
int(f, x, -Inf, Inf)              # harus 1 (caracas::int)
simplify(der(log(f), mu) - (x - mu) / s^2)   # harus 0
```

**Julia (Symbolics.jl)** — cocok untuk turunan dan penyederhanaan; untuk integral tak hingga gunakan SymPy lewat `SymPy.jl`.

Bila CAS tidak dapat menyederhanakan menjadi 0, uji kesetaraan pada banyak titik acak dengan presisi tinggi sebagai bukti pendukung (bukan bukti), lalu cari penyederhanaan manual.

## 4. Verifikasi numerik
Prinsip: bandingkan formula dengan **perhitungan independen** yang tidak memakai formula yang sama.

| Sifat yang diverifikasi | Cara |
|---|---|
| Densitas terintegrasi ke 1 | Kuadratur adaptif (`integrate`, `scipy.integrate.quad`, `QuadGK.jl`) di grid parameter, termasuk dekat batas ruang parameter |
| CDF = integral densitas | Kuadratur dari −∞ (atau batas bawah dukungan) ke x |
| Kuantil = invers CDF | `p(q(u)) = u` dan `q(p(x)) = x` di grid; termasuk u dekat 0 dan 1 |
| Momen analitik | Integrasi numerik `∫ x^k f(x) dx` |
| Gradien/Hessian analitik | Beda hingga terpusat (`numDeriv`, `scipy.optimize.approx_fprime`/beda manual, `FiniteDiff.jl`) atau diferensiasi otomatis (`ForwardDiff.jl`, JAX) |
| Kasus khusus | Parameter tertentu mereduksi ke distribusi/estimator mapan → bandingkan dengan implementasi mapan |
| Akurasi di ekor | Bandingkan dengan presisi tinggi (Rmpfr, mpmath, `BigFloat`) |
| Pembangkit acak | Uji KS/Anderson–Darling terhadap CDF + momen sampel vs analitik |

Gunakan grid parameter yang mencakup nilai tipikal **dan** ekstrem. Satu titik di tengah domain hampir tidak pernah cukup.

Toleransi: dasarkan pada akurasi yang dapat dicapai, bukan "supaya lulus". Galat relatif untuk fungsi halus ~1e-10–1e-12 dalam presisi ganda; untuk hasil kuadratur gunakan galat yang dilaporkan integrator.

## 5. Verifikasi algoritma
Untuk setiap algoritma, MVR memuat:

1. **Spesifikasi**: prasyarat masukan dan pascasyarat keluaran.
2. **Kebenaran**: invarian loop (benar di awal, terjaga, menghasilkan pascasyarat saat berhenti) atau bukti bahwa algoritma menghitung formula F-xx yang sudah terbukti.
3. **Terminasi**: fungsi varian yang menurun tegas dan terbatas bawah, atau batas iterasi maksimum + perilaku bila tercapai (galat/peringatan, bukan hasil diam-diam).
4. **Kompleksitas**: waktu dan memori dalam notasi O, terhadap n dan dimensi p.
5. **Stabilitas numerik**: analisis galat maju/mundur atau rujukan (Higham, *Accuracy and Stability of Numerical Algorithms*); nyatakan bila algoritma mundur-stabil.
6. **Konvergensi** (iteratif: Newton, EM, IRLS, optimisasi): syarat konvergensi, laju, dan kriteria berhenti yang tidak bergantung skala (gunakan galat relatif atau gabungan relatif-absolut).
7. **Uji**: masukan acak + kasus terburuk + perbandingan dengan algoritma rujukan yang sederhana tetapi jelas benar (*oracle*), mis. penjumlahan presisi tinggi untuk memeriksa algoritma varians satu-lintasan.

## 6. Verifikasi estimator dan metode inferensi
Sifat teoretis (tak bias, konsisten, normal asimtotik, galat baku) dibuktikan atau dikutip. Lalu diverifikasi dengan **studi simulasi** yang dirancang seperti eksperimen:

- **Tujuan**: sifat apa yang diuji (bias, RMSE, cakupan interval 95%, ukuran uji/tipe I, kuasa).
- **Mekanisme pembangkitan data**: model, nilai parameter, ukuran sampel (beberapa n untuk melihat perilaku asimtotik).
- **Estimand** dan **metode** yang dibandingkan.
- **Jumlah ulangan** R dipilih dari target galat baku Monte Carlo (MCSE): untuk cakupan p, MCSE = √(p(1−p)/R); R = 2000 memberi MCSE ≈ 0,005 untuk p = 0,95.
- **Kriteria lulus** dinyatakan sebelum menjalankan: mis. |bias| < 3·MCSE, cakupan ∈ [0,95 − 3·MCSE, 0,95 + 3·MCSE].
- Simulasi berat dijalankan sebagai skrip MVR (bukan di uji unit); versi kecil yang cepat masuk uji unit dengan seed tetap.

Rujukan desain: Morris, White & Crowther (2019), "Using simulation studies to evaluate statistical methods", *Statistics in Medicine* 38(11).

## 7. Verifikasi sampler dan metode Bayes
- **Kebenaran teoretis**: tunjukkan target invarian (*detailed balance* atau konstruksi Gibbs/HMC yang sah), ergodisitas/irreducibility.
- **Simulation-Based Calibration (SBC)**: ambil θ dari prior, data dari likelihood, jalankan sampler, hitung peringkat θ di antara draw posterior; peringkat harus seragam. Rujukan: Talts dkk. (2018), arXiv:1804.06788; paket `SBC` (R).
- **Kasus konjugat**: bandingkan posterior sampler dengan posterior analitik.
- **Diagnostik**: R̂, ESS, divergensi—sebagai pemeriksaan, bukan bukti kebenaran.
- **Posterior predictive check** untuk model aplikasi.

## 8. Pola kesalahan yang sering
- Parametrisasi tertukar: skala vs laju, varians vs simpangan baku, presisi vs varians.
- Konstanta normalisasi hilang atau dihitung di ruang biasa lalu dilog (overflow).
- Jacobian lupa saat transformasi variabel/parameter.
- Batas dukungan: densitas di luar dukungan harus 0 (log −∞), bukan NaN.
- Turunan terhadap parameter yang dibatasi (σ > 0) dievaluasi di skala yang salah.
- Ketergantungan yang diasumsikan independen.
- Galat baku memakai n alih-alih n − 1, atau mengabaikan desain survei (bobot, strata, klaster)—penting untuk data BPS.
- Rumus artikel yang mengandung salah cetak; selalu turunkan ulang.

## 9. Bukti formal (opsional)
Untuk hasil kelas C yang menjadi kontribusi utama (mis. dasar artikel), pertimbangkan memformalkan lema kunci di Lean 4 + Mathlib. Ini mahal; tawarkan kepada pengguna, jangan dijalankan otomatis.
