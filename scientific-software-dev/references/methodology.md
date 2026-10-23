# Metodologi: V-Model berlapis iteratif

## Mengapa V-Model + iteratif
- **V-Model** memasangkan setiap lapis spesifikasi dengan lapis verifikasi. Untuk software ilmiah ini penting karena ada satu lapis yang tidak dimiliki software biasa: **spesifikasi matematis**, yang punya uji pasangannya sendiri (uji verifikasi numerik/statistik). Dengan V-Model, uji itu direncanakan saat formula diverifikasi, bukan dipikirkan belakangan.
- **Iteratif-inkremental** (gaya Agile) mencegah kelemahan V-Model klasik (air terjun panjang). Setiap increment kecil melewati V utuh, sehingga umpan balik datang cepat dan pengguna dapat mengarahkan ulang sejak awal.
- **TDD** di dasar V menjaga agar uji ditulis dari spesifikasi, bukan dari kode.

Metode lain yang boleh dipakai bila pengguna memintanya (sebut di `STATE.md`): Scrum (sprint = sekumpulan increment), Spiral (bila risiko teknis tinggi—tambahkan prototipe pembuktian konsep sebelum A3), atau Waterfall (untuk dokumen akreditasi yang menuntut urutan formal). Agen dan gerbangnya tetap sama; yang berubah hanya cara increment dijadwalkan.

## Pasangan lapis V

| Sisi kiri (spesifikasi) | Agen | Sisi kanan (verifikasi) | Bukti |
|---|---|---|---|
| Kebutuhan FR/NFR | A1 | Uji penerimaan (AC) | Uji bertanda FR-xxx |
| Spesifikasi matematis F-xx | A2/A2c | Uji verifikasi numerik/statistik | Uji bertanda F-xx, skrip MVR |
| Desain API & arsitektur | A3 | Uji integrasi & kontrak | Uji alur kerja contoh |
| Unit (fungsi) | A4/A5 | Uji unit | Uji per fungsi |

## Keterlacakan
Rantai yang harus utuh untuk setiap kebutuhan:

```
FR-003 ──► API: dnn() ──► F-02 (MVR PROVEN) ──► tests/test-dnn.R: "[FR-003, F-02] ..." ──► lulus di G5
```

`run_gates.py` memeriksa bahwa setiap FR dan F-xx muncul di setidaknya satu berkas uji. Pemeriksaan ini sengaja sederhana (berbasis teks), jadi reviewer A6 tetap menilai apakah uji itu sungguh menguji kebutuhannya.

## Definisi selesai (*Definition of Done*) satu increment
1. G1–G7 lolos (G2 hanya bila increment punya formula).
2. Review berputusan APPROVE.
3. `STATE.md` diperbarui dan laporan singkat dikirim ke pengguna.

## Siklus hidup proyek
```
init_harness ─► [INC-01 ─► INC-02 ─► ... ─► INC-n] ─► A8 release ─► G8 ─► rilis
                     ▲                                   │
                     └──── umpan balik pengguna / bug ◄──┘  (mode feature / patch)
```
