# Analisis Hasil Eksperimen

## 1. Hasil Evaluasi Kuantitatif

### 1.1 Evaluasi Alpha Matte

| Objek | SAD/1000 | MSE |
|---|---:|---:|
| Kucing FG03 | 0,774191 | 0,176110 |
| Tumbler FG07 | 0,465198 | 0,119357 |

SAD (*Sum of Absolute Differences*) menjumlahkan selisih absolut antara alpha hasil estimasi dan alpha acuan pada piksel di wilayah *unknown*. Tabel menampilkan SAD dibagi 1.000. MSE adalah rata-rata selisih yang dikuadratkan, sehingga kesalahan besar dihukum lebih berat. Untuk keduanya, **semakin kecil semakin baik**.

Nilai Tumbler lebih kecil daripada Kucing. Ini sejalan dengan bentuk objeknya. Tepi tumbler halus dan tegas, sedangkan tepi kucing berupa bulu tipis yang sebagian tembus pandang dan warnanya bisa bercampur dengan latar. Kondisi seperti itu lebih sulit dipisahkan.

Jumlah piksel yang dievaluasi berbeda, yaitu 2.544 pada kucing dan 1.689 pada tumbler. Perbedaan ini turut memengaruhi SAD. Setelah SAD asli dibagi dengan jumlah piksel yang dievaluasi, rata-rata kesalahan absolut (MAE) adalah 0,304 untuk kucing dan 0,275 untuk tumbler.

Nilai MAE tersebut menggunakan skala alpha 0 sampai 1. Penyebabnya belum dipastikan. Kemungkinannya antara lain alpha acuan yang dibuat manual kurang teliti, posisi crop kurang pas, atau trimap kurang sesuai. Pengujian ini juga hanya memakai satu crop 200 × 200 per objek, sehingga belum mewakili seluruh tepi.

### 1.2 Evaluasi Hasil Compositing

| Metode | PSNR (dB) ↑ | SSIM ↑ | LPIPS ↓ |
|---|---:|---:|---:|
| Alpha | 13,40474 | 0,45547 | 0,45949 |
| NORMAL_CLONE | 11,10903 | 0,42556 | 0,52916 |
| Alpha Lab 100% | 12,78024 | 0,43768 | 0,51254 |
| NORMAL_CLONE Lab 100% | 11,07984 | 0,42445 | 0,54144 |
| Alpha Lab 25% | 13,53918 | 0,45605 | 0,45979 |

Pengukuran dilakukan pada pasangan FG08, BG06, dan GT06 setelah proses registrasi citra.

PSNR mengukur kedekatan nilai piksel dan SSIM mengukur kemiripan struktur, keduanya **semakin tinggi semakin baik**. LPIPS mengukur perbedaan menurut persepsi visual, **semakin rendah semakin baik**.

- Alpha Lab 25% memiliki PSNR dan SSIM tertinggi, tetapi unggulnya sangat tipis dari Alpha biasa. LPIPS terbaik justru diperoleh Alpha biasa. Pada pasangan ini, selisih LPIPS keduanya hanya 0,00030.
- Pada kedua metode, penyesuaian Lab 100% menurunkan PSNR dan SSIM serta menaikkan LPIPS dibandingkan dengan hasil tanpa penyesuaian warna. Ketiga perubahan ini menunjukkan penurunan kualitas terhadap acuan pada area yang diuji. Secara visual, warna merah tumbler berubah menjadi keabu-abuan karena dipaksa mengikuti warna latar di sekitarnya.
- Dibandingkan dengan Alpha, NORMAL_CLONE menghasilkan PSNR dan SSIM yang lebih rendah serta LPIPS yang lebih tinggi. Pada gambar, badan tumbler tampak pudar dan seperti tembus pandang karena warna latar ikut merambat ke dalam objek.

Keterbatasan pengukuran:

- Hanya satu pasangan gambar yang diukur, sehingga hasilnya tidak bisa digeneralisasi.
- Registrasi tidak membuat foto benar-benar sejajar. Sudut pandang, ukuran, bentuk siluet, dan cahaya tumbler masih berbeda dari GT.
- Kontur FG08 tidak pas dengan tumbler pada GT06, terutama di sisi kiri yang tampak bergerigi.
- Nilai dihitung pada area 300 × 512 piksel, jadi latar ikut memengaruhi skor. Angka ini sebaiknya dibaca sebagai perkiraan.

