# Peta Haji Indonesia: data terbuka

Semua data peta ada di folder ini sebagai berkas biasa (JSON, CSV, GeoJSON). Siapa pun, termasuk project atau sesi Claude lain, bisa membacanya tanpa akun dan tanpa kunci. Katalog mesin-baca: [`data-index.json`](data-index.json).

Data musim haji 1447 H / 2026 M. Penempatan 1448 H / 2027 M belum diumumkan. Untuk edukasi dan persiapan, bukan pengganti informasi resmi PPIH/Kemenhaj.

## Berkas dan alamat

Alamat dasar (pilih salah satu):

- GitHub Pages: `https://matahana.github.io/panduan-ibadah/peta-haji/<berkas>` (bisa tertunda 1–2 menit setelah push)
- Raw: `https://raw.githubusercontent.com/matahana/panduan-ibadah/main/peta-haji/<berkas>` (selalu cabang `main`)

| Berkas | Isi | Peran |
|---|---|---|
| `data-index.json` | Katalog: versi, daftar berkas, ukuran, sha256, alamat | dibuat otomatis |
| `peta-haji.json` | Data utama: sektor, terminal, rute bus, Armuzna, Madinah, rencana 2027, pembaruan lapangan, sumber, changelog | sumber utama |
| `hotel-makkah-2026.csv` | 177 hotel Makkah dengan koordinat dan kapasitas | sumber utama |
| `fasilitas-kesehatan.json` | 96 rumah sakit, klinik, pusat kesehatan | sumber utama |
| `fasilitas-kesehatan.csv` | Isi berkas di atas, tabel datar | turunan |
| `peta-haji.geojson` | Semua titik dan garis, satu FeatureCollection | turunan |

Koordinat WGS84, derajat desimal. Di GeoJSON urutannya `[bujur, lintang]`; di JSON dan CSV `lat`, `lon`.

## Cara membaca dari project atau sesi lain

1. **Baca katalog dulu:** ambil `data-index.json`, lalu berkas yang diperlukan. Cocokkan `versi` dan `diperbarui` sebelum memakai angka.
2. **Alat web (WebFetch, curl):** langsung ambil alamat di atas.
3. **Alat GitHub:** lampirkan repositori `matahana/panduan-ibadah` (di Claude Code: `add_repo`), lalu baca folder `peta-haji/`. Untuk mengubah data, commit ke `main`.
4. Project Claude lain tidak bisa membaca dokumen project ini (naskah video, wiki). Yang bisa dibaca hanya yang ada di repositori.

```python
import json, urllib.request
base = "https://matahana.github.io/panduan-ibadah/peta-haji/"
get = lambda n: urllib.request.urlopen(base + n).read()
idx = json.loads(get("data-index.json"))
gj = json.loads(get("peta-haji.geojson"))
rs = [f["properties"] for f in gj["features"]
      if f["properties"]["layer"] == "fasilitas_kesehatan" and f["properties"]["jenis"] == "rs"]
print(idx["versi"], len(rs))
# geopandas: gpd.read_file(base + "peta-haji.geojson")   R: sf::st_read(paste0(base, "peta-haji.geojson"))
```

```js
const gj = await (await fetch("https://matahana.github.io/panduan-ibadah/peta-haji/peta-haji.geojson")).json();
const hotel = gj.features.filter(f => f.properties.layer === "hotel");
```

## Kamus data

**GeoJSON, kolom `properties.layer`:**

| layer | geometri | properti |
|---|---|---|
| `hotel` | titik | kode, nama, sektor, wilayah, kapasitas, km_kabah, poskes, rute_bus, status, sumber |
| `terminal_bus` | titik | id, nama, wilayah, status, sumber |
| `titik_acuan` | titik | id (`kabah`, `jamarat`, `mina_tenda`, `muzdalifah`, `arafah`, `masjid_nabawi`), nama, status, sumber, catatan |
| `fasilitas_kesehatan` | titik | id, nama, nama_ar, jenis, area, status, sumber, osm, catatan |
| `ruas_armuzna` | garis | id, dari, ke, km_berita, km_lurus, km_osrm, status, sumber |
| `rute_bus_skematik` | garis | no, terminal, jumlah_hotel, jalan_km, status, sumber |

