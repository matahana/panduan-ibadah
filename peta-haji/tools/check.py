"""Cek konsistensi data peta sebelum menerbitkan ulang.

Jalankan dari mana saja:  python3 peta-haji/tools/check.py
Keluar dengan kode 1 bila ada kesalahan.
"""
import csv, json, math, sys
from collections import defaultdict

import os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
D = json.load(open(os.path.join(ROOT, "peta-haji.json"), encoding="utf-8"))
H = list(csv.DictReader(open(os.path.join(ROOT, "hotel-makkah-2026.csv"), encoding="utf-8")))
err, warn = [], []

def sektor_of(code):
    return 10 if code >= 1000 else code // 100

codes = [int(h["code"]) for h in H]
if len(codes) != len(set(codes)):
    err.append("kode hotel ganda di CSV")

by = defaultdict(list)
for h in H:
    by[sektor_of(int(h["code"]))].append(h)

wil_ids = {w["id"] for w in D["wilayah"]}
for h in H:
    if h["wil"] not in wil_ids:
        err.append(f"wilayah tidak dikenal: {h['code']} {h['wil']}")

for s in D["sektor"]:
    rows = by.get(s["id"], [])
    n, cap = len(rows), sum(int(r["cap"]) for r in rows)
    if n != s["hotel"]:
        err.append(f"sektor {s['id']}: jumlah hotel CSV {n} ≠ JSON {s['hotel']}")
    if cap != s["kapasitas"]:
        err.append(f"sektor {s['id']}: kapasitas CSV {cap} ≠ JSON {s['kapasitas']}")
    km = [float(r["km"]) for r in rows]
    if km and (abs(min(km) - s["kabah_km"]["min"]) > 0.011 or abs(max(km) - s["kabah_km"]["maks"]) > 0.011):
        warn.append(f"sektor {s['id']}: rentang km CSV {min(km)}–{max(km)} vs JSON {s['kabah_km']['min']}–{s['kabah_km']['maks']}")
    pos = sorted(int(r["code"]) for r in rows if r["poskes"] == "ya")
    if pos != sorted(s["poskes"]["kode"]):
        warn.append(f"sektor {s['id']}: pos kesehatan CSV {pos} vs JSON {s['poskes']['kode']}")

# jarak garis lurus ke Ka'bah dihitung ulang dari koordinat
K = D["titik"]["kabah"]
def hav(a, b, c, d):
    R = 6371.0
    p1, p2 = math.radians(a), math.radians(c)
    dp, dl = p2 - p1, math.radians(d - b)
    x = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))
dev = max(abs(hav(K["lat"], K["lon"], float(h["lat"]), float(h["lon"])) - float(h["km"])) for h in H)
if dev > 0.1:
    warn.append(f"selisih km hotel vs koordinat Ka'bah sampai {dev:.2f} km")

# setiap hotel tercakup tepat satu rute bus (kecuali 1001 di rute 14 dan 15)
seen = defaultdict(list)
for r in D["rute"]:
    for a, b in r["hotel"]:
        for c in range(a, b + 1):
            seen[c].append(r["no"])
missing = sorted(set(codes) - set(seen))
extra = sorted(set(seen) - set(codes))
dup = {c: v for c, v in seen.items() if len(v) > 1 and c != 1001}
if missing: err.append(f"hotel tanpa rute: {missing}")
if extra: err.append(f"rute menyebut hotel yang tidak ada: {extra}")
if dup: err.append(f"hotel di lebih dari satu rute: {dup}")
tids = {t["id"] for t in D["terminal"]}
for r in D["rute"]:
    if r["terminal"] not in tids:
        err.append(f"rute {r['no']}: terminal {r['terminal']} tidak ada")
    if r["kantor"] is not None and r["kantor"] not in seen:
        err.append(f"rute {r['no']}: kantor {r['kantor']} bukan hotel")

ids = {t["id"] for t in D["armuzna"]["titik"]}
for r in D["armuzna"]["ruas"]:
    if r["dari"] not in ids or r["ke"] not in ids:
        err.append(f"ruas {r['id']} memakai titik tak dikenal")
rid = {r["id"] for r in D["armuzna"]["ruas"]}
for h in D["armuzna"]["hari"]:
    for r in h["rute"]:
        if r not in rid: err.append(f"hari {h['id']}: ruas {r} tidak ada")

# ---------- Armuzna: titik asli, garis ruas, jarak sektor ----------
import hashlib, re
A = D["armuzna"]
T = {t["id"]: t for t in A["titik"]}
for k, nid in (("jamarat", "JM"), ("mina_tenda", "MN"), ("muzdalifah", "MZ"), ("arafah", "AR")):
    a, b = D["titik"].get(k), T.get(nid)
    if not a or not b: err.append(f"titik {k}/{nid} tidak ada"); continue
    if abs(a["lat"] - b["lat"]) > 1e-6 or abs(a["lon"] - b["lon"]) > 1e-6:
        err.append(f"titik {k} tidak sama dengan armuzna.titik {nid}")
for r in A["ruas"]:
    g = r.get("garis") or []
    if len(g) < 2: err.append(f"ruas {r['id']}: garis kosong"); continue
    for end, nid in ((g[0], r["dari"]), (g[-1], r["ke"])):
        if hav(end[0], end[1], T[nid]["lat"], T[nid]["lon"]) > 0.02:
            err.append(f"ruas {r['id']}: ujung garis jauh dari titik {nid}")
    kl = hav(T[r["dari"]]["lat"], T[r["dari"]]["lon"], T[r["ke"]]["lat"], T[r["ke"]]["lon"])
    if abs(kl - r["km_lurus"]) > 0.15: warn.append(f"ruas {r['id']}: km_lurus {r['km_lurus']} vs dihitung {kl:.2f}")
    if r["km_osrm"] < r["km_lurus"] - 0.05: err.append(f"ruas {r['id']}: jalan lebih pendek dari garis lurus")
