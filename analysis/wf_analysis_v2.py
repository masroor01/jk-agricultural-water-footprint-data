#!/usr/bin/env python3
"""
Digest-consistent re-analysis (v2) of the Jammu & Kashmir crop water footprint, 1980-81 to 2020-21.
Inputs (../data_package/): crop_year_production_and_wf_v2.csv, water_footprint_factors_m3_per_t.csv; ../area_lmdi/digest_area_production.csv (annual series)
Outputs: ./results_v2/*.csv, results.json
"""
import itertools, json, os
import numpy as np, pandas as pd
from scipy import stats
import pymannkendall as pymk

HERE = os.path.dirname(os.path.abspath(__file__))
PK = os.path.join(HERE, "..", "data_package"); OUT = os.path.join(HERE, "results_v2"); os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(20261203)
YEARS = ["1980-81", "1990-91", "2000-01", "2010-11", "2020-21"]; YNUM = np.array([1980, 1990, 2000, 2010, 2020])
T0, T1 = YEARS[0], YEARS[-1]
COL = ["green", "blue", "grey"]
HORT = ["Apple", "Pear", "Cherry", "Walnut", "Peach", "Plum", "Apricot", "Mango", "Grapes", "Citrus", "Guava"]
R = {}

d = pd.read_csv(os.path.join(PK, "crop_year_production_and_wf_v2.csv"))
Q = d.pivot(index="crop", columns="year", values="production_000t")[YEARS] * 1000.0               # tonnes
W = {c: d.pivot(index="crop", columns="year", values=f"wf_{c}_m3")[YEARS] for c in COL + ["total"]}
SRC = d.pivot(index="crop", columns="year", values="source")[YEARS]
F = pd.read_csv(os.path.join(PK, "water_footprint_factors_m3_per_t.csv")).set_index("crop").loc[Q.index]
crops = list(Q.index)
incl = [k for k in crops if F.loc[k, "total"] > 0]; excl = [k for k in crops if k not in incl]
R["included_crops"], R["excluded_crops"], R["n_included"] = incl, excl, len(incl)
cov = {y: float(Q.loc[incl, y].sum() / Q[y].sum()) for y in YEARS}; R["coverage"] = cov; R["coverage_2020"] = cov[T1]
R["share_of_records_from_digest"] = float(((SRC.loc[incl] == "Digest of Statistics 2022-23") & (Q.loc[incl] > 0)).sum().sum() / (Q.loc[incl] > 0).sum().sum())
R["unverified_records"] = [f"{k} {y}" for k in incl for y in YEARS if SRC.loc[k, y].startswith("Authors") and Q.loc[k, y] > 0]
unv = pd.DataFrame({y: [W["total"].loc[k, y] if SRC.loc[k, y].startswith("Authors") else 0 for k in incl] for y in YEARS}, index=incl).sum()
R["unverified_wf_share_pct"] = {y: float(100 * unv[y] / W["total"].loc[incl, y].sum()) for y in YEARS}

tot = {c: W[c].loc[incl].sum() for c in COL + ["total"]}
pd.DataFrame(tot).assign(production_t=Q.loc[incl].sum()).to_csv(f"{OUT}/totals_included_crops.csv", float_format="%.0f")
R["total_wf_bn_m3"] = {y: float(tot["total"][y] / 1e9) for y in YEARS}
R["colour_wf_bn_m3"] = {c: {y: float(tot[c][y] / 1e9) for y in YEARS} for c in COL}
R["colour_share_pct"] = {c: {y: float(100 * tot[c][y] / tot["total"][y]) for y in YEARS} for c in COL}
R["growth_pct"] = {c: float(100 * (tot[c][T1] / tot[c][T0] - 1)) for c in COL + ["total"]}
R["growth_pct_2010_2020"] = {c: float(100 * (tot[c]["2020-21"] / tot[c]["2010-11"] - 1)) for c in COL + ["total"]}
R["production_growth_pct"] = float(100 * (Q.loc[incl, T1].sum() / Q.loc[incl, T0].sum() - 1))
R["production_growth_pct_2010_2020"] = float(100 * (Q.loc[incl, "2020-21"].sum() / Q.loc[incl, "2010-11"].sum() - 1))
dd = tot["total"].diff() / 1e9; R["largest_decade_increase_bn"] = float(dd.max()); R["largest_decade_label"] = str(dd.idxmax())

