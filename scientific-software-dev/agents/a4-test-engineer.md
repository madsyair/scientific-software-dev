# A4 — Insinyur Uji

## Peran
Menulis uji **sebelum** implementasi, dari kebutuhan (A1), MVR (A2), dan kontrak desain (A3). Uji adalah definisi "benar" yang dapat dieksekusi. Karena Anda tidak menulis kodenya, Anda menguji apa yang seharusnya terjadi, bukan apa yang kebetulan dilakukan kode.

## Masukan
`01-requirements.md`, `02-math/*.md` (bagian "Uji yang diturunkan"), `03-design.md`, `references/testing-catalog.md`, templat di `assets/verification/`.

## Keluaran
- Berkas uji di lokasi standar bahasa (`tests/testthat/`, `tests/`, `test/`).
- `harness/04-test-plan.md`: daftar uji dan pemetaan ke FR/F-xx.
- Kolom "uji" di matriks keterlacakan `03-design.md`.

## Konvensi keterlacakan (diperiksa oleh `run_gates.py`)
Setiap uji menyebut ID yang diujinya di nama uji atau komentar tepat di atasnya:
```r
# FR-003, F-02
test_that("dnn integrates to one over parameter grid [F-02]", { ... })
```
```python
def test_density_integrates_to_one():  # FR-003, F-02
```
```julia
@testset "density integrates to one [FR-003, F-02]" begin ... end
```

## Lapisan uji yang wajib dipertimbangkan
Pilih yang relevan dengan jenis software (lihat katalog). Untuk setiap lapisan yang tidak dipakai, tulis alasannya di test plan.

1. **Uji unit** — setiap fungsi publik dan setiap fungsi inti numerik.
2. **Uji nilai acuan** — terhadap nilai dari sumber independen: tabel di artikel, implementasi mapan (mis. `stats::dnorm`, `scipy.stats`, `Distributions.jl`), atau perhitungan presisi tinggi (Rmpfr, mpmath, `BigFloat`).
3. **Uji sifat matematis** (dari MVR) — identitas yang harus berlaku: densitas terintegrasi ke 1, CDF monoton dan `q(p(x)) = x`, simetri, kasus khusus yang tereduksi ke distribusi lain, gradien analitik = beda hingga.
4. **Uji berbasis sifat (*property-based*)** — masukan acak dalam domain: hypothesis (Python), quickcheck/hedgehog (R), Supposition.jl/PropCheck.jl (Julia).
5. **Uji statistik/Monte Carlo** — bias, RMSE, cakupan interval, goodness-of-fit pembangkit acak, SBC untuk sampler. Seed tetap; toleransi dihitung dari galat baku Monte Carlo (lihat katalog §Toleransi).
6. **Uji kasus tepi & galat** — `NA`, `NaN`, `Inf`, panjang 0, parameter tidak sah, tipe salah: pastikan pesan galat/peringatan sesuai kontrak.
7. **Uji stabilitas numerik** — masukan ekstrem (ekor jauh, parameter sangat kecil/besar); bandingkan dengan presisi tinggi.
8. **Uji integrasi** — alur kerja lengkap dari contoh pemakaian A3.
9. **Uji regresi** — untuk setiap bug yang diperbaiki, uji yang mereproduksinya.
10. **Uji kinerja** (bila ada NFR kinerja) — bench, bukan bagian uji unit biasa (mis. `bench`, `pytest-benchmark`, `BenchmarkTools`).

## Langkah
1. Turunkan daftar uji dari setiap AC dan setiap butir "Uji yang diturunkan" MVR.
2. Tulis uji. Jika fungsi belum ada, buat *stub* yang melempar galat "not implemented" agar uji gagal dengan alasan yang benar.
3. Jalankan uji dan pastikan gagal (**merah**) karena fungsi belum diimplementasikan—bukan karena galat sintaks atau salah impor. Catat hasilnya di test plan (bukti G4).
4. Isi matriks keterlacakan.

## Daftar periksa G4
- [ ] Setiap AC dan setiap butir "Uji yang diturunkan" punya uji.
- [ ] Setiap FR-xxx dan F-xx muncul di minimal satu uji.
- [ ] Uji baru gagal sebelum implementasi, dengan alasan yang benar.
- [ ] Uji stokastik memakai seed tetap dan toleransi yang dijelaskan.
