# Peta Haji Indonesia

Peta interaktif untuk persiapan dan operasional haji: **Makkah** (177 hotel, 10 sektor), **Armuzna** 8–14 Dzulhijjah beserta detail Mina, **Madinah** (Markaziyah), dan **Bus Shalawat** (21 rute, 3 terminal).

**Situs:** https://matahana.github.io/panduan-ibadah/peta-haji/ (tautan langsung ke tab: `#makkah`, `#armuzna`, `#madinah`, `#bus`, `#data`)

Data musim haji 1447 H / 2026 M. Penempatan hotel, sektor, rute bus, dan tenda untuk 1448 H / 2027 M belum diumumkan, jadi bagian itu berstatus *belum final* sampai ada penetapan resmi. Peta ini untuk edukasi; bukan pengganti informasi resmi PPIH/Kemenhaj.

## Isi folder

| Berkas | Fungsi |
|---|---|
| `index.html` | Halaman. Hanya membaca dua berkas data di bawah. |
| `peta-haji.json` | Semua data selain koordinat hotel: sektor, terminal, rute, Armuzna, Madinah, rencana 2027, pembaruan lapangan, daftar yang perlu dicek, sumber, changelog. |
| `hotel-makkah-2026.csv` | 177 hotel: kode, nama, lat, lon, jarak ke Ka'bah (km), kapasitas, wilayah, pos kesehatan. |
| `tools/check.py` | Cek konsistensi data: jumlah hotel dan kapasitas per sektor, jarak tersimpan vs dihitung, setiap hotel tercakup rute, rujukan terminal dan ruas. Keluar dengan kode 1 bila ada kesalahan. |
| `docs/TODO.md` | Hal yang belum masuk beserta petunjuknya (misalnya jam pergerakan harian Armuzna). |
| `video/` | Kode render video (PIL, ffmpeg, edge-tts) dari seri yang memakai peta ini. |

Tidak ada langkah build. GitHub Pages menyajikan folder ini apa adanya, dan halaman mengambil data dengan `fetch()` berpath relatif, sehingga harus dibuka lewat server (bukan `file://`). Uji lokal: `python3 -m http.server` dari akar repositori, lalu buka `/peta-haji/`.

## Cara memperbarui (juga untuk sesi berikutnya)

1. Ubah `peta-haji.json` dan/atau CSV. Naikkan `meta.versi`, ganti `meta.diperbarui`, tambah satu baris `changelog`, dan tulis sumbernya.
2. Kabar dari lapangan masuk ke `pembaruan_lapangan`:
   `{"tanggal":"2027-05-20","waktu_was":"14.00","tempat":"Sektor 7","isi":"...","sumber":"...","status":"data"}`
3. Status yang dipakai: `data`, `perkiraan`, `skematik`, `belum_final`. Data 2027 tetap `belum_final` sampai ada penetapan resmi.
4. Jalankan `python3 peta-haji/tools/check.py`, lalu commit dan push.

## Catatan kualitas data

- Posisi sektor dan hotel Makkah berasal dari koordinat peta "Kesehatan Haji 2026" (My Maps). Peta digambar sebagai SVG dari koordinat itu, tanpa ubin peta.
- Koordinat tiga terminal Bus Shalawat dan titik Mina, Muzdalifah, serta Arafah di tab Armuzna **skematik/perkiraan**; hanya urutan dan arah yang dapat diandalkan.
- Garis rute bus adalah garis lurus skematik dari pusat hotel rute ke terminal. Jarak jalan memakai angka ilustratif dari dokumen proyek.
- Kantor sektor 6 berbeda antarsumber (hotel 601 menurut data sektor, 605 menurut infografik bus). Keduanya ditandai *perlu dicek* di tab Data.
- Jam pergerakan harian Armuzna belum dimasukkan karena belum ada sumber resmi untuk 2027; lihat `docs/TODO.md`.
