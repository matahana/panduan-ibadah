"""Buat berkas ekspor dari data utama: peta-haji.geojson, fasilitas-kesehatan.csv, data-index.json.

Jalankan dari mana saja:  python3 peta-haji/tools/export_geojson.py
Jalankan setelah mengubah peta-haji.json, hotel-makkah-2026.csv, atau fasilitas-kesehatan.json,
lalu commit semua berkas hasilnya. Hasil sama persis bila data tidak berubah.
"""
import csv, hashlib, json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def rd(n): return os.path.join(ROOT, n)
D = json.load(open(rd("peta-haji.json"), encoding="utf-8"))
F = json.load(open(rd("fasilitas-kesehatan.json"), encoding="utf-8"))
H = list(csv.DictReader(open(rd("hotel-makkah-2026.csv"), encoding="utf-8")))

def pt(lon, lat, **props):
    return {"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(lon, 6), round(lat, 6)]}, "properties": props}
def line(coords, **props):
    return {"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[round(lo, 6), round(la, 6)] for la, lo in coords]}, "properties": props}

# nomor rute per hotel
rute_of = {}
for r in D["rute"]:
    for a, b in r["hotel"]:
        for c in range(a, b + 1):
            rute_of.setdefault(c, r["no"])
sek = {s["id"]: s for s in D["sektor"]}
feat = []
for h in H:
    code = int(h["code"]); s = 10 if code >= 1000 else code // 100
    feat.append(pt(float(h["lon"]), float(h["lat"]), layer="hotel", kode=code, nama=" ".join(h["name"].split()), sektor=s,
                   wilayah=h["wil"], kapasitas=int(h["cap"]), km_kabah=float(h["km"]), poskes=h["poskes"] == "ya",
                   rute_bus=rute_of.get(code), status="data", sumber="mymaps-2026"))
for t in D["terminal"]:
    feat.append(pt(t["lon"], t["lat"], layer="terminal_bus", id=t["id"], nama=t["nama"], wilayah=t["wilayah"], status=t.get("status", "perkiraan"),
                   sumber="perkiraan dari Google Maps"))
for k, t in D["titik"].items():
    feat.append(pt(t["lon"], t["lat"], layer="titik_acuan", id=k, nama=t["nama"], status=t.get("status"), sumber=t.get("sumber", "mymaps-2026"),
                   catatan=t.get("catatan")))
for f in F["fasilitas"]:
    feat.append(pt(f["lon"], f["lat"], layer="fasilitas_kesehatan", id=f["id"], nama=f["nama"], nama_ar=f.get("nama_ar"), jenis=f["jenis"],
                   area=f["area"], status=f["status"], sumber=f["sumber"], osm=f.get("osm"), catatan=f.get("catatan")))
for r in D["armuzna"]["ruas"]:
    feat.append(line(r["garis"], layer="ruas_armuzna", id=r["id"], dari=r["dari"], ke=r["ke"], km_berita=r["km"], km_lurus=r["km_lurus"],
                     km_osrm=r["km_osrm"], status=r["garis_status"], sumber="OSRM (© OpenStreetMap contributors), ilustratif"))
# rute bus: garis lurus skematik dari pusat hotel ke terminal (sama dengan gambar di halaman)
byc = {int(h["code"]): h for h in H}; ter = {t["id"]: t for t in D["terminal"]}
for r in D["rute"]:
    cs = [byc[c] for a, b in r["hotel"] for c in range(a, b + 1) if c in byc]
    la = sum(float(c["lat"]) for c in cs) / len(cs); lo = sum(float(c["lon"]) for c in cs) / len(cs); t = ter[r["terminal"]]
    feat.append(line([(la, lo), (t["lat"], t["lon"])], layer="rute_bus_skematik", no=r["no"], terminal=r["terminal"], jumlah_hotel=len(cs),
                     jalan_km=r.get("jalan_km"), status="skematik", sumber="garis lurus pusat hotel ke terminal, bukan jalur resmi"))
for x in feat:
    x["properties"] = {k: v for k, v in x["properties"].items() if v is not None}

GJ = {"type": "FeatureCollection", "name": "peta-haji", "crs_catatan": "WGS84 (EPSG:4326), urutan [bujur, lintang]",
      "meta": {"versi": D["meta"]["versi"], "diperbarui": D["meta"]["diperbarui"], "musim_data": D["meta"]["musim_data"], "peringatan": D["meta"]["peringatan"],
               "lapisan": sorted({x["properties"]["layer"] for x in feat})},
      "features": feat}
json.dump(GJ, open(rd("peta-haji.geojson"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

cols = ["id", "nama", "nama_ar", "jenis", "area", "lat", "lon", "status", "sumber", "osm", "catatan"]
with open(rd("fasilitas-kesehatan.csv"), "w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n"); w.writeheader()
    for f in F["fasilitas"]: w.writerow({c: f.get(c, "") for c in cols})

PAGES = "https://matahana.github.io/panduan-ibadah/peta-haji/"
RAW = "https://raw.githubusercontent.com/matahana/panduan-ibadah/main/peta-haji/"
BERKAS = [
    ("peta-haji.json", "json", "Data utama: sektor, terminal, rute bus, Armuzna (titik, ruas, hari), Madinah, rencana 2027, pembaruan lapangan, perlu dicek, sumber, changelog", "sumber utama"),
    ("hotel-makkah-2026.csv", "csv", "177 hotel Makkah: code, name, lat, lon, km (garis lurus ke Ka'bah), cap (kapasitas), wil (wilayah), poskes (ya/tidak)", "sumber utama"),
    ("fasilitas-kesehatan.json", "json", "Rumah sakit, klinik, pusat kesehatan di Makkah, Mina, Muzdalifah, Arafah, Madinah, beserta sumber dan status", "sumber utama"),
    ("fasilitas-kesehatan.csv", "csv", "Isi fasilitas-kesehatan.json dalam bentuk tabel datar", "turunan"),
    ("peta-haji.geojson", "geojson", "Semua titik dan garis dalam satu FeatureCollection; kolom properties.layer menandai lapisan", "turunan"),
]
files = []
for n, fmt, desk, peran in BERKAS:
    b = open(rd(n), "rb").read()
    e = {"berkas": n, "format": fmt, "deskripsi": desk, "peran": peran, "ukuran_byte": len(b), "sha256": hashlib.sha256(b).hexdigest(),
         "url_pages": PAGES + n, "url_raw": RAW + n}
    if fmt == "csv": e["baris"] = len(b.decode("utf-8").strip().splitlines()) - 1
    if n == "peta-haji.geojson": e["fitur"] = len(feat); e["lapisan"] = GJ["meta"]["lapisan"]
    if n == "fasilitas-kesehatan.json": e["jumlah"] = len(F["fasilitas"])
    files.append(e)
IDX = {"nama": "Peta Haji Indonesia: katalog data", "versi": D["meta"]["versi"], "diperbarui": D["meta"]["diperbarui"], "musim_data": D["meta"]["musim_data"],
       "koordinat": "WGS84, derajat desimal", "repositori": "https://github.com/matahana/panduan-ibadah", "folder": "peta-haji/",
       "panduan": "https://github.com/matahana/panduan-ibadah/blob/main/peta-haji/DATA.md", "halaman": PAGES,
       "peringatan": D["meta"]["peringatan"],
       "lisensi": {"data_osm": "© OpenStreetMap contributors, ODbL 1.0 (fasilitas dari OSM, titik Masjid Nabawi, garis ruas OSRM)",
                   "data_lain": "Belum ada berkas LICENSE di repositori; hubungi pemilik sebelum dipakai di luar edukasi"},
       "tidak_disertakan": ["Data pribadi petugas (nama, nomor identitas) dari lapisan Pos Muzdalifah dan Pos MCR pada My Maps", "Koordinat RS Hera dan Saudi German (belum tersimpan)"],
       "berkas": files}
json.dump(IDX, open(rd("data-index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"geojson: {len(feat)} fitur, lapisan {GJ['meta']['lapisan']}")
for e in files: print(f"  {e['berkas']:28s} {e['ukuran_byte']:>7d} B")