## 2. Hasil Evaluasi Subjektif

Evaluasi subjektif melibatkan enam responden dengan sepuluh kasus compositing dan menghasilkan 60 suara.

| Metode | Suara | Persentase |
|---|---:|---:|
| Alpha | 24 | 40,00% |
| Alpha Lab | 22 | 36,67% |
| Poisson Tepi | 8 | 13,33% |
| Poisson Tepi Lab | 6 | 10,00% |

![Grafik Survei](hasil_manual/grafik_survei.png)

Alpha tanpa Lab memperoleh suara terbanyak sebagai pilihan tunggal, yaitu 24 dari 60 suara (40%). Jika dikelompokkan berdasarkan metode penggabungan, kedua variasi Alpha memperoleh 46 suara (76,67%) dan kedua variasi Poisson Tepi memperoleh 14 suara (23,33%). Setiap responden menilai sepuluh kasus. Survei mencatat pilihan gambar, sehingga alasan di balik pilihan tersebut belum dapat dipastikan.

Selisih antara Alpha dan Alpha Lab hanya dua suara. Dengan enam responden, hasil ini perlu dibaca sebagai gambaran preferensi kelompok yang mengikuti survei.

Berdasarkan jenis objek:

| Metode | Kucing (36 suara) | Tumbler (24 suara) |
|---|---:|---:|
| Alpha | 12 | 12 |
| Alpha Lab | 12 | 10 |
| Poisson Tepi | 6 | 2 |
| Poisson Tepi Lab | 6 | 0 |

Poisson Tepi lebih jarang dipilih pada tumbler. Kemungkinan karena tutup dan tepi tumbler yang seharusnya tegas menjadi pudar, sehingga mudah terlihat. Jumlah responden masih sedikit, jadi hasil ini belum mewakili penilaian orang secara umum.

## 3. Perbandingan Hipotesis dan Hasil Eksperimen

Rumusan dan kriteria pengujian berikut dikutip dari [HIPOTESIS.md](HIPOTESIS.md). Data survei tersedia dalam [rekap per kasus](hasil_manual/rekap_per_kasus.csv) dan skor komposit tersedia dalam [hasil registrasi](hasil_manual/registrasi_08_06/skor_registrasi.csv).

### 3.1 Hipotesis pertama — Detail bulu kucing

> Saya memperkirakan responden akan lebih sering memilih hasil Alpha dengan lebar filter 3 piksel ketika pencahayaan pada foto kucing dan latar tujuan serupa. Pada ujung bulu, satu piksel dapat memuat warna bulu sekaligus warna latar. Nilai alpha memungkinkan kedua warna tersebut berpadu secara bertahap.

> Untuk mengujinya, saya akan membandingkan Alpha dan NORMAL_CLONE murni pada sedikitnya dua pasangan foto. Ukuran dan posisi kucing dibuat sama, tanpa penyesuaian warna Lab. Responden akan memilih gambar yang terlihat paling alami tanpa mengetahui metode yang digunakan.

> Hipotesis ini mendapat dukungan jika Alpha memperoleh lebih banyak suara pada setiap pasangan yang diuji. Jumlah suara akan dicatat secara terpisah untuk setiap pasangan.

**Data yang tersedia.** Pada enam kasus kucing, Alpha tanpa Lab memperoleh 12 suara, Alpha Lab 12 suara, Poisson Tepi 6 suara, dan Poisson Tepi Lab 6 suara. Survei menggunakan Poisson Tepi, yang menyesuaikan warna tepi sebelum menjalankan NORMAL_CLONE. Pengukuran NORMAL_CLONE murni pada FG08 menggunakan objek tumbler.

**Penilaian pribadi H1**

Dari enam kasus kucing, saya memilih Alpha Blending dengan penyesuaian warna Lab pada empat kasus (FG02, FG03, FG04, dan FG06) serta Alpha Blending tanpa penyesuaian warna pada dua kasus (FG01 dan FG05).

Saat membandingkan hasilnya, saya memperhatikan keselarasan warna kucing dengan latar baru, keutuhan bentuk tubuh, dan detail bulu di sepanjang tepi objek. Pada empat kasus yang saya pilih, penyesuaian Lab membuat warna bulu terlihat lebih selaras dengan pencahayaan di sekitarnya. Bentuk tubuh kucing juga terlihat utuh tanpa bagian yang tampak terpotong. Perpaduan keduanya membuat kucing terlihat seolah-olah memang berada di lokasi tersebut.