**Fasilitas kesehatan:** `jenis` = `rs`, `klinik`, `pusat_kesehatan`. `area` = `makkah`, `mina`, `muzdalifah`, `arafah`, `madinah` (ditentukan dari kotak koordinat, bukan batas resmi). `sumber` = `mymaps-2026` atau `osm`.

**Hotel CSV:** `code` (kode PPIH; sektor = ratusan, `1001` = sektor 10), `name`, `lat`, `lon`, `km` (garis lurus ke Ka'bah), `cap` (kapasitas jemaah), `wil` (wilayah), `poskes` (`ya` bila ada pos kesehatan di hotel itu).

## Mutu data

Label `status` di semua berkas: `data` (angka dari sumber yang disebut), `perkiraan`, `skematik` (digambar, bukan survei), `belum_final` (menunggu penetapan 2027).

| Data | Sumber | Status |
|---|---|---|
| 177 hotel, sektor, kapasitas, pos kesehatan | My Maps "Kesehatan Haji 2026" | data |
| Titik Jamarat, tenda Mina, Muzdalifah, Arafah | My Maps "Kesehatan Haji 2026" | data; jarak ke 10 sektor cocok dengan angka tersimpan (selisih ≤0,01 km) |
| RS Makkah (8) dan KKHI | My Maps | data; "KKHI Makkah 2027" `belum_final` |
| Fasilitas Mina, Muzdalifah, Arafah, Madinah | OpenStreetMap (Nominatim) | perkiraan, tidak lengkap, bisa belum mutakhir |
| Titik Masjid Nabawi | OpenStreetMap (titik tengah bangunan) | perkiraan |
| Garis ruas Armuzna | OSRM (jalan umum, tanpa pembatasan musim haji) | perkiraan, ilustratif |
| Terminal bus, garis rute bus | Google Maps, garis lurus pusat hotel ke terminal | perkiraan, skematik |

Belum ada: koordinat RS Hera dan Saudi German, pos kesehatan PPIH di Madinah dan Armuzna (Markaz 59 Arafah, Markaz 87 Mina, Pos Rute Jamarat), awal terowongan Muaisim, jam pergerakan harian Armuzna. Daftar lengkap ada di `peta-haji.json` bagian `perlu_dicek`.

## Yang sengaja tidak disertakan

Lapisan Pos Muzdalifah dan Pos MCR di My Maps memuat nama dan nomor identitas petugas. Data itu tidak disalin ke sini dan tidak boleh ditambahkan. `tools/check.py` menolak berkas yang memuat angka 16 digit atau nomor telepon.

## Lisensi dan atribusi

- Fasilitas dari OpenStreetMap, titik Masjid Nabawi, dan garis ruas OSRM: © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). Turunan berkas ini wajib mencantumkan atribusi yang sama.
- Dasar peta OpenStreetMap di halaman memakai ubin `tile.openstreetmap.org` untuk pemakaian ringan; jangan memuat ubin massal dari halaman ini.
- Berkas lain: repositori belum punya berkas LICENSE. Tanpa keterangan pemilik, pakai untuk edukasi dan sebutkan sumbernya.

## Memperbarui

1. Ubah `peta-haji.json`, `hotel-makkah-2026.csv`, atau `fasilitas-kesehatan.json`. Naikkan `meta.versi` (dan `meta.versi` di fasilitas), ganti tanggal, tambah satu baris `changelog`, tulis sumbernya.
2. `python3 peta-haji/tools/export_geojson.py` (membuat ulang GeoJSON, CSV fasilitas, katalog).
3. `python3 peta-haji/tools/check.py` harus keluar dengan kode 0.
4. Commit semua berkas yang berubah ke `main`. GitHub Pages menyajikan folder ini tanpa langkah build.
