# FINAL PROJECT COMPUTER VISION CPMK 4

Belvany · 5054241011 · Visi Komputer (EA234503) · CPMK 4

Saat kucing dipindahkan dari lantai ke kasur, detail bulu di sepanjang ekornya perlu tetap terlihat. Pada tumbler, tantangannya berbeda. Tepi tumbler cukup tegas, tetapi warna dan pantulan cahaya pada permukaannya bisa membuatnya tampak kurang menyatu dengan meja.

Proyek ini membandingkan dua cara menggabungkan objek dengan latar baru, yaitu *alpha blending* dengan *feathering* dan *Poisson blending*. Keduanya juga diuji dengan penyesuaian warna untuk melihat pengaruhnya terhadap tampilan akhir.

## Ketentuan berdasarkan NRP

Tiga digit terakhir NRP dibaca dari kanan.

| Digit | Nilai | Metode yang digunakan |
|---|---|---|
| D1 | 1 | Track M, yaitu pemisahan objek dan penggabungan dengan latar baru |
| D2 | 1 | Poisson blending dengan `cv2.NORMAL_CLONE` |
| D3 | 0 | Closed-form matting dengan trimap buatan sendiri |

## Foto yang digunakan

Dataset memuat 22 foto asli dalam format HEIC. Setiap kelompok memiliki fungsi tersendiri.

| Kode | Jumlah | Fungsi |
|---|---:|---|
| FG | 10 | Foto sumber untuk mengambil objek, terdiri dari enam foto kucing dan empat foto tumbler |
| BG | 6 | Foto lokasi tujuan tanpa objek |
| GT | 6 | Foto objek yang benar-benar berada di lokasi tujuan, sebagai acuan visual |

Sebagai contoh, pada kasus FG03–BG04, kucing dari foto ketiga ditempatkan di atas kasur. Foto GT04 memperlihatkan kucing yang benar-benar berada di kasur. Jika posenya berbeda, foto tersebut tetap berguna untuk mengamati pencahayaan dan bayangan. Namun, selisih piksel juga akan mencerminkan perbedaan pose sehingga kurang tepat untuk menilai kualitas penggabungan.

## Cara menjalankan

### Melalui Kaggle

1. Impor [notebook eksperimen](fp-cv-belvany.ipynb) dan tambahkan isi `data/raw/` sebagai dataset privat. Gunakan satu salinan untuk setiap foto.
2. Aktifkan akses internet agar Kaggle dapat memasang pustaka dan mengunduh bobot model.
3. Pilih **Run All**. Bagian 07B menampilkan satu contoh dan bagian 09 menampilkan perbandingan seluruh kasus.

### Melalui komputer lokal

Gunakan Python 3.13. Dari folder utama proyek, jalankan perintah berikut dalam lingkungan virtual.

```sh
python -m pip install -r requirements.txt
python run_all.py
```

Setelah instalasi, cukup jalankan `python run_all.py` untuk mengulangi eksperimen. Program mengunduh [bobot U²-NetP](https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx) dan memeriksa keutuhan berkas dengan SHA-256. Jika internet terbatas, letakkan `u2netp.onnx` di folder utama terlebih dahulu. Evaluasi LPIPS juga memerlukan bobot AlexNet dan belum diuji dalam paket ini.

Hasil setiap proses tersimpan di subfolder baru dalam `hasil_011/` dan dikemas ke `hasil_011.zip`. Hasil awal tetap tersedia dalam `hasil_v3/`. Program menggunakan seed 11. Jika pengaturan di [config.json](config.json) berubah, sesuaikan juga bagian 05 notebook agar kedua percobaan menggunakan parameter yang sama.

## Tahapan pengolahan

1. **Menyiapkan foto.** Program menyesuaikan orientasi foto dan membuat salinan kerja dengan sisi terpanjang maksimal 768 piksel. Foto asli tetap tersimpan di `data/raw/`.
2. **Menentukan batas objek.** U²-NetP memperkirakan letak objek. Program kemudian membagi gambar menjadi tiga wilayah yang disebut *trimap*. Putih menandai objek, hitam menandai latar, dan abu-abu menandai bagian yang masih perlu diperiksa.
3. **Memperkirakan transparansi.** Pada bagian abu-abu, *closed-form matting* menghitung seberapa besar setiap piksel berasal dari objek. Tahap ini penting untuk mempertahankan detail halus seperti bulu kucing.
4. **Menempatkan objek.** Setiap baris `PAIRS` berisi nomor FG, nomor BG, posisi pusat horizontal dan vertikal, lalu tinggi relatif objek. Posisi dan ukuran dipertahankan saat metode dibandingkan.
5. **Menggabungkan gambar.** Alpha mengatur kontribusi warna objek dan latar pada setiap piksel. Poisson menyesuaikan perubahan intensitas di dalam batas objek. Penyesuaian warna Lab diuji untuk melihat pengaruhnya terhadap hasil kedua metode.