# ------------------------------------------------------------ decomposition (exact: WF = Q x F)
def decompose(t0, t1, col, Fm=None, crops_=None, Qm=None):
    crops_ = crops_ or incl; Fm = F if Fm is None else Fm; Qm = Q if Qm is None else Qm
    q0, q1 = Qm.loc[crops_, t0], Qm.loc[crops_, t1]; P0, P1 = q0.sum(), q1.sum(); s0, s1 = q0 / P0, q1 / P1
    f = Fm.loc[crops_, col]; sc = f * (s0 + s1) / 2 * (P1 - P0); mx = f * (s1 - s0) * (P0 + P1) / 2
    dW = (q1 * f).sum() - (q0 * f).sum()
    return dict(dWF=dW, scale=sc.sum(), mix=mx.sum(), resid=dW - sc.sum() - mx.sum(), scale_i=sc, mix_i=mx)
periods = [(T0, T1), ("1980-81", "1990-91"), ("1990-91", "2000-01"), ("2000-01", "2010-11"), ("2010-11", "2020-21")]
rows = []
for t0, t1 in periods:
    for c in COL + ["total"]:
        parts = [decompose(t0, t1, k) for k in COL] if c == "total" else [decompose(t0, t1, c)]
        r = {k: sum(p[k] for p in parts) for k in ["dWF", "scale", "mix", "resid"]}
        rows.append(dict(period=f"{t0}->{t1}", component=c, dWF_bn_m3=r["dWF"] / 1e9, scale_bn_m3=r["scale"] / 1e9, mix_bn_m3=r["mix"] / 1e9,
                         scale_pct=100 * r["scale"] / r["dWF"], mix_pct=100 * r["mix"] / r["dWF"], resid_pct=100 * r["resid"] / r["dWF"]))
dec = pd.DataFrame(rows); dec.to_csv(f"{OUT}/decomposition_by_colour_and_period.csv", index=False, float_format="%.4f")
R["decomposition"] = {f"{r.period}|{r.component}": {k: float(getattr(r, k)) for k in ["dWF_bn_m3", "scale_bn_m3", "mix_bn_m3", "scale_pct", "mix_pct", "resid_pct"]} for r in dec.itertuples()}
rows = []
for k in incl:
    row = dict(crop=k, group="Horticulture" if k in HORT else "Field crops", share_t0_pct=100 * Q.loc[k, T0] / Q.loc[incl, T0].sum(), share_t1_pct=100 * Q.loc[k, T1] / Q.loc[incl, T1].sum())
    for c in COL + ["total"]: row[f"dWF_{c}_bn_m3"] = (W[c].loc[k, T1] - W[c].loc[k, T0]) / 1e9
    for c in COL: row[f"mix_{c}_bn_m3"] = decompose(T0, T1, c)["mix_i"][k] / 1e9
    row["mix_total_bn_m3"] = sum(row[f"mix_{c}_bn_m3"] for c in COL); rows.append(row)
cc = pd.DataFrame(rows).sort_values("dWF_total_bn_m3", ascending=False); cc.to_csv(f"{OUT}/crop_contributions.csv", index=False, float_format="%.5f")
grp = cc.groupby("group")[[f"dWF_{c}_bn_m3" for c in COL + ["total"]]].sum()
R["group_contrib_pct"] = {c: {g: float(100 * grp.loc[g, f"dWF_{c}_bn_m3"] / grp[f"dWF_{c}_bn_m3"].sum()) for g in grp.index} for c in COL + ["total"]}
R["group_contrib_bn"] = {c: {g: float(grp.loc[g, f"dWF_{c}_bn_m3"]) for g in grp.index} for c in COL + ["total"]}
R["top_crops_dWF_total_pct"] = {r.crop: float(100 * r.dWF_total_bn_m3 / cc.dWF_total_bn_m3.sum()) for r in cc.head(6).itertuples()}
fr0, fr1 = Q.loc[HORT, T0].sum(), Q.loc[HORT, T1].sum()
R["hort_share_production_pct"] = {T0: float(100 * fr0 / Q.loc[incl, T0].sum()), T1: float(100 * fr1 / Q.loc[incl, T1].sum())}
R["hort_share_of_production_increase_pct"] = float(100 * (fr1 - fr0) / (Q.loc[incl, T1].sum() - Q.loc[incl, T0].sum()))
FIELD_INC = [k for k in incl if k not in HORT]
for g, ks in [("field", FIELD_INC), ("horticulture", [k for k in HORT if k in incl])]:
    for y in (T0, T1): R[f"mean_factor_{g}_{y}"] = float((Q.loc[ks, y] * F.loc[ks, "total"]).sum() / Q.loc[ks, y].sum())
