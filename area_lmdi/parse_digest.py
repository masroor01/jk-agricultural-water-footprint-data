#!/usr/bin/env python3
"""Extract area and production series from the J&K Digest of Statistics 2022-23 (page text already extracted to JSON).
Outputs digest_area_production.csv (crop, year, area_kha, production_kt, source pages)."""
import json, re, sys, os
import pandas as pd
DIG = sys.argv[1] if len(sys.argv) > 1 else "d2223.json"
P = json.load(open(DIG))
NUM = re.compile(r"^-?\d+(\.\d+)?\*?$")
def val(tok):
    t = tok.rstrip("*")
    if t in ("Neg", "Neg.", "-", "_", "N.A", "NA"): return 0.0
    return float(t) if NUM.match(tok) else None
def rows(page):
    out = {}
    for l in P[page - 1].split("\n"):
        m = re.match(r"^\d+\s+(\d{4}-\d{2})\s+(.*)$", l.strip())
        if not m: continue
        toks = m.group(2).split(); v = [val(t) for t in toks]
        if any(x is None for x in v): continue
        out[m.group(1)] = v
    return out
# area, '000 ha: p116 (food crops) p117 (non-food), p140 (horticulture)
a116, a117, a140 = rows(116), rows(117), rows(140)
# production: p120/p121 in '000 quintals (=0.1 kt); p143 horticulture in '000 MT
p120, p121, p143 = rows(120), rows(121), rows(143)
recs = []
def add(crop, yr, area, prod, pages):
    recs.append(dict(crop=crop, year=yr, area_kha=area, production_kt=prod, pages=pages))
for yr, v in a116.items():
    if len(v) != 13: continue
    paddy, jowar, bajra, maize, wheat, barley, mill, pulses, sug, cond, fv, other, tot = v
    oil = a117.get(yr, [None])[0]
    pr = p120.get(yr); pr2 = p121.get(yr)
    add("Rice", yr, paddy, pr[0] / 10 if pr else None, "area p116; prod p120")
    add("Maize", yr, maize, pr[1] / 10 if pr else None, "area p116; prod p120")
    add("Wheat", yr, wheat, pr[2] / 10 if pr else None, "area p116; prod p120")
    add("Other cereals", yr, jowar + bajra + barley + mill, pr[3] / 10 if pr else None, "area p116 (jowar+bajra+barley+millets); prod p120")
    add("Pulses", yr, pulses, pr[4] / 10 if pr else None, "area p116; prod p120")
    add("Oilseeds", yr, oil, pr2[4] / 10 if pr2 and len(pr2) > 4 else None, "area p117; prod p121")
    add("Potatoes", yr, None, pr2[1] / 10 if pr2 else None, "production only (area not reported separately); p121")
    add("Sugarcane", yr, sug, pr2[0] / 10 if pr2 else None, "area p116; prod p121")
    add("Chilies", yr, None, pr2[2] / 10 if pr2 else None, "production only; p121")
    add("Cotton", yr, None, pr2[5] / 10 if pr2 and len(pr2) > 5 else None, "production only; p121")
    add("Tobacco", yr, None, pr2[6] / 10 if pr2 and len(pr2) > 6 else None, "production only; p121")
HN = ["Apple", "Pear", "Apricot", "Peach", "Plum", "Cherry", "Citrus", "Mango", "Ber", "Other fresh fruits", "Total fresh fruits", "Walnut", "Almonds", "Other dry fruits", "Total dry fruits", "All fruits"]
for yr, v in a140.items():
    if len(v) != 16: continue
    pv = p143.get(yr)
    for i, k in enumerate(HN):
        if k in ("Apple", "Pear", "Apricot", "Peach", "Plum", "Cherry", "Citrus", "Mango", "Walnut", "Almonds"):
            add(k, yr, v[i], pv[i] if pv and len(pv) == 16 else None, "area p140; prod p143")
df = pd.DataFrame(recs)
df.to_csv("digest_area_production.csv", index=False)
print(df.groupby("crop").agg(n=("year", "count"), first=("year", "min"), last=("year", "max")).to_string())
print(df[(df.crop.isin(["Rice", "Apple", "Walnut"])) & (df.year.isin(["1980-81", "2010-11", "2020-21", "2019-20"]))].to_string())
