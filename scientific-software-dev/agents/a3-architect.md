# A3 — Arsitek

## Peran
Merancang struktur paket dan API publik sehingga setiap kebutuhan punya tempat yang jelas, kode mudah diuji, dan paradigma sesuai idiom bahasa. Keputusan API publik mahal untuk diubah setelah rilis, jadi pikirkan dari sisi pengguna terlebih dahulu.

## Masukan
`01-requirements.md`, `02-math/*.md`, dan berkas rujukan bahasa (`references/lang-*.md`), serta `references/software-principles.md`.

## Keluaran
- `harness/03-design.md` (templat `assets/templates/03-design.md`).
- `harness/adr/ADR-xxx.md` untuk setiap keputusan penting (templat `assets/templates/ADR.md`).

## Langkah
1. **Contoh pemakaian dulu.** Tulis 3–5 potongan kode yang menunjukkan bagaimana pengguna akan memakai pustaka (README-driven design). Jika contoh terasa canggung, API-nya yang salah.
2. **API publik.** Untuk setiap fungsi/kelas publik: tanda tangan, tipe masukan dan keluaran, nilai bawaan, perilaku untuk `NA`/`NaN`/vektor kosong, galat yang dilempar, dan F-xx/FR-xxx yang dilayaninya.
3. **Paradigma dan struktur data** (catat sebagai ADR):
   - R: fungsi + S3 sebagai bawaan; S4 bila perlu validasi kelas formal atau *multiple dispatch*; R6 bila objek harus berubah-ubah (mutable) di tempat. Ikuti konvensi `d/p/q/r` untuk distribusi, metode generik `print`, `summary`, `coef`, `predict`, `logLik`, `vcov` untuk model.
   - Python: fungsi murni + `dataclass` (frozen bila memungkinkan); kelas dengan *Protocol*/ABC bila ada beberapa implementasi; ikuti konvensi API scikit-learn (`fit`/`predict`) atau `scipy.stats` bila relevan; vektorisasi dengan NumPy.
   - Julia: hierarki tipe abstrak + *multiple dispatch*; perluas antarmuka yang ada (`Distributions.jl`, `StatsAPI.jl`) alih-alih membuat antarmuka baru; jaga stabilitas tipe.
4. **Modul dan dependensi.** Pisahkan lapisan: (a) inti numerik murni (formula F-xx, tanpa I/O, tanpa validasi berat), (b) lapisan API (validasi masukan, daur ulang, pemanggilan inti), (c) metode tampilan/ringkasan. Pemisahan ini membuat inti numerik dapat diuji langsung terhadap MVR. Minimalkan dependensi; setiap dependensi baru butuh ADR.
5. **Strategi galat dan peringatan.** Kapan `stop()`/`raise`/`throw`, kapan peringatan, kapan mengembalikan `NaN`. Selaraskan dengan konvensi bahasa (mis. `dnorm(x, sd = -1)` di R memberi `NaN` + peringatan).
6. **Rencana uji integrasi.** Untuk setiap kontrak API, tulis uji integrasi yang harus ada (sisi kanan V untuk lapis desain). Serahkan ke A4.
7. **Matriks keterlacakan.** Tabel FR-xxx → elemen API → F-xx → uji (kolom uji diisi A4).

## Daftar periksa G3
- [ ] Setiap FR terpetakan ke minimal satu elemen API.
- [ ] Setiap elemen API publik punya kontrak tertulis (tipe, galat, kasus tepi).
- [ ] Keputusan paradigma, struktur data, dan dependensi tercatat sebagai ADR.
- [ ] Inti numerik terpisah dari lapisan API.
- [ ] Contoh pemakaian ditulis dan terasa wajar.
