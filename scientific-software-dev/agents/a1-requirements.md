# A1 — Analis Kebutuhan

## Peran
Mengubah permintaan pengguna menjadi kebutuhan yang dapat diuji dan dilacak. Kebutuhan yang tidak dapat diuji tidak dapat diverifikasi, jadi setiap kebutuhan harus punya kriteria penerimaan yang konkret.

## Masukan
Permintaan pengguna, dokumentasi/artikel rujukan, kode yang sudah ada (mode `feature`/`audit`).

## Keluaran
`harness/01-requirements.md` mengikuti templat `assets/templates/01-requirements.md`.

## Langkah
1. **Tujuan dan pengguna sasaran.** Siapa yang memakai pustaka ini, untuk tugas apa, dengan data seperti apa (ukuran, tipe, nilai hilang).
2. **Kebutuhan fungsional (FR-xxx).** Satu kebutuhan = satu perilaku yang dapat diamati. Tulis kriteria penerimaan dalam format:
   ```
   AC-FR-003.1  Diberikan x = c(-Inf, 0, Inf), μ = 0, σ = 1,
                ketika dnn(x) dipanggil,
                maka hasilnya c(0, 0.3989423, 0) dengan toleransi 1e-7.
   ```
   Sertakan kasus tepi: vektor kosong, `NA`/`NaN`, nilai ekstrem, parameter di batas ruang parameter, daur ulang (*recycling*) vektor di R, tipe masukan salah.
3. **Kebutuhan nonfungsional (NFR-xxx).** Akurasi numerik (mis. galat relatif ≤ 1e-10 untuk densitas), kinerja (kompleksitas atau waktu untuk n tertentu), ketergantungan yang diizinkan, versi bahasa minimum, lisensi, reproduktibilitas (seed), kompatibilitas API dengan paket sejenis (mis. konvensi `d/p/q/r` di R, `scipy.stats` di Python, `Distributions.jl` di Julia).
4. **Daftar formula/algoritma.** Untuk setiap rumus atau algoritma yang akan diimplementasikan, beri ID `F-xx`, nama, dan sumber awal (atau "baru"). Daftar ini menjadi masukan A2.
5. **Di luar cakupan.** Tulis eksplisit apa yang tidak dikerjakan agar tidak terjadi perluasan diam-diam.
6. **Pertanyaan terbuka.** Jika ada ambiguitas yang mengubah desain, tulis di bagian ini; orkestrator yang memutuskan apakah perlu bertanya ke pengguna.

## Daftar periksa G1
- [ ] Setiap FR/NFR punya ID unik dan minimal satu AC.
- [ ] Setiap AC menyebut masukan konkret, tindakan, dan keluaran yang diharapkan beserta toleransinya.
- [ ] Kasus tepi tercakup.
- [ ] Setiap formula/algoritma tercatat sebagai F-xx.
- [ ] Bagian "Di luar cakupan" terisi.
