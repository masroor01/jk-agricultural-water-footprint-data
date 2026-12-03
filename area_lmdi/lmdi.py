#!/usr/bin/env python3
"""Area-based LMDI-I (additive) decomposition of the change in crop water footprint:
   WF_ic = F_ic * A * (A_i / A) * (Q_i / A_i)  ->  activity (total area) + structure (area shares) + yield [+ water intensity = 0 for fixed factors].
Inputs: digest_area_production.csv (Digest of Statistics 2022-23), ../data_package/water_footprint_factors_m3_per_t.csv
Outputs: lmdi_effects.csv, lmdi_crop_effects.csv, lmdi_results.json, data_impact.csv"""
import json
import numpy as np, pandas as pd
D = pd.read_csv("digest_area_production.csv")
F = pd.read_csv("../data_package/water_footprint_factors_m3_per_t.csv").set_index("crop")
COL = ["green", "blue", "grey"]
FIELD6 = ["Rice", "Maize", "Wheat", "Other cereals", "Pulses", "Oilseeds"]
HORT = ["Apple", "Pear", "Apricot", "Peach", "Plum", "Cherry", "Citrus", "Mango", "Walnut"]
ALL = FIELD6 + HORT

def get(crop, yr, what):
    yrs = [yr] if isinstance(yr, str) else list(yr)               # a tuple of years = mean of those years (3-year means)
    r = D[(D.crop == crop) & (D.year.isin(yrs))]
    return float(r[what].mean()) if len(r) == len(yrs) else np.nan
def L(a, b):
    return a if np.isclose(a, b) else (b - a) / (np.log(b) - np.log(a))

def lmdi(t0, t1, crops, colours=COL):
    A0 = np.array([get(k, t0, "area_kha") * 1e3 for k in crops]); A1 = np.array([get(k, t1, "area_kha") * 1e3 for k in crops])   # ha
    Q0 = np.array([get(k, t0, "production_kt") * 1e3 for k in crops]); Q1 = np.array([get(k, t1, "production_kt") * 1e3 for k in crops])  # t
    assert not (np.isnan(A0).any() or np.isnan(A1).any() or np.isnan(Q0).any() or np.isnan(Q1).any()), (t0, t1)
    assert (A0 > 0).all() and (A1 > 0).all() and (Q0 > 0).all() and (Q1 > 0).all(), (t0, t1, crops)
    S0, S1 = A0 / A0.sum(), A1 / A1.sum(); Y0, Y1 = Q0 / A0, Q1 / A1
    out = {}; per = {}
    for c in colours:
        f = np.array([F.loc[k, c] for k in crops]); W0, W1 = f * Q0, f * Q1
        keep = (W0 > 0) & (W1 > 0)                                              # zero-factor crops contribute nothing
        l = np.array([L(a, b) if k else 0 for a, b, k in zip(W0, W1, keep)])
        act = l * np.log(A1.sum() / A0.sum()); stru = l * np.log(S1 / S0); yld = l * np.log(Y1 / Y0)
        out[c] = dict(dWF=float((W1 - W0).sum()), activity=float(act.sum()), structure=float(stru.sum()), yield_=float(yld.sum()),
                      intensity=0.0, check=float((W1 - W0).sum() - act.sum() - stru.sum() - yld.sum()))
        per[c] = pd.DataFrame(dict(crop=crops, dWF=W1 - W0, activity=act, structure=stru, yield_=yld, area_t0_kha=A0 / 1e3, area_t1_kha=A1 / 1e3,
                                   yield_t0=Y0, yield_t1=Y1, share_t0=S0, share_t1=S1))
    out["total"] = {k: sum(out[c][k] for c in colours) for k in out["green"]}
    per["total"] = per["green"].copy()
    for k in ["dWF", "activity", "structure", "yield_"]:
        per["total"][k] = sum(per[c][k] for c in colours)
    return out, per