### 3.2 Hipotesis kedua — Penyesuaian warna tumbler

> Saya memperkirakan hasil Alpha dengan penyesuaian Lab 25% akan lebih menyerupai foto acuan daripada hasil Alpha tanpa penyesuaian warna. Penyesuaian sebagian diharapkan dapat mengurangi perbedaan pencahayaan sambil mempertahankan warna merah tumbler.

> Pengujian akan menggunakan dua pasangan foto baru dengan kamera tetap. Pada setiap pasangan, posisi tumbler harus sejajar dengan foto acuan. Kedua variasi menggunakan nilai alpha yang sama agar pengaruh penyesuaian warna dapat diamati secara terpisah.

> Hipotesis ini mendapat dukungan jika rata-rata LPIPS pada kedua kasus lebih rendah setelah penyesuaian Lab 25%. Nilai LPIPS yang lebih rendah menunjukkan kemiripan visual yang lebih tinggi dengan acuan.

**Data yang tersedia.** Pada FG08–BG06–GT06, LPIPS Alpha tanpa Lab sebesar 0,45949 dan LPIPS Alpha Lab 25% sebesar 0,45979. Pengukuran berasal dari satu pasangan yang diselaraskan setelah pemotretan karena kamera bergeser. Nilai ini belum merupakan rata-rata dua pasangan dengan kamera tetap.

**Penilaian pribadi H2**

Dari empat kasus tumbler, saya memilih Alpha Blending tanpa penyesuaian warna pada FG08 dan FG10, Alpha Blending dengan penyesuaian Lab pada FG09, serta Poisson Blending dengan penyesuaian tepi pada FG07.

Bagi saya, hasil yang paling realistis memperlihatkan tumbler secara utuh, dari tutup hingga alas, dengan warna yang selaras dengan pencahayaan di sekitarnya. Saya paling sering memilih Alpha tanpa penyesuaian warna, tetapi pada FG09 yang memiliki pencahayaan terang, saya lebih menyukai hasil dengan penyesuaian Lab.

Survei membandingkan empat hasil secara visual, sedangkan H2 secara khusus menguji pengaruh penyesuaian Lab 25% terhadap nilai LPIPS.

## 4. Analisis Kasus Gagal

### 4.1 Kasus 1 — KUCING_FG02_KUCING_BG01

![Hasil](hasil_manual/KUCING_FG02_KUCING_BG01/grid.png)

![Detail](hasil_manual/KUCING_FG02_KUCING_BG01/zoom.png)

- **Permasalahan visual:** Ada garis batas yang tampak di antara ekor dan badan. Kaki bagian bawah kabur dan seperti melebur dengan lantai. Tidak ada bayangan, sehingga kucing terlihat menempel saja.
- **Metode yang mengalami kegagalan:** Garis batas dan tidak adanya bayangan terlihat pada keempat metode. Pada Poisson Tepi dan Poisson Tepi Lab, badan kucing juga tampak lebih pudar.
- **Penyebab berdasarkan teori:** Garis yang muncul di semua metode diduga berasal dari tahap sebelum blending, misalnya trimap, alpha matte, atau foto sumbernya. Poisson membuat warna lantai merambat ke objek. Tidak satu pun metode membuat bayangan baru.
- **Usulan perbaikan:** Periksa alpha matte di sekitar pangkal ekor, perbaiki trimap pada ekor dan kaki, lalu tambahkan bayangan kontak yang lembut.

### 4.2 Kasus 2 — KUCING_FG05_KUCING_BG02

![Hasil](hasil_manual/KUCING_FG05_KUCING_BG02/grid.png)

![Detail](hasil_manual/KUCING_FG05_KUCING_BG02/zoom.png)

- **Permasalahan visual:** Kucing terlihat melayang dan posisinya tidak mengikuti bentuk sofa. Pada sebagian hasil, telinga dan ujung kaki memudar.
- **Metode yang mengalami kegagalan:** Semua metode gagal dalam kesan posisi. Bagian yang memudar terutama terlihat pada Poisson Tepi dan Poisson Tepi Lab.
- **Penyebab berdasarkan teori:** Sudut pengambilan foto kucing berbeda dengan sudut latar, dan tidak ada bayangan kontak. Blending hanya menggabungkan piksel, tidak mengubah perspektif. Pada Poisson Tepi, bagian yang kecil dan tipis mudah mengikuti warna sofa.
- **Usulan perbaikan:** Gunakan latar dengan sudut pandang yang sama, atur ulang posisi agar tubuh bertumpu pada dudukan, tambahkan bayangan, dan pertahankan bagian kecil dengan alpha blending.

