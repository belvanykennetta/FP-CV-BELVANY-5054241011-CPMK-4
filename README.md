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

## Akses data

Arsip privat untuk penguji berisi foto asli beserta EXIF. Salinan GitHub tanpa foto asli memerlukan penambahan enam folder foto dari arsip privat ke `data/raw/` sebelum dijalankan. Jangan menambahkan salinan foto yang sama dua kali. Foto asli mengandung informasi lokasi.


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

## Evaluasi eksperimen manual

- [Sepuluh trimap dan dua anotasi alpha](data/raw/anotasi) digunakan untuk memisahkan objek dan mengukur kesalahan pada dua potongan 200 × 200 piksel. [Hasil alpha](hasil_manual/alpha.csv) mencatat MSE 0,17611 untuk FG03 dan 0,11936 untuk FG07.
- [Skor komposit](hasil_manual/registrasi_08_06/skor_registrasi.csv) berasal dari FG08, BG06 dan GT06. Kamera bergeser saat pemotretan. Setelah registrasi, saya membandingkan area 300 × 512 piksel. Skor tersebut bersifat eksploratif karena sudut, skala, dan pencahayaan masih bisa berbeda.
- [Uji lebar filter](hasil_manual/ablation.csv) menggunakan lebar 1, 5, 11 dan 21 piksel. Rata-rata perubahan intensitas di tepi terhadap lebar 1 adalah 0,00, 1,66, 3,34 dan 5,86. Angka ini menunjukkan besarnya perubahan, bukan tingkat realisme.


### Survei terbaru

Enam responden memilih gambar paling realistis untuk masing-masing dari sepuluh kasus. Urutan pilihan A–D diacak per kasus dengan seed 11. Saya mencocokkan [60 jawaban anonim](data/raw/suara_manual.csv) dengan [kunci kasus](hasil_manual/kunci_survei.csv). Rekap hanya menggunakan gambar dengan trimap manual.


| Metode | Suara | Persentase |
|---|---:|---:|
| Alpha | 24 | 40,00% |
| Alpha dengan Lab 25% | 22 | 36,67% |
| Poisson dengan penyesuaian tepi | 8 | 13,33% |
| Poisson dengan penyesuaian tepi dan Lab 25% | 6 | 10,00% |

[Rekap per kasus](hasil_manual/rekap_per_kasus.csv) · [Grafik](hasil_manual/grafik_survei.png) · [Analisis pribadi yang perlu dilengkapi](ANALISIS.md)

Survei memakai Poisson dengan penyesuaian tepi. NORMAL_CLONE murni tersedia sebagai pembanding terpisah di `metode_wajib.png`. Hasil survei ini tidak mengukur pilihan langsung antara Alpha dan NORMAL_CLONE murni.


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

Dataset : [https://drive.google.com/drive/folders/1tz1B8xN58pFavLU705m_1cWQp1_fnqID?usp=drive_link](https://drive.google.com/drive/folders/1tz1B8xN58pFavLU705m_1cWQp1_fnqID?usp=drive_link)

### Metadata EXIF
Seluruh 33 foto memiliki informasi kamera dan waktu pengambilan yang dapat terbaca. Metadata asli dipertahankan untuk mendukung verifikasi keaslian dataset.

Informasi mengenai perangkat kamera, waktu pengambilan, resolusi, dan nilai SHA-256 setiap berkas dapat dilihat pada [Rekap Metadata EXIF](data/raw/EXIF.csv).

Koordinat GPS tidak dicantumkan dalam rekap untuk menjaga privasi.
