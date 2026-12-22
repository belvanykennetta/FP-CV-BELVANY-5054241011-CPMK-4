# AI DECLARATION BELVANY

## 1. Peran saya dalam eksperimen

Saya memilih kucing dan tumbler untuk menguji dua jenis batas objek. Pada foto kucing, saya mengamati apakah detail bulu tetap terlihat setelah latar diganti. Pada foto tumbler, saya memperhatikan ketegasan tepi serta kesesuaian warna objek dengan pencahayaan di lokasi tujuan.

Saya mengambil dan mengelompokkan 22 foto pribadi menjadi 10 foto sumber, 6 foto latar kosong, dan 6 foto acuan. Saya kemudian menjalankan eksperimen di Kaggle dan memeriksa hasil penggabungan pada setiap pasangan foto.

Untuk mengevaluasi ketelitian alpha, saya membuat dua anotasi manual berukuran 200 × 200 piksel. Saya memilih bagian bulu kucing pada FG03 dan sisi tumbler pada FG07. Saat meninjau anotasi, saya memperbaiki bentuk batas bulu dan mempersempit area transisi pada sisi tumbler agar lebih sesuai dengan foto asli.

## 2. Penggunaan AI dan cakupan bantuan

Saya menggunakan ChatGPT dan Codex dari OpenAI untuk mempelajari metode, menyusun dan memperbaiki program, serta mendokumentasikan eksperimen. Versi alat pada sesi sebelumnya belum terverifikasi.

Instruksi utama saya mencakup penyusunan alur pengolahan foto sesuai ketentuan NRP, perbandingan metode pada posisi dan ukuran objek yang sama, serta penyajian hasil untuk penilaian responden.

| Bagian proyek | Kontribusi AI |
|---|---|
| Segmentasi dan matting | Menyusun kode untuk menjalankan U²-NetP, membentuk trimap awal, dan menghitung alpha dengan Closed-Form Matting. Fungsi `refine` juga memuat koreksi khusus untuk FG02, FG05, dan FG06 yang disusun dengan bantuan AI. |
| Penggabungan gambar | Menyusun implementasi Alpha Blending, Poisson Blending, penyesuaian tepi, dan harmonisasi warna Lab pada fungsi `blend`, `poisson`, `harmonize`, dan `compare`. |
| Evaluasi kuantitatif | Menyusun kode pengukuran SAD, MSE, PSNR, SSIM, dan LPIPS serta penyelarasan foto pada fungsi `alpha_scores`, `metrics`, dan `uji_registrasi`. |
| Survei | Menyusun tampilan pilihan A–D, pengacakan urutan metode, dan pengolahan jawaban melalui fungsi `survey_grid` dan `rekap_v3`. |
| Dokumentasi | Membantu menyusun README, catatan kegiatan, draf hipotesis lanjutan, dan deklarasi ini serta memeriksa metadata foto dan mengemas hasil eksperimen. |

AI membantu menyusun kode awal dan revisi pada [run_all.py](run_all.py) dan [notebook eksperimen](fp-cv-belvany.ipynb), termasuk pengaturan dalam [config.json](config.json) dan daftar pustaka Python pada [requirements.txt](requirements.txt).

## 3. Pemeriksaan dan perbaikan implementasi

### Penanganan gambar saat demonstrasi

Saat menjalankan fungsi `demo` di Kaggle, saya menemukan pesan `AttributeError` pada baris `Image.open(path)` di fungsi `read_rgb`. Dengan bantuan AI, saya menelusuri penyebabnya hingga menemukan dua pustaka yang menggunakan nama `Image` untuk fungsi berbeda.

Pada notebook yang saya jalankan kembali, `PIL.Image` digunakan untuk membaca dan menyimpan gambar, sedangkan `IPython.display.Image` diberi nama `IPImage` untuk menampilkan hasil. Saya memeriksa perbaikan tersebut dengan menjalankan demo menggunakan FG07 dan BG05 pada lebar filter 5 piksel. Program berhasil menampilkan keempat hasil penggabungan.

### Penyajian hasil survei

Saat memeriksa notebook awal, saya mendapati bahwa keempat hasil belum tampil berdampingan. Saya memilih susunan 2 × 2 dengan label A–D agar responden dapat membandingkan hasil dalam satu tampilan tanpa mengetahui nama metode. AI membantu menerapkan perubahan tersebut pada notebook. Saya kemudian memeriksa galeri dan rekap 50 pilihan dari lima responden untuk sepuluh kasus.

## 4. Batas penggunaan dan tanggung jawab

Seluruh foto utama berasal dari pengambilan gambar pribadi. U²-NetP digunakan untuk memperkirakan batas awal objek. Dua anotasi alpha yang saya buat secara manual berfungsi sebagai acuan evaluasi dan berbeda dari trimap yang digunakan untuk memisahkan objek.

Pada pengujian tumbler di meja hijau, posisi kamera bergeser saat pemotretan. AI membantu menyusun kode untuk menyelaraskan latar. Perbedaan sudut dan pencahayaan masih dapat memengaruhi skor, sehingga saya melaporkan hasil pengukuran tersebut sebagai estimasi untuk satu kasus.

Saya bertanggung jawab atas data yang digunakan, pemahaman terhadap kode dan metode, serta interpretasi hasil yang saya sampaikan dalam laporan dan demonstrasi.