### 4.3 Kasus 3 — TUMBLER_FG07_TUMBLER_BG05

![Hasil](hasil_manual/TUMBLER_FG07_TUMBLER_BG05/grid.png)

![Detail](hasil_manual/TUMBLER_FG07_TUMBLER_BG05/zoom.png)

- **Permasalahan visual:** Tutup tumbler sebagian hilang pada Poisson. Sisi tumbler tampak kabur atau bertepi gelap. Tidak ada bayangan maupun pantulan pada meja kaca.
- **Metode yang mengalami kegagalan:** Tutup yang memudar terjadi pada Poisson Tepi dan Poisson Tepi Lab. Masalah bayangan dan pantulan terjadi pada semua metode.
- **Penyebab berdasarkan teori:** Poisson mengambil warna dari sekitar batas mask, sehingga bagian tutup ikut menyatu dengan latar yang terang. Tepi gelap diduga berasal dari alpha yang kurang tepat atau sisa warna latar lama. Pantulan dan bayangan tidak dihitung oleh metode compositing.
- **Usulan perbaikan:** Rapikan trimap di tutup dan sisi tumbler, gunakan alpha blending untuk objek bertepi tegas, lalu tambahkan bayangan dan pantulan secara terpisah.

## 5. Ablation Study

Pengujian dilakukan dengan mengubah lebar kernel Gaussian untuk mengamati pengaruh feathering terhadap batas objek.

![Grafik Ablation](hasil_manual/ablation.png)

| Lebar Kernel | Rata-rata Perubahan Intensitas RGB |
|---|---:|
| 1 | 0,00 |
| 5 | 1,66 |
| 11 | 3,34 |
| 21 | 5,86 |

Pada sepuluh kasus yang diuji, rata-rata perubahan intensitas RGB di tepi meningkat seiring bertambahnya lebar kernel. Lebar 1 bernilai 0 karena menjadi acuan. Untuk menilai apakah transisi terlihat lebih lembut, hasilnya perlu diperiksa secara visual.

Angka ini menunjukkan **seberapa besar gambar berubah, bukan seberapa bagus hasilnya**. Kernel yang terlalu lebar berisiko membuat bulu halus hilang, tepi tumbler kabur, atau muncul lingkaran samar (halo).

Eksperimen utama memakai lebar 3. Alasannya, alpha matte sudah memiliki transisi lembut, sehingga cukup diberi penghalusan ringan agar detail tepi tetap terjaga. Lebar 3 tidak termasuk dalam empat nilai yang diuji pada ablation, jadi belum bisa disebut sebagai nilai terbaik.

## 6. Kesimpulan

Dalam survei, kedua variasi Alpha memperoleh 76,67% suara secara gabungan. Alpha tanpa Lab memperoleh 40,00% dan Alpha Lab 25% memperoleh 36,67%. Pada area FG08 yang diuji, Alpha tanpa Lab menghasilkan LPIPS terendah, sedangkan Alpha Lab 25% menghasilkan PSNR dan SSIM tertinggi. Penyesuaian warna Lab bisa membantu pada kasus tertentu, tetapi tidak selalu. Penyesuaian 100% bahkan mengubah warna asli tumbler secara berlebihan.

Hasil yang realistis tidak hanya ditentukan oleh metode blending. Ketelitian trimap, kesamaan sudut pandang, arah cahaya, serta bayangan juga berpengaruh.

Keterbatasan eksperimen:

- Evaluasi alpha hanya memakai dua crop dan nilai kesalahannya masih besar.
- Evaluasi compositing hanya memakai satu pasangan yang belum sejajar sempurna.
- Survei hanya melibatkan enam responden.
- Ablation hanya mengukur perubahan intensitas, bukan kualitas.

Saran pengembangan:

- Ambil foto FG, BG, dan GT dengan kamera yang tidak bergeser (memakai tripod).
- Periksa ulang alpha acuan dan trimap, lalu tambah jumlah crop yang diuji.
- Tambah jumlah pasangan yang diukur dan jumlah responden.
- Uji lebar kernel 1, 3, 5, 11, dan 21 dengan SSIM serta penilaian visual.
- Tambahkan bayangan, pantulan, dan penyesuaian perspektif.