windows = [("2010-11", "2020-21", ALL, "All 15 crops with area, 2010-11 to 2020-21"),
           ("2004-05", "2022-23", ALL, "All 15 crops with area, 2004-05 to 2022-23 (longest span)"),
           ("1980-81", "2020-21", FIELD6, "Field crops (6 groups), 1980-81 to 2020-21"),
           ("1980-81", "1990-91", FIELD6, "Field crops, 1980-81 to 1990-91"), ("1990-91", "2000-01", FIELD6, "Field crops, 1990-91 to 2000-01"),
           ("2000-01", "2010-11", FIELD6, "Field crops, 2000-01 to 2010-11"), ("2010-11", "2020-21", FIELD6, "Field crops, 2010-11 to 2020-21"),
           ("2010-11", "2020-21", HORT, "Horticulture (9 crops), 2010-11 to 2020-21"),
           (("2009-10", "2010-11", "2011-12"), ("2019-20", "2020-21", "2021-22"), ALL, "3-year means centred on 2010-11 and 2020-21, 15 crops"),
           (("2004-05", "2005-06", "2006-07"), ("2020-21", "2021-22", "2022-23"), ALL, "3-year means 2004-07 and 2020-23, 15 crops"),
           (("2009-10", "2010-11", "2011-12"), ("2019-20", "2020-21", "2021-22"), FIELD6, "3-year means centred on 2010-11 and 2020-21, field crops"),
           (("2009-10", "2010-11", "2011-12"), ("2019-20", "2020-21", "2021-22"), HORT, "3-year means centred on 2010-11 and 2020-21, horticulture")]
rows, R, crop_rows = [], {}, []
for t0, t1, crops, lab in windows:
    out, per = lmdi(t0, t1, crops)
    for c in COL + ["total"]:
        o = out[c]; d = o["dWF"]
        rows.append(dict(window=lab, colour=c, dWF_bn_m3=d / 1e9, activity_bn_m3=o["activity"] / 1e9, structure_bn_m3=o["structure"] / 1e9, yield_bn_m3=o["yield_"] / 1e9,
                         activity_pct=100 * o["activity"] / d, structure_pct=100 * o["structure"] / d, yield_pct=100 * o["yield_"] / d, check_m3=o["check"]))
    R[lab] = out["total"]
    if lab.startswith("All 15 crops with area, 2010") or lab.startswith("Field crops (6 groups)") or lab.startswith("3-year means"):
        p = per["total"].copy(); p.insert(0, "window", lab); crop_rows.append(p)
pd.DataFrame(rows).to_csv("lmdi_effects.csv", index=False, float_format="%.4f")
pd.concat(crop_rows).to_csv("lmdi_crop_effects.csv", index=False, float_format="%.4f")

# impact of using Digest 2020-21 instead of the manuscript's 2020-21 column (same factors)
ms = pd.read_csv("../data_package/crop_year_production_and_wf.csv")
imp = []
for k in ALL:
    ft = F.loc[k, "total"]
    m20 = ms[(ms.crop == k) & (ms.year == "2020-21")].production_000t.iloc[0]; d20 = get(k, "2020-21", "production_kt")
    imp.append(dict(crop=k, manuscript_2020_21_kt=m20, digest_2020_21_kt=d20, diff_pct=100 * (d20 / m20 - 1), wf_manuscript_bn=m20 * 1e3 * ft / 1e9, wf_digest_bn=d20 * 1e3 * ft / 1e9))
imp = pd.DataFrame(imp); imp.to_csv("data_impact.csv", index=False, float_format="%.3f")
R["impact_total_15_crops_bn"] = dict(manuscript=float(imp.wf_manuscript_bn.sum()), digest=float(imp.wf_digest_bn.sum()))
json.dump(R, open("lmdi_results.json", "w"), indent=1)
pd.set_option("display.width", 250, "display.max_columns", 30)
x = pd.DataFrame(rows); print(x[x.colour.isin(["total", "blue"])].round(3).to_string()); print(imp.round(2).to_string()); print(R["impact_total_15_crops_bn"])
