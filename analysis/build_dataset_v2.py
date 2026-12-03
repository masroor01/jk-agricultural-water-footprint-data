#!/usr/bin/env python3
"""Digest-consistent dataset (v2): production by crop for 1980-81, 1990-91, 2000-01, 2010-11, 2020-21.
Rule: where the Digest of Statistics 2022-23 reports the crop for the labelled year, the Digest value is used;
otherwise the authors' earlier compilation is kept and flagged. WF = production x pooled factor (m3/t)."""
import pandas as pd, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__))
OLD = pd.read_csv(os.path.join(HERE, "..", "data_package", "crop_year_production_and_wf.csv"))     # v1 (manuscript-as-submitted, units corrected)
FAC = pd.read_csv(os.path.join(HERE, "..", "data_package", "water_footprint_factors_m3_per_t.csv")).set_index("crop")
DG = pd.read_csv(os.path.join(HERE, "..", "area_lmdi", "digest_area_production.csv"))
YEARS = ["1980-81", "1990-91", "2000-01", "2010-11", "2020-21"]
rows = []
for crop in OLD.crop.unique():
    for y in YEARS:
        old = float(OLD[(OLD.crop == crop) & (OLD.year == y)].production_000t.iloc[0])
        g = DG[(DG.crop == crop) & (DG.year == y)].production_kt.dropna()
        if len(g):
            q, src = float(g.iloc[0]), "Digest of Statistics 2022-23"
        elif old > 0 or y >= "2010-11":
            q, src = old, "Authors' compilation (not in Digest; unverified)"
        else:
            q, src = old, "Not recorded / zero in authors' compilation"
        rows.append(dict(crop=crop, year=y, production_000t=round(q, 4), source=src, v1_production_000t=old))
d = pd.DataFrame(rows)
for c in ["green", "blue", "grey", "total"]:
    d[f"wf_{c}_m3"] = d.apply(lambda r: r.production_000t * 1000 * float(FAC.loc[r.crop, c]) if not np.isnan(FAC.loc[r.crop, c]) else 0.0, axis=1)
d["component_sum_minus_total_m3"] = d.wf_green_m3 + d.wf_blue_m3 + d.wf_grey_m3 - d.wf_total_m3
d.to_csv(os.path.join(HERE, "..", "data_package", "crop_year_production_and_wf_v2.csv"), index=False)
chg = d[(d.production_000t - d.v1_production_000t).abs() > 0.06]
chg.to_csv(os.path.join(HERE, "..", "data_package", "v2_changes_vs_v1.csv"), index=False)
print(d.groupby("source").size()); print(chg[["crop", "year", "v1_production_000t", "production_000t", "source"]].to_string())
print(d.groupby("year").wf_total_m3.sum() / 1e9)
