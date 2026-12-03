#!/usr/bin/env python3
"""Compare manuscript production (kt) with Digest of Statistics 2022-23 values: which Digest year does each manuscript entry match?"""
import pandas as pd, numpy as np
m = pd.read_csv("../data_package/crop_year_production_and_wf.csv")[["crop", "year", "production_000t"]]
g = pd.read_csv("digest_area_production.csv").dropna(subset=["production_kt"])
rows = []
for r in m.itertuples():
    if r.year == "1960-61" or r.production_000t == 0: continue
    gg = g[g.crop == r.crop]
    if gg.empty: continue
    same = gg[gg.year == r.year]
    d_same = float(same.production_kt.iloc[0]) if len(same) else np.nan
    tol = max(0.06, 0.006 * r.production_000t)               # tabulated precision (0.1 kt) or 0.6 %
    hit = gg[(gg.production_kt - r.production_000t).abs() <= tol]
    rows.append(dict(crop=r.crop, label=r.year, manuscript_kt=r.production_000t, digest_same_year_kt=d_same,
                     matches_label=bool(abs(d_same - r.production_000t) <= tol) if not np.isnan(d_same) else None,
                     digest_years_matching=", ".join(hit.year)))
o = pd.DataFrame(rows); o.to_csv("reconciliation_manuscript_vs_digest.csv", index=False)
pd.set_option("display.width", 250, "display.max_rows", 300)
print(o[o.label.isin(["1970-71", "2020-21"])].to_string())
print("\nlabel match rate for 1980-81..2010-11:", o[o.label.isin(["1980-81", "1990-91", "2000-01", "2010-11"])].matches_label.mean())
print(o[(o.label.isin(["1980-81", "1990-91", "2000-01", "2010-11"])) & (o.matches_label == False)].to_string())
