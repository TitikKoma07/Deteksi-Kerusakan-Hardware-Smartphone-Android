# Deteksi Kerusakan Hardware Smartphone Android — Sistem Pakar Diagnosis Awal Hardware Smartphone

Aplikasi Streamlit untuk diagnosis awal kerusakan hardware smartphone Android menggunakan **Forward Chaining** dan **Certainty Factor (CF)**. Basis pengetahuan disusun melalui studi literatur dan sumber data terbuka.

## Fitur versi 2.0

- Konsultasi gejala dengan tingkat keyakinan pengguna.
- Kandidat kerusakan, gejala pendukung, rincian aturan, dan perhitungan CF.
- Peringatan keselamatan untuk dugaan paparan cairan dan kondisi baterai/panas.
- Basis pengetahuan dengan kode gejala, kategori kerusakan, bobot prototipe, dan sumber.
- Halaman Dataset & Sumber yang memuat 5 sumber referensi serta ringkasan kategori MobiFix.
- Grafik ringkasan kategori kerusakan dari Open Repair Alliance.
- Ekspor hasil diagnosis dan riwayat ke CSV.
- Pencarian gejala dan kategori kerusakan.
- Penjelasan metode pengembangan, metode inferensi, proses pengolahan data, dan batasan sistem.

## Sumber referensi

1. Fitriyani, M., Rohayani, H., & Santoso, H. (2024). *Sistem Pakar Mendiagnosa Kerusakan Smartphone Android Menggunakan Metode Certainty Factor*. Jurnal Rekayasa Sistem Informasi dan Teknologi, 1(3), 137–149. https://doi.org/10.59407/jrsit.v1i3.484
2. Nengsih, Y. G., & Putra, N. (2020). *Sistem Pakar Menggunakan Forward Chaining dan Certainty Factor untuk Diagnosa Kerusakan Smartphone*. JURSIMA, 8(2), 61–69. https://doi.org/10.47024/js.v8i2.205
3. Agustina, S., Rohayani, H., Marthiawati, N., & Kurniawansyah, K. (2022). *Rancang Bangun Sistem Pakar untuk Mendiagnosa Kerusakan Handphone Android dengan Metode Forward Chaining*. Journal of Informatics Management and Information Technology, 3(3). https://doi.org/10.47065/jimat.v3i3.242
4. Rusdianto, H., Destriana, R., & Firmansyah, R. D. (2023). *Rancangan Sistem Pakar Diagnosa Kerusakan pada Smartphone Android Menggunakan Metode Forward Chaining*. Jurnal Dinamika UMT, 8(2). https://doi.org/10.31000/dinamika.v8i2.10789
5. Open Repair Alliance. (n.d.). *Insights: Mobiles and faults / MobiFix data*. https://openrepair.org/open-data/insights/mobiles/

## Catatan penting tentang dataset dan bobot

- Sumber S1–S4 merupakan penelitian ilmiah yang digunakan sebagai landasan penyusunan gejala, kategori, relasi gejala-kerusakan, dan metode.
- S5 (MobiFix/Open Repair Alliance) merupakan data sekunder dari catatan perbaikan komunitas. Sumber ini digunakan untuk konteks kategori dan statistik fault, bukan sebagai bobot CF.
- Pemetaan kode G/K pada aplikasi merupakan sintesis/penyeragaman dari beberapa sumber, bukan salinan mentah dari satu dataset.
- Bobot CF dalam versi ini adalah **bobot operasional prototipe yang diadaptasi untuk demonstrasi**. Bobot tersebut bukan nilai pakar yang tervalidasi dan tidak boleh dilaporkan sebagai hasil wawancara teknisi.
- Skor CF bukan probabilitas kerusakan atau klaim akurasi. Akurasi hanya dapat dihitung setelah tersedia kasus uji dengan diagnosis rujukan dari teknisi/pakar.

## Mengunduh data MobiFix

1. Buka https://openrepair.org/open-data/insights/mobiles/
2. Pilih tautan Download the MobiFix data.
3. Buka repositori https://github.com/openrepair/data/tree/master/quests/mobiles
4. Unduh file data yang tersedia dan baca dokumentasi/skemanya.
5. Jangan memperlakukan label fault MobiFix sebagai pasangan gejala–kerusakan atau bobot CF tanpa pemetaan dan validasi tambahan.

## Metode pengembangan dan inferensi

- **Pengembangan perangkat lunak:** pendekatan Prototyping (analisis kebutuhan → rancangan → implementasi → pengujian/perbaikan).
- **Forward Chaining:** fakta gejala yang dipilih pengguna dicocokkan dengan bagian IF pada aturan. Pada versi ini aturan kandidat menggunakan pola OR (satu atau lebih gejala terkait dapat mengaktifkan kandidat).
- **Certainty Factor:** CF evidence = CF rule × CF user; beberapa evidence positif digabungkan menggunakan CFcombine = CF1 + CF2 × (1 − CF1).

## Menjalankan di Windows / VS Code

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Struktur project

- `app.py` — aplikasi Streamlit, basis pengetahuan, mesin inferensi, halaman sumber dan metode.
- `requirements.txt` — dependensi.
- `.streamlit/config.toml` — konfigurasi tema.

## Batasan

Aplikasi ini merupakan prototipe akademik untuk diagnosis awal. Gejala dapat tumpang tindih, pemetaan antar sumber merupakan sintesis, bobot belum divalidasi teknisi, data MobiFix tidak menyediakan bobot CF, dan sistem belum memiliki ground truth untuk menghitung akurasi. Pemeriksaan fisik oleh teknisi tetap diperlukan.