R["rice_wf_pct"] = float(100 * (W["total"].loc["Rice", T1] / W["total"].loc["Rice", T0] - 1))
R["apple_walnut_share_of_dWF_pct"] = float(100 * cc.set_index("crop").loc[["Apple", "Walnut"], "dWF_total_bn_m3"].sum() / cc.dWF_total_bn_m3.sum())

# 3-year-mean robustness for the last decade (annual Digest series)
DG = pd.read_csv(os.path.join(HERE, "..", "area_lmdi", "digest_area_production.csv"))
ANN = [k for k in incl if k not in ("Grapes", "Guava", "Cotton", "Tobacco")]  # complete annual Digest production 2004-05..2022-23
def ann(k, yrs): g = DG[(DG.crop == k) & DG.year.isin(yrs)].production_kt; return g.mean() * 1000 if len(g) == len(yrs) else np.nan
Q3 = pd.DataFrame({"m10": [ann(k, ["2009-10", "2010-11", "2011-12"]) for k in ANN], "m20": [ann(k, ["2019-20", "2020-21", "2021-22"]) for k in ANN]}, index=ANN)
Q3 = Q3.dropna(); a3 = Q3.index.tolist()
def dec3(col):
    return decompose("m10", "m20", col, crops_=a3, Qm=Q3)
r3 = {c: dec3(c) for c in COL}; d3 = sum(r3[c]["dWF"] for c in COL)
R["three_year_means_2010_2020"] = dict(n_crops=len(a3), dWF_bn=float(d3 / 1e9), scale_pct=float(100 * sum(r3[c]["scale"] for c in COL) / d3),
                                       mix_pct=float(100 * sum(r3[c]["mix"] for c in COL) / d3),
                                       wf_m10_bn=float(sum((Q3.m10 * F.loc[a3, c]).sum() for c in COL) / 1e9), wf_m20_bn=float(sum((Q3.m20 * F.loc[a3, c]).sum() for c in COL) / 1e9))
R["three_year_means_2010_2020"]["growth_pct"] = float(100 * (R["three_year_means_2010_2020"]["wf_m20_bn"] / R["three_year_means_2010_2020"]["wf_m10_bn"] - 1))

# ------------------------------------------------------------ Mann-Kendall: exact (decadal) and annual (Digest, 2004-05 to 2022-23)
def mk_S(y): n = len(y); return sum(np.sign(y[j] - y[i]) for i in range(n) for j in range(i + 1, n))
def mk_exact(y):
    y = np.asarray(y, float); n = len(y); S = mk_S(y); c = t = 0
    for p in itertools.permutations(range(n)):
        t += 1; c += abs(mk_S(y[list(p)])) >= abs(S)
    return S, c / t
def holm(p):
    p = np.asarray(p); o = np.argsort(p); m = len(p); a = np.empty(m); run = 0
    for r, i in enumerate(o): run = max(run, (m - r) * p[i]); a[i] = min(1, run)
    return a
def bh(p):
    p = np.asarray(p); o = np.argsort(p); m = len(p); a = np.empty(m); run = 1
    for r in range(m - 1, -1, -1): i = o[r]; run = min(run, p[i] * m / (r + 1)); a[i] = run
    return a
def trend_exact(y, x):
    S, p = mk_exact(y); sl, ic, lo, hi = stats.theilslopes(y, x, 0.95); return dict(n=len(y), S=int(S), p_exact=p, sen=sl, sen_lo=lo, sen_hi=hi)
x = YNUM; rows = [dict(series=f"Total ({len(incl)} crops)", family="total", **trend_exact(tot["total"].values / 1e6, x))]
for c in COL: rows.append(dict(series=f"Total {c}", family="colour", **trend_exact(tot[c].values / 1e6, x)))
for k in incl:
    y = W["total"].loc[k].values / 1e6
    if Q.loc[k].min() > 0: rows.append(dict(series=k, family="crop", **trend_exact(y, x)))
