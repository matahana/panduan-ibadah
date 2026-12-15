# Peta Haji Indonesia

Peta interaktif untuk persiapan dan operasional haji: **Makkah** (177 hotel, 10 sektor), **Armuzna** 8–14 Dzulhijjah beserta detail Mina, **Madinah** (Markaziyah), dan **Bus Shalawat** (21 rute, 3 terminal).

**Situs:** https://matahana.github.io/panduan-ibadah/peta-haji/ (tautan langsung ke tab: `#makkah`, `#armuzna`, `#madinah`, `#bus`, `#data`)

Data musim haji 1447 H / 2026 M. Penempatan hotel, sektor, rute bus, dan tenda untuk 1448 H / 2027 M belum diumumkan, jadi bagian itu berstatus *belum final* sampai ada penetapan resmi. Peta ini untuk edukasi; bukan pengganti informasi resmi PPIH/Kemenhaj.

## Isi folder

| Berkas | Fungsi |
|---|---|
| `index.html` | Halaman. Hanya membaca `peta-haji.json`, `hotel-makkah-2026.csv`, dan `fasilitas-kesehatan.json`. |
| `peta-haji.json` | Semua data selain koordinat hotel: sektor, terminal, rute, Armuzna, Madinah, rencana 2027, pembaruan lapangan, daftar yang perlu dicek, sumber, changelog. |
| `hotel-makkah-2026.csv` | 177 hotel: kode, nama, lat, lon, jarak ke Ka'bah (km), kapasitas, wilayah, pos kesehatan. |
| `fasilitas-kesehatan.json` | 96 rumah sakit, klinik, pusat kesehatan (Makkah, Mina, Muzdalifah, Arafah, Madinah) dengan sumber dan status. |
| `peta-haji.geojson`, `fasilitas-kesehatan.csv`, `data-index.json` | Turunan otomatis (`tools/export_geojson.py`) untuk QGIS, R, Python, dan project lain. Katalog memuat ukuran dan sha256. |
| `DATA.md` | Panduan membaca data dari project atau sesi lain, kamus data, mutu, lisensi, privasi. |
| `tools/export_geojson.py` | Membuat ulang GeoJSON, CSV fasilitas, dan katalog dari data utama. |
| `tools/check.py` | Cek konsistensi data: jumlah hotel dan kapasitas per sektor, jarak tersimpan vs dihitung (termasuk jarak sektor ke titik Armuzna), setiap hotel tercakup rute, rujukan terminal dan ruas, mutu fasilitas, tidak ada nomor identitas atau telepon, dan berkas turunan mutakhir. Keluar dengan kode 1 bila ada kesalahan. |
| `docs/TODO.md` | Hal yang belum masuk beserta petunjuknya (misalnya jam pergerakan harian Armuzna). |
| `video/` | Kode render video (PIL, ffmpeg, edge-tts) dari seri yang memakai peta ini. |

Tidak ada langkah build. Dasar peta di halaman bisa **Hitam** (bekerja tanpa internet; bawaan), **OpenStreetMap** (ubin `tile.openstreetmap.org`, kembali ke hitam bila gagal dimuat atau offline), dan tautan **Google Maps/Satelit** yang dibuka di tab baru pada lokasi yang tampil (ubin Google tidak dipakai langsung karena syarat layanan dan kunci API). GitHub Pages menyajikan folder ini apa adanya, dan halaman mengambil data dengan `fetch()` berpath relatif, sehingga harus dibuka lewat server (bukan `file://`). Uji lokal: `python3 -m http.server` dari akar repositori, lalu buka `/peta-haji/`.

## Cara memperbarui (juga untuk sesi berikutnya)

1. Ubah `peta-haji.json` dan/atau CSV. Naikkan `meta.versi`, ganti `meta.diperbarui`, tambah satu baris `changelog`, dan tulis sumbernya.
2. Kabar dari lapangan masuk ke `pembaruan_lapangan`:
   `{"tanggal":"2027-05-20","waktu_was":"14.00","tempat":"Sektor 7","isi":"...","sumber":"...","status":"data"}`
3. Status yang dipakai: `data`, `perkiraan`, `skematik`, `belum_final`. Data 2027 tetap `belum_final` sampai ada penetapan resmi.
4. Jalankan `python3 peta-haji/tools/export_geojson.py`, lalu `python3 peta-haji/tools/check.py`, lalu commit dan push.

## Catatan kualitas data

- Posisi hotel dan sektor Makkah serta titik Jamarat, tenda Mina, Muzdalifah, dan Arafah berasal dari koordinat peta "Kesehatan Haji 2026" (My Maps); jarak tersimpan ke 10 sektor cocok dengan koordinat itu (selisih ≤0,01 km). Peta Makkah dan bus digambar sebagai SVG dari koordinat itu; dasar OpenStreetMap bersifat pilihan.
- Garis ruas Armuzna adalah rute jalan OSRM tanpa pembatasan musim haji: ilustratif, bukan jalur resmi PPIH.
- Fasilitas kesehatan Makkah (8 RS dan KKHI) dari My Maps; Mina, Muzdalifah, Arafah, dan Madinah dari OpenStreetMap, tidak lengkap dan bisa belum mutakhir. Pos kesehatan PPIH di Madinah dan Armuzna belum ada koordinatnya.
- Koordinat tiga terminal Bus Shalawat dan titik Masjid Nabawi **perkiraan**. Posisi wilayah Markaziyah pada skema Madinah digambar, bukan survei.
- Garis rute bus adalah garis lurus skematik dari pusat hotel rute ke terminal. Jarak jalan memakai angka ilustratif dari dokumen proyek.
- Kantor sektor 6 berbeda antarsumber (hotel 601 menurut data sektor, 605 menurut infografik bus). Keduanya ditandai *perlu dicek* di tab Data.
- Jam pergerakan harian Armuzna belum dimasukkan karena belum ada sumber resmi untuk 2027; lihat `docs/TODO.md`.
- Data pribadi petugas dari My Maps (Pos Muzdalifah, Pos MCR) tidak disalin dan tidak boleh ditambahkan.
