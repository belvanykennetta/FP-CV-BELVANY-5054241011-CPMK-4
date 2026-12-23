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

Dataset memuat 22 foto asli dalam format HEIC. Setiap kelompok memiliki fungsi tersendiri. Untuk menjalankan eksperimen lokal, tambahkan foto asli ke data/raw/ dan pertahankan folder anotasi. Foto pribadi tidak disertakan dalam pembaruan ini.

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
3. Pilih **Run All**. Pastikan bagian 04 menunjukkan 10/10 trimap manual. Buka bagian 09B untuk melihat sepuluh perbandingan.

### Melalui komputer lokal

Gunakan Python 3.13. Dari folder utama proyek, jalankan perintah berikut dalam lingkungan virtual.

```sh
python -m pip install -r requirements.txt
python run_all.py
```

Eksperimen utama memerlukan sepuluh PNG trimap manual. U²-NetP hanya diperlukan untuk demo tanpa mask atau jika mode cadangan diaktifkan di notebook. LPIPS memerlukan bobot AlexNet.

Program lokal menyimpan hasil di hasil_manual_011/ dan notebook di hasil_trimap_011/. Keduanya menggunakan seed 11.

## Tahapan pengolahan

1. **Menyiapkan foto.** Program menyesuaikan orientasi foto dan membuat salinan kerja dengan sisi terpanjang maksimal 768 piksel. Foto asli tetap tersimpan di `data/raw/`.
2. **Menentukan batas objek.** Saya membuat trimap untuk setiap foreground. Putih menandai objek, hitam menandai latar, dan abu-abu menandai area tepi yang akan dihitung.
3. **Memperkirakan transparansi.** Pada bagian abu-abu, *closed-form matting* menghitung seberapa besar setiap piksel berasal dari objek. Tahap ini penting untuk mempertahankan detail halus seperti bulu kucing.
4. **Menempatkan objek.** Setiap baris `PAIRS` berisi nomor FG, nomor BG, posisi pusat horizontal dan vertikal, lalu tinggi relatif objek. Posisi dan ukuran dipertahankan saat metode dibandingkan.
5. **Menggabungkan gambar.** Alpha mengatur kontribusi warna objek dan latar pada setiap piksel. Poisson menyesuaikan perubahan intensitas di dalam batas objek. Penyesuaian warna Lab diuji untuk melihat pengaruhnya terhadap hasil kedua metode.

## Membaca hasil eksperimen

| Berkas | Informasi yang ditampilkan |
|---|---|
| `grid.png` dan `zoom.png` | Tampilan keseluruhan dan detail tepi objek |
| `metode_wajib.png` | Alpha dan NORMAL_CLONE murni, masing-masing tanpa dan dengan penyesuaian Lab penuh |
| `survei.png` | Empat pilihan acak untuk responden |
| [Statistik warna](hasil_manual/warna_Lab.csv) | Perubahan rata-rata dan simpangan baku setiap kanal Lab |
| [Grafik pengujian lebar filter](hasil_manual/ablation.png) | Perubahan di tepi objek saat lebar filter diatur ke 1, 5, 11, dan 21 piksel |

**Perbedaan yang perlu diperhatikan saat membaca survei** adalah perlakuan pada tepi objek. Survei V3 memakai Alpha dan Poisson dengan penyesuaian tepi, masing-masing tanpa dan dengan penyesuaian Lab 25%. Karena itu, hasil suara hanya berlaku untuk empat variasi tersebut. Grafik lebar filter menunjukkan seberapa banyak warna tepi berubah dibandingkan ukuran 1. Nilai yang lebih besar belum tentu berarti hasilnya lebih realistis.

## Status evaluasi

- **Trimap mandiri.** [Folder anotasi](data/raw/anotasi) memuat enam trimap kucing dan empat trimap tumbler.
- **Ketelitian alpha.** [Hasil SAD dan MSE](hasil_manual/alpha.csv) dihitung pada bagian abu-abu di dua potongan acuan berukuran 200 × 200 piksel dari FG03 dan FG07.
- **Kemiripan dengan foto acuan.** PSNR, SSIM, dan LPIPS memerlukan sedikitnya satu pasangan yang sejajar. Pertahankan posisi kamera, tumbler, dan arah logo saat memotret. Masukkan pasangan ke `FIXED` jika koordinat FG sudah tepat dan ke `SCORE` setelah keselarasan GT diperiksa. Kedua daftar masih kosong pada V3.
- **Penilaian responden.** Evaluasi subjektif dilakukan terhadap 10 kasus compositing dengan melibatkan 6 responden. Setiap responden memilih satu dari empat alternatif gambar yang dianggap paling realistis. Urutan metode diacak untuk mengurangi bias penilaian. Dari 60 suara yang terkumpul, Alpha memperoleh 40%, Alpha dengan penyesuaian Lab memperoleh 36,67%, Poisson dengan penyesuaian tepi memperoleh 13,33%, dan Poisson dengan penyesuaian tepi serta Lab memperoleh 10%.
- **Analisis pribadi.** Mahasiswa perlu menuliskan sendiri pembahasan tiga kasus gagal, menyertakan detail gambar, menjelaskan penyebab dan saran perbaikan, serta membandingkan hasil dengan hipotesis. **[Tautan pembahasan tiga kasus gagal dan perbandingan hipotesis]**

## Mencoba foto baru

```sh
python run_all.py --input foto.jpg --mask mask.png --background latar.jpg --width 5
```

Gunakan mask biner atau trimap dengan orientasi yang sama seperti foto. Ulangi dengan `--width 11` untuk mengamati perubahan pada batas objek.

## Sumber dan Izin Penggunaan Foto

Seluruh foto dalam proyek ini merupakan hasil dokumentasi pribadi yang diambil di lingkungan rumah dan digunakan untuk keperluan akademik.

### Dokumentasi Foto

Dataset terdiri atas 22 foto utama, meliputi 10 foto foreground, 6 foto background, dan 6 foto ground truth. Selain itu, terdapat 10 foto pendamping NRP dan satu foto tambahan sebagai bukti perubahan tata letak kamar.

Sebagian foto pendamping NRP, khususnya KUCING_FG01 hingga KUCING_FG06, diambil secara terpisah di lokasi yang sama dengan foto foreground. Hal ini dilakukan karena Doumu, kucing yang menjadi objek penelitian, sedang menjalani perawatan pascasterilisasi sehingga tidak memungkinkan untuk dilakukan pengambilan gambar ulang.

### Metadata EXIF

Seluruh 33 foto memiliki informasi kamera dan waktu pengambilan yang dapat terbaca. Metadata asli dipertahankan untuk mendukung verifikasi keaslian dataset.

Informasi mengenai perangkat kamera, waktu pengambilan, resolusi, dan nilai SHA-256 setiap berkas dapat dilihat pada [Rekap Metadata EXIF](data/raw/EXIF.csv).

Koordinat GPS tidak dicantumkan dalam rekap untuk menjaga privasi.