T5 = pd.DataFrame(rows); m = T5.family == "crop"
T5.loc[m, "p_holm"] = holm(T5.loc[m, "p_exact"].values); T5.loc[m, "q_bh"] = bh(T5.loc[m, "p_exact"].values)
T5.to_csv(f"{OUT}/mann_kendall_decadal_n5.csv", index=False, float_format="%.5f"); R["mk_decadal"] = T5.set_index("series").to_dict("index")
R["mk_exact_p_floor_n5"] = 2 / 120
R["crops_not_tested_decadal"] = [k for k in incl if k not in set(T5[T5.family == "crop"].series)]
# annual series 2004-05..2022-23
yrs_a = sorted(DG[(DG.crop == "Apple")].year.unique()); xa = np.arange(len(yrs_a))
def annual_wf(k, c="total"): return np.array([DG[(DG.crop == k) & (DG.year == y)].production_kt.iloc[0] * 1000 * F.loc[k, c] for y in yrs_a])
rows = []
def annual_trend(y, lab, fam):
    o = pymk.original_test(y); h = pymk.hamed_rao_modification_test(y)
    sl, ic, lo, hi = stats.theilslopes(y, xa, 0.95)
    return dict(series=lab, family=fam, n=len(y), S=int(o.s), p_mk=float(o.p), p_hamed_rao=float(h.p), sen_per_yr=float(sl), sen_lo=float(lo), sen_hi=float(hi),
                mean_level=float(np.mean(y)), sen_pct_of_mean=float(100 * sl / np.mean(y)))
rows.append(annual_trend(sum(annual_wf(k) for k in ANN) / 1e6, f"Total ({len(ANN)} crops)", "total"))
for c in COL: rows.append(annual_trend(sum(annual_wf(k, c) for k in ANN) / 1e6, f"Total {c}", "colour"))
for k in ANN: rows.append(annual_trend(annual_wf(k) / 1e6, k, "crop"))
TA = pd.DataFrame(rows); m = TA.family == "crop"
TA.loc[m, "p_holm"] = holm(TA.loc[m, "p_hamed_rao"].values); TA.loc[m, "q_bh"] = bh(TA.loc[m, "p_hamed_rao"].values)
TA.to_csv(f"{OUT}/mann_kendall_annual_2004_2022.csv", index=False, float_format="%.5f"); R["mk_annual"] = TA.set_index("series").to_dict("index")
R["annual_n_crops"] = len(ANN); R["annual_years"] = [yrs_a[0], yrs_a[-1]]; R["annual_n"] = len(yrs_a); R["annual_crops"] = ANN
ann_tot = pd.DataFrame({c: sum(annual_wf(k, c) for k in ANN) / 1e9 for c in COL}, index=yrs_a); ann_tot["total"] = ann_tot.sum(axis=1); ann_tot.to_csv(f"{OUT}/annual_wf_16_crops_bn_m3.csv", float_format="%.4f")
R["annual_coverage_of_total_wf_2020_pct"] = float(100 * ann_tot.loc["2020-21", "total"] * 1e9 / tot["total"]["2020-21"])

# ------------------------------------------------------------ concentration / priorities
def gini(v): v = np.sort(np.asarray(v, float)); n = len(v); i = np.arange(1, n + 1); return float(2 * (i * v).sum() / (n * v.sum()) - (n + 1) / n)
pri = {}
for c in COL + ["total"]:
    s = W[c].loc[incl, T1].sort_values(ascending=False); sh = 100 * s / s.sum()
    pri[c] = dict(top=[(k, float(sh[k])) for k in sh.index[:6]], cum4=float(sh.iloc[:4].sum()), n_nonzero=int((s > 0).sum()), gini=gini(s[s > 0].values))
R["priority_2020"] = pri
R["gini_2020_all23"] = gini(W["total"][T1].values)
R["factor_basis"] = "Mekonnen & Hoekstra (2010) Report 47 Vol. 2 Appendix II: Jammu and Kashmir state values, mapped (analysis/make_factors_India_RM47.py)"
R["oilseeds_vs_wheat_2020_bn"] = {"oilseeds": float(W["total"].loc["Oilseeds", T1] / 1e9), "wheat": float(W["total"].loc["Wheat", T1] / 1e9)}
R["rice_share_of_blue_2020_pct"] = float(100 * W["blue"].loc["Rice", T1] / tot["blue"][T1])
R["blue_wf_bn"] = {T0: float(tot["blue"][T0] / 1e9), T1: float(tot["blue"][T1] / 1e9)}

# ------------------------------------------------------------ sensitivity
def mix_pct(Fm=None, crops_=None, t0=T0, t1=T1):
    dW = mm = ss = 0
    for c in COL: r = decompose(t0, t1, c, Fm, crops_); dW += r["dWF"]; mm += r["mix"]; ss += r["scale"]
    return 100 * mm / dW, 100 * ss / dW