# jarak tiap sektor ke titik Armuzna dihitung ulang dari pusat hotel sektor
worst = 0
for s_ in D["sektor"]:
    rows = by.get(s_["id"], [])
    if not rows: continue
    la = sum(float(r["lat"]) for r in rows) / len(rows); lo = sum(float(r["lon"]) for r in rows) / len(rows)
    for key, tk in (("jamarat_km", "jamarat"), ("mina_km", "mina_tenda"), ("muzdalifah_km", "muzdalifah"), ("arafah_km", "arafah")):
        d = hav(la, lo, D["titik"][tk]["lat"], D["titik"][tk]["lon"])
        worst = max(worst, abs(d - s_[key]))
        if abs(d - s_[key]) > 0.5: err.append(f"sektor {s_['id']}: {key} {s_[key]} vs dihitung {d:.2f}")
        elif abs(d - s_[key]) > 0.15: warn.append(f"sektor {s_['id']}: {key} {s_[key]} vs dihitung {d:.2f}")

# ---------- fasilitas kesehatan ----------
FJ = json.load(open(os.path.join(ROOT, "fasilitas-kesehatan.json"), encoding="utf-8"))
fs = FJ["fasilitas"]
if FJ["meta"]["jumlah"] != len(fs): err.append(f"fasilitas: meta.jumlah {FJ['meta']['jumlah']} ≠ {len(fs)}")
fids = [f["id"] for f in fs]
if len(fids) != len(set(fids)): err.append("fasilitas: id ganda")
BOX = {"makkah": (21.30, 21.50, 39.75, 39.95), "mina": (21.39, 21.44, 39.86, 39.91), "muzdalifah": (21.36, 21.42, 39.90, 39.96),
       "arafah": (21.32, 21.40, 39.94, 40.02), "madinah": (24.35, 24.58, 39.48, 39.75)}
for f in fs:
    for k in ("id", "nama", "jenis", "area", "lat", "lon", "status", "sumber"):
        if f.get(k) in (None, ""): err.append(f"fasilitas {f.get('id')}: {k} kosong")
    if f["jenis"] not in FJ["jenis"]: err.append(f"fasilitas {f['id']}: jenis {f['jenis']} tidak dikenal")
    if f["status"] not in FJ["status"] or f["status"] not in D["status"]: err.append(f"fasilitas {f['id']}: status {f['status']} tidak dikenal")
    if f["sumber"] not in FJ["sumber"]: err.append(f"fasilitas {f['id']}: sumber {f['sumber']} tidak dikenal")
    b = BOX.get(f["area"])
    if not b: err.append(f"fasilitas {f['id']}: area {f['area']} tidak dikenal")
    elif not (b[0] <= f["lat"] <= b[1] and b[2] <= f["lon"] <= b[3]): err.append(f"fasilitas {f['id']}: koordinat di luar kotak area {f['area']}")
    if f["sumber"] == "osm" and not f.get("osm"): err.append(f"fasilitas {f['id']}: sumber osm tanpa id osm")
for i, a in enumerate(fs):
    for b_ in fs[i + 1:]:
        if a["nama"] == b_["nama"] and hav(a["lat"], a["lon"], b_["lat"], b_["lon"]) < 0.03:
            warn.append(f"fasilitas kembar: {a['id']} dan {b_['id']}")

# ---------- privasi: tak boleh ada nomor identitas atau telepon di berkas data ----------
for n in ("peta-haji.json", "hotel-makkah-2026.csv", "fasilitas-kesehatan.json", "peta-haji.geojson", "fasilitas-kesehatan.csv", "README.md", "DATA.md"):
    fp = os.path.join(ROOT, n)
    if not os.path.exists(fp): continue
    t = open(fp, encoding="utf-8").read()
    if re.search(r"(?<![\d.])\d{16}(?![\d.])", t): err.append(f"{n}: ada angka 16 digit (mirip NIK)")
    if re.search(r"(?<!\d)(?:\+62|62|08)\d{9,12}(?!\d)", t): err.append(f"{n}: ada angka mirip nomor telepon")

# ---------- berkas turunan sudah dibuat ulang? ----------
IDX = os.path.join(ROOT, "data-index.json")
if not os.path.exists(IDX): err.append("data-index.json belum dibuat: jalankan tools/export_geojson.py")
else:
    for e in json.load(open(IDX, encoding="utf-8"))["berkas"]:
        fp = os.path.join(ROOT, e["berkas"])
        if not os.path.exists(fp): err.append(f"{e['berkas']} tidak ada"); continue
        if hashlib.sha256(open(fp, "rb").read()).hexdigest() != e["sha256"]:
            err.append(f"{e['berkas']} berubah sejak data-index.json dibuat: jalankan tools/export_geojson.py")
    if json.load(open(IDX, encoding="utf-8"))["versi"] != D["meta"]["versi"]: err.append("versi data-index.json ≠ peta-haji.json")

print(f"{len(H)} hotel · {len(D['sektor'])} sektor · {len(D['rute'])} rute · versi {D['meta']['versi']}")
print(f"selisih maksimum km tersimpan vs dihitung: {dev:.3f} km")
print(f"{len(fs)} fasilitas kesehatan · selisih maksimum jarak sektor ke Armuzna: {worst:.3f} km")
for w in warn: print("PERINGATAN:", w)
for e in err: print("SALAH:", e)
sys.exit(1 if err else 0)
