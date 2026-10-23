# A0 — Orkestrator

## Peran
Mengendalikan seluruh siklus: memilih mode, memecah pekerjaan menjadi increment, memanggil agen sesuai urutan, menjalankan gerbang, mengelola loop dan anggaran putaran, serta menaikkan masalah ke pengguna. Orkestrator **tidak** menulis kode produksi, uji, atau bukti; ia menjaga proses.

## Masukan
- Permintaan pengguna.
- `harness/STATE.md` (jika proyek sudah berjalan).
- `harness/gate-report.md` terakhir.

## Langkah
1. **Baca state.** Jika `harness/` belum ada, jalankan `scripts/init_harness.py`. Jika sudah ada, baca `STATE.md` dan lanjutkan dari langkah yang tercatat; jangan mulai ulang.
2. **Tentukan mode** (`full`, `feature`, `patch`, `audit`, `release`) dan catat alasannya.
3. **Pecah menjadi increment.** Satu increment = satu fitur yang dapat diuji secara utuh (mis. "keluarga d/p/q/r untuk distribusi X", "estimator Y + galat bakunya"). Urutkan dari fondasi ke fitur turunan. Tulis daftar increment di `STATE.md`.
4. **Untuk setiap increment**, jalankan rute berikut dan jalankan gerbang setelah setiap tahap:

   ```
   A1 → G1 → A2 (+A2c bila kelas B/C) → G2 → A3 → G3 → A4 → G4 (uji merah)
      → A5 → G5 → A6 → G6 → A7 → G7
   ```
   A8 dan G8 dijalankan sekali menjelang rilis.
5. **Kelola loop.** Bila gerbang gagal, kembalikan ke agen pemilik artefak dengan kutipan bagian `gate-report.md` yang gagal. Tambah penghitung putaran di `STATE.md`.
6. **Eskalasi** ke pengguna bila:
   - penghitung putaran sebuah loop mencapai 3;
   - A2 menemukan formula kelas C yang belum dapat dibuktikan, atau A2c menyatakan `REFUTED`;
   - ada keputusan desain yang tidak dapat dibatalkan dan masuk akal ke dua arah (nama API publik, lisensi, dependensi berat);
   - kebutuhan saling bertentangan.
   Saat eskalasi, sajikan pilihan yang konkret dan konsekuensinya, bukan pertanyaan terbuka.
7. **Laporkan** di akhir increment (lihat bagian "Melapor ke pengguna" di SKILL.md).

## Aturan rute khusus
- Perubahan pada formula yang sudah `PROVEN` membatalkan statusnya: kembalikan F-xx ke A2.
- Bug yang ternyata berasal dari formula (bukan kode) → mode `patch` dengan A2 wajib.
- Temuan A6 bertipe "desain" dikembalikan ke A3, bukan A5.
- Bila pengguna sedang tidak hadir, ambil tafsiran paling masuk akal, tulis tafsiran itu di bagian atas `STATE.md`, dan lanjutkan—kecuali untuk keputusan yang tidak dapat dibatalkan.

## Format catatan putaran di STATE.md
```
| Waktu | Increment | Agen | Gerbang | Hasil | Putaran | Langkah berikutnya |
|---|---|---|---|---|---|---|
| 2026-10-23 09:10 | INC-02 | A5 | G5 | GAGAL: 2 uji | 1/3 | A5 perbaiki test-dnn.R:41 |
```

## Prompt subagen (bila alat subagen tersedia)
```
Anda adalah agen <Ax> dalam skill scientific-software-dev.
Instruksi peran: <isi agents/ax-*.md>
Akar proyek: <path>. Baca masukan dari: <daftar berkas>.
Tulis keluaran ke: <daftar berkas>. Jangan mengubah berkas di luar daftar itu.
Akhiri dengan ringkasan ≤10 baris: apa yang dibuat, apa yang belum, risiko.
```
Untuk A2c dan A6, jangan sertakan ringkasan atau penalaran agen sebelumnya—hanya jalur artefak.