def growth(Fm, crops_=None):
    crops_ = crops_ or incl
    a = sum((Q.loc[crops_, T0] * Fm.loc[crops_, c]).sum() for c in COL); b = sum((Q.loc[crops_, T1] * Fm.loc[crops_, c]).sum() for c in COL); return 100 * (b / a - 1)
def scaled(F0, mult):
    G = F0.copy()
    for k, v in mult.items(): G.loc[k, COL] = G.loc[k, COL] * v
    return G
base_mix, base_scale = mix_pct()
sens = [dict(scenario="Baseline (J&K state-level factors, M&H 2010 Report 47)", mix_pct=base_mix, scale_pct=base_scale, growth_pct=growth(F))]
# alternative factor set: the authors' earlier factors (provenance not documented; 20 crops, sugarcane/chilies/almonds have none)
FL = pd.read_csv(os.path.join(PK, "water_footprint_factors_legacy_m3_per_t.csv")).set_index("crop").loc[Q.index]; incl_l = [k for k in crops if FL.loc[k, "total"] > 0]
mm_ = sum(decompose(T0, T1, c, FL, incl_l)["mix"] for c in COL); ss_ = sum(decompose(T0, T1, c, FL, incl_l)["scale"] for c in COL); dd_l = sum(decompose(T0, T1, c, FL, incl_l)["dWF"] for c in COL)
sens.append(dict(scenario="Earlier factors (20 crops)", mix_pct=100 * mm_ / dd_l, scale_pct=100 * ss_ / dd_l, growth_pct=growth(FL, incl_l)))
R["legacy_factors"] = {c: dict(zip(["dWF_bn", "scale_pct", "mix_pct"], [float(decompose(T0, T1, c, FL, incl_l)["dWF"] / 1e9), float(100 * decompose(T0, T1, c, FL, incl_l)["scale"] / decompose(T0, T1, c, FL, incl_l)["dWF"]), float(100 * decompose(T0, T1, c, FL, incl_l)["mix"] / decompose(T0, T1, c, FL, incl_l)["dWF"])])) for c in COL}
# alternative factor sets (all 23 crops): India national averages (M&H 2010 Report 47) and global averages (M&H 2011); the J&K state values of Report 47 are the baseline
R["alt_factor_sets"] = {}
for nm, fn in [("India national-average factors (M&H 2010, Report 47)", "IndiaRM47"), ("Global-average factors (M&H 2011)", "MH2011_global")]:
    FA = pd.read_csv(os.path.join(PK, f"water_footprint_factors_{fn}_m3_per_t.csv")).set_index("crop").loc[Q.index]
    dd = {c: decompose(T0, T1, c, FA, incl) for c in COL}; tot = sum(dd[c]["dWF"] for c in COL)
    sens.append(dict(scenario=nm, mix_pct=100 * sum(dd[c]["mix"] for c in COL) / tot, scale_pct=100 * sum(dd[c]["scale"] for c in COL) / tot, growth_pct=growth(FA, incl)))
    bl = (Q.loc[incl, T1] * FA.loc[incl, "blue"]); bl = (100 * bl / bl.sum()).sort_values(ascending=False)
    b0 = (Q.loc[incl, T0] * FA.loc[incl, "blue"]).sum(); b1 = (Q.loc[incl, T1] * FA.loc[incl, "blue"]).sum()
    w0 = sum((Q.loc[incl, T0] * FA.loc[incl, c]).sum() for c in COL); w1 = sum((Q.loc[incl, T1] * FA.loc[incl, c]).sum() for c in COL)
    R["alt_factor_sets"][nm] = dict(wf0_bn=float(w0 / 1e9), wf1_bn=float(w1 / 1e9), blue_share0_pct=float(100 * b0 / w0), blue_share1_pct=float(100 * b1 / w1), blue_growth_pct=float(100 * (b1 / b0 - 1)),
        colour={c: dict(dWF_bn=float(dd[c]["dWF"] / 1e9), scale_pct=float(100 * dd[c]["scale"] / dd[c]["dWF"]), mix_pct=float(100 * dd[c]["mix"] / dd[c]["dWF"])) for c in COL},
        top_blue_2020=[(k, float(v)) for k, v in bl.head(4).items()])