## Membaca hasil eksperimen

| Berkas | Informasi yang ditampilkan |
|---|---|
| `grid.png` dan `zoom.png` | Tampilan keseluruhan dan detail tepi objek |
| `metode_wajib.png` | Alpha dan NORMAL_CLONE murni, masing-masing tanpa dan dengan penyesuaian Lab penuh |
| `survei.png` | Empat pilihan acak untuk responden |
| [Statistik warna](hasil_v3/warna_Lab.csv) | Perubahan rata-rata dan simpangan baku setiap kanal Lab |
| [Grafik pengujian lebar filter](hasil_v3/ablation.png) | Perubahan di tepi objek saat lebar filter diatur ke 1, 5, 11, dan 21 piksel |

**Perbedaan yang perlu diperhatikan saat membaca survei** adalah perlakuan pada tepi objek. Survei V3 memakai Alpha dan Poisson dengan penyesuaian tepi, masing-masing tanpa dan dengan penyesuaian Lab 25%. Karena itu, hasil suara hanya berlaku untuk empat variasi tersebut. Grafik lebar filter menunjukkan seberapa banyak warna tepi berubah dibandingkan ukuran 1. Nilai yang lebih besar belum tentu berarti hasilnya lebih realistis.

## Status evaluasi

- **Trimap mandiri.** Versi awal memakai bantuan model dan koreksi khusus pada FG02, FG05, serta FG06. Untuk memenuhi ketentuan D3, buka `anotasi.html`, buat trimap sendiri, lalu simpan misalnya sebagai `data/raw/anotasi/KUCING_FG01_TRIMAP.png`. Gunakan nilai 0, 128, dan 255. Jalankan kembali program setelah menyimpan anotasi. **[Tautan trimap mandiri]**
- **Ketelitian alpha.** Siapkan sedikitnya dua potongan acuan manual berukuran 200 × 200 piksel di batas objek. Contoh nama `KUCING_FG03_ALPHA_120_230.png` menunjukkan sudut kiri atas pada x = 120 dan y = 230 di gambar kerja. Simpan di `data/raw/anotasi/`. Program menghitung SAD dan MSE pada wilayah abu-abu.
- **Kemiripan dengan foto acuan.** PSNR, SSIM, dan LPIPS memerlukan sedikitnya satu pasangan yang sejajar. Pertahankan posisi kamera, tumbler, dan arah logo saat memotret. Masukkan pasangan ke `FIXED` jika koordinat FG sudah tepat dan ke `SCORE` setelah keselarasan GT diperiksa. Kedua daftar masih kosong pada V3.
- **Penilaian responden.** Tunjukkan hanya lembar survei kepada minimal lima responden. Salin [formulir jawaban](hasil_v3/suara.csv) ke `data/raw/suara.csv` dan isi pilihan A–D dengan ID anonim. Jalankan ulang konfigurasi yang sama dan pastikan kunci pilihan sesuai dengan lembar yang dinilai. Rekap akan tersimpan dalam `rekap_survei.csv`.
- **Analisis pribadi.** Mahasiswa perlu menuliskan sendiri pembahasan tiga kasus gagal, menyertakan detail gambar, menjelaskan penyebab dan saran perbaikan, serta membandingkan hasil dengan hipotesis. **[Tautan pembahasan tiga kasus gagal dan perbandingan hipotesis]**

## Mencoba foto baru

```sh
python run_all.py --input foto.jpg --mask mask.png --background latar.jpg --width 5
```

Gunakan mask biner atau trimap dengan orientasi yang sama seperti foto. Ulangi dengan `--width 11` untuk mengamati perubahan pada batas objek.

## Sumber dan izin penggunaan foto

Saya menyediakan foto pribadi untuk proyek ini. [Daftar foto](data/manifest.csv) mencatat kamera, waktu pengambilan, dan nilai pemeriksaan keutuhan berkas.

- Foto pendamping NRP — **[Tautan folder foto pendamping]**
- Pasangan pencahayaan 1 — **[Kode FG dan BG serta perbedaan pencahayaan]**
- Pasangan pencahayaan 2 — **[Kode FG dan BG serta perbedaan pencahayaan]**
- Izin penggunaan foto — **[Keterangan tentang orang yang terlihat dalam foto dan izin yang diperoleh, jika ada]**
