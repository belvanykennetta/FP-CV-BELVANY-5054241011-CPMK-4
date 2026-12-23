# Deklarasi Penggunaan AI

## 1. Penggunaan AI

Dalam pengerjaan proyek ini, saya menggunakan ChatGPT dan Codex dari OpenAI sebagai alat bantu dalam memahami konsep, mengembangkan implementasi, menelusuri permasalahan teknis, serta menyusun dokumentasi eksperimen Image Matting and Compositing.

Penggunaan AI diarahkan pada pengembangan pipeline pemisahan objek, penerapan metode compositing, dan penyusunan mekanisme evaluasi kuantitatif maupun subjektif.

## 2. Ruang Lingkup Penggunaan AI

| Komponen | Bentuk Bantuan AI |
|---|---|
| Pemahaman metode | Membantu meninjau konsep Closed-Form Matting, Alpha Blending, Poisson Blending, dan harmonisasi warna Lab. |
| Implementasi program | Membantu menyusun dan menyempurnakan kode pengolahan citra, mulai dari pembacaan dataset hingga compositing. |
| Eksperimen | Membantu mengimplementasikan variasi parameter dan mekanisme perbandingan antarmetode. |
| Evaluasi | Membantu menyusun perhitungan metrik SAD, MSE, PSNR, SSIM, LPIPS, serta pengolahan hasil survei. |
| Debugging | Membantu mengidentifikasi penyebab kesalahan program dan alternatif penyelesaiannya. |
| Dokumentasi | Membantu menyusun struktur dokumentasi, visualisasi hasil, dan materi presentasi. |

Implementasi yang memperoleh bantuan AI mencakup `run_all.py`, notebook eksperimen, konfigurasi program, serta dokumentasi pendukung.

## 3. Kontribusi dan Pengambilan Keputusan Pribadi

Dalam pelaksanaan proyek ini, saya bertanggung jawab atas beberapa tahapan berikut.

- Pengambilan dan pengelompokan dataset secara mandiri.
- Penentuan variasi objek, latar belakang, sudut pengambilan gambar, dan kondisi pencahayaan.
- Pembuatan sepuluh trimap manual serta dua anotasi alpha sebagai acuan evaluasi.
- Pelaksanaan eksperimen melalui Kaggle Notebook.
- Pemeriksaan kualitas hasil matting dan compositing secara visual.
- Penentuan kebutuhan perbaikan berdasarkan hasil eksperimen.
- Penyusunan dan pelaksanaan survei penilaian subjektif.
- Pemeriksaan kesesuaian hasil pengolahan data dengan tujuan eksperimen.

## 4. Validasi dan Penyempurnaan Implementasi

### Pemilihan Trimap Manual

Pada tahap awal, segmentasi otomatis menggunakan U²-NetP digunakan untuk memperoleh estimasi awal objek. Setelah meninjau kembali ketentuan eksperimen berdasarkan NRP, saya memutuskan menggunakan trimap manual sebagai masukan utama Closed-Form Matting.

Pembuatan trimap dilakukan dengan menentukan wilayah foreground, background, dan unknown secara manual. Penentuan wilayah unknown disesuaikan dengan karakteristik batas setiap objek, khususnya pada bagian bulu kucing dan tepian tumbler.

### Perbaikan Visualisasi Eksperimen

Berdasarkan pemeriksaan hasil awal, saya menemukan bahwa penyajian hasil compositing secara terpisah menyulitkan proses perbandingan visual.

Saya kemudian menentukan format visualisasi berupa grid 2 × 2 dengan empat alternatif hasil yang ditampilkan secara berdampingan. Identitas metode disembunyikan dan urutan pilihan diacak untuk mengurangi potensi bias dalam penilaian responden.

### Penanganan Kesalahan Implementasi

Pada tahap pengujian, saya menemukan konflik penggunaan kelas `Image` antara pustaka Pillow dan `IPython.display` yang menyebabkan kegagalan pembacaan citra.

Setelah menelusuri pesan kesalahan dan meninjau penggunaan kedua pustaka tersebut dengan bantuan AI, implementasi diperbaiki melalui penggunaan alias yang berbeda. Perbaikan kemudian diverifikasi dengan menjalankan kembali fungsi demo.

### Pengelolaan Data Survei

Untuk mendukung reproduktibilitas eksperimen, saya memilih menggunakan berkas CSV sebagai sumber data survei melalui Kaggle Input. Pendekatan ini memisahkan data responden dari kode program serta memungkinkan pemeriksaan kesesuaian antara pilihan responden dan metode compositing yang digunakan.

## 5. Pernyataan Tanggung Jawab

Seluruh citra utama, trimap manual, dan anotasi alpha merupakan hasil pekerjaan pribadi. Data penilaian subjektif diperoleh melalui survei terhadap enam responden.

Saya bertanggung jawab atas pemahaman metode, pemeriksaan implementasi, keaslian dataset, interpretasi hasil, serta keseluruhan isi proyek yang disampaikan.

Penggunaan AI dalam proyek ini dilakukan secara transparan sebagai bagian dari proses pembelajaran, pengembangan program, dan penyelesaian permasalahan teknis.