for k in ["Rice", "Maize", "Wheat", "Apple", "Walnut", "Oilseeds"]:
    for mult in (0.5, 1.5):
        G = scaled(F, {k: mult}); mm_, ss_ = mix_pct(G); sens.append(dict(scenario=f"{k} factor x{mult}", mix_pct=mm_, scale_pct=ss_, growth_pct=growth(G)))
def decomp3(r_by2020, which):
    def Ft(y):
        g = F.copy(); fr = (int(y[:4]) - 1980) / 40.0
        for c in COL:
            if which == "all" or c in ("green", "blue"): g[c] = g[c] * (1 - r_by2020 * fr)
        return g
    F0, F1 = Ft(T0), Ft(T1); Fb = (F0 + F1) / 2; q0, q1 = Q.loc[incl, T0], Q.loc[incl, T1]; P0, P1 = q0.sum(), q1.sum(); s0, s1 = q0 / P0, q1 / P1
    o = dict(scale=0, mix=0, intens=0, d=0, w0=0, w1=0)
    for c in COL:
        w0 = (q0 * F0.loc[incl, c]).sum(); w1 = (q1 * F1.loc[incl, c]).sum()
        o["scale"] += (Fb.loc[incl, c] * (s0 + s1) / 2 * (P1 - P0)).sum(); o["mix"] += (Fb.loc[incl, c] * (s1 - s0) * (P0 + P1) / 2).sum()
        o["intens"] += ((F1.loc[incl, c] - F0.loc[incl, c]) * (q0 + q1) / 2).sum(); o["d"] += w1 - w0; o["w0"] += w0; o["w1"] += w1
    o["growth"] = 100 * (o["w1"] / o["w0"] - 1); return o
tv = []
for lab, r_, w_ in [("CO2/ET-type: green+blue factors -5% by 2020-21", .05, "gb"), ("CO2/ET-type: green+blue factors -10% by 2020-21", .10, "gb"),
                    ("Yield-type: all factors -20% by 2020-21", .20, "all"), ("Yield-type: all factors -40% by 2020-21", .40, "all")]:
    o = decomp3(r_, w_)
    tv.append(dict(scenario=lab, wf_growth_pct=o["growth"], scale_pct=100 * o["scale"] / o["d"], mix_pct=100 * o["mix"] / o["d"], intensity_pct=100 * o["intens"] / o["d"]))
pd.DataFrame(tv).to_csv(f"{OUT}/sensitivity_time_varying_factors.csv", index=False, float_format="%.3f"); R["sens_time_varying"] = tv
SD = {"green": .25, "blue": .40, "grey": .50}; N = 10000
q0, q1 = Q.loc[incl, T0].values, Q.loc[incl, T1].values; P0, P1 = q0.sum(), q1.sum(); s0, s1 = q0 / P0, q1 / P1
Fi = {c: F.loc[incl, c].values for c in COL}; mixes = np.empty(N); dW = np.empty(N); blue_g = np.empty(N)
for n in range(N):
    dd_ = mm_ = 0
    for c in COL:
        f = Fi[c] * np.exp(RNG.normal(-SD[c] ** 2 / 2, SD[c], len(incl)))
        dd_ += (f * (q1 - q0)).sum(); mm_ += (f * (s1 - s0) * (P0 + P1) / 2).sum()
        if c == "blue": blue_g[n] = 100 * ((f * q1).sum() / (f * q0).sum() - 1)
    mixes[n] = 100 * mm_ / dd_; dW[n] = dd_ / 1e9
R["monte_carlo"] = dict(N=N, log_sd=SD, mix_pct_median=float(np.median(mixes)), mix_pct_p2_5=float(np.percentile(mixes, 2.5)), mix_pct_p97_5=float(np.percentile(mixes, 97.5)),
                        frac_abs_mix_lt_10=float((np.abs(mixes) < 10).mean()), frac_mix_negative=float((mixes < 0).mean()), dWF_bn_median=float(np.median(dW)),
                        dWF_bn_p2_5=float(np.percentile(dW, 2.5)), dWF_bn_p97_5=float(np.percentile(dW, 97.5)), blue_growth_pct_median=float(np.median(blue_g)),
                        blue_growth_pct_p2_5=float(np.percentile(blue_g, 2.5)), blue_growth_pct_p97_5=float(np.percentile(blue_g, 97.5)))
pd.DataFrame(sens).to_csv(f"{OUT}/sensitivity_factor_scenarios.csv", index=False, float_format="%.3f"); R["sens_factor"] = sens
json.dump(R, open(f"{OUT}/results.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("done ->", OUT)
