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

print(f"{len(H)} hotel · {len(D['sektor'])} sektor · {len(D['rute'])} rute · versi {D['meta']['versi']}")
print(f"selisih maksimum km tersimpan vs dihitung: {dev:.3f} km")
for w in warn: print("PERINGATAN:", w)
for e in err: print("SALAH:", e)
sys.exit(1 if err else 0)
