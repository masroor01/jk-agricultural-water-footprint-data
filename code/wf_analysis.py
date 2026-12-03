#!/usr/bin/env python3
"""
Re-analysis of the Jammu & Kashmir crop water footprint (WF) series, 1960-61 to 2020-21.

Inputs : ../data_fix/corrected_wf_long.csv  (production in '000 t; WF in m3, already x1000-corrected)
Outputs: ../analysis/results/*.csv, results.json   (every number quoted in the revised manuscript)

Run:  python wf_analysis.py
Needs: numpy, pandas, scipy
"""
import itertools, json, os
import numpy as np, pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
_PK = os.path.join(HERE, "..", "data", "crop_year_production_and_wf.csv")
DATA = _PK if os.path.exists(_PK) else os.path.join(HERE, "..", "data_fix", "corrected_wf_long.csv")
OUT = os.path.join(HERE, "results"); os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(20261203)

YEARS = ["1960-61", "1970-71", "1980-81", "1990-91", "2000-01", "2010-11", "2020-21"]
YNUM = np.array([1960, 1970, 1980, 1990, 2000, 2010, 2020])
COL = ["green", "blue", "grey"]
FIELD = ["Rice", "Maize", "Wheat", "Other cereals", "Pulses", "Oilseeds", "Potatoes", "Cotton", "Tobacco"]
HORT = ["Apple", "Pear", "Cherry", "Walnut", "Peach", "Plum", "Apricot", "Mango", "Grapes", "Citrus", "Guava"]
R = {}   # everything quoted in the paper ends up here

# ------------------------------------------------------------------ data
d = pd.read_csv(DATA)
Q = d.pivot(index="crop", columns="year", values="production_000t")[YEARS] * 1000.0      # tonnes
W = {c: d.pivot(index="crop", columns="year", values=f"wf_{c}_m3")[YEARS] for c in COL}
W["total"] = d.pivot(index="crop", columns="year", values="wf_total_m3")[YEARS]
crops = list(Q.index)

# unrounded pooled factors, m3 per tonne (ratio estimator over decades with production)
F = pd.DataFrame(index=crops, columns=COL + ["total"], dtype=float)
for c in COL + ["total"]:
    for k in crops:
        q = Q.loc[k]; m = q > 0
        F.loc[k, c] = W[c].loc[k][m].sum() / q[m].sum() if m.any() else np.nan
F.to_csv(f"{OUT}/factors_pooled_m3_per_t.csv", float_format="%.3f")
incl = [k for k in crops if F.loc[k, "total"] > 0]               # crops that carry a factor
excl = [k for k in crops if k not in incl]                      # sugarcane, chilies, almonds
R["included_crops"] = incl; R["excluded_crops"] = excl
R["n_included"] = len(incl)
cov = {y: float(Q.loc[incl, y].sum() / Q[y].sum()) for y in YEARS}
R["coverage_of_production_by_included_crops"] = cov
R["coverage_2020"] = cov["2020-21"]

# rounding diagnostic: how far does Q x F (pooled) sit from the tabulated WF?
diff = []
for k in incl:
    for y in YEARS:
        if Q.loc[k, y] > 0:
            diff.append(abs(Q.loc[k, y] * F.loc[k, "total"] - W["total"].loc[k, y]) / W["total"].loc[k, y])
R["max_rel_dev_QxF_vs_table"] = float(max(diff))
R["max_rel_dev_QxF_vs_table_total"] = float(max(
    abs((Q.loc[incl, y] * F.loc[incl, "total"]).sum() - W["total"].loc[incl, y].sum()) / W["total"].loc[incl, y].sum()
    for y in YEARS))

def wf_series(col="total", crops_=None):                         # tabulated WF, m3
    crops_ = crops_ or incl
    return W[col].loc[crops_].sum()

tot = {c: wf_series(c) for c in COL + ["total"]}
pd.DataFrame(tot).assign(production_t=Q.loc[incl].sum()).to_csv(f"{OUT}/totals_included_crops.csv", float_format="%.0f")
R["total_wf_bn_m3"] = {y: float(tot["total"][y] / 1e9) for y in YEARS}
R["colour_wf_bn_m3"] = {c: {y: float(tot[c][y] / 1e9) for y in YEARS} for c in COL}
R["colour_share_pct"] = {c: {y: float(100 * tot[c][y] / tot["total"][y]) for y in YEARS} for c in COL}
for a, b, tag in [("1970-71", "2020-21", "1970_2020"), ("1960-61", "2020-21", "1960_2020")]:
    R[f"growth_pct_{tag}"] = {c: float(100 * (tot[c][b] / tot[c][a] - 1)) for c in COL + ["total"]}

# ------------------------------------------------------------------ decomposition
def decompose(t0, t1, col, Fm=None, crops_=None):
    """Symmetric shift-share. Scale = sum F * mean(share) * dP ; Mix = sum F * dshare * mean(P).
    Residual = tabulated change - (scale + mix): arises only from rounding of tabulated production/WF."""
    crops_ = crops_ or incl
    Fm = F if Fm is None else Fm
    q0, q1 = Q.loc[crops_, t0], Q.loc[crops_, t1]
    P0, P1 = q0.sum(), q1.sum(); s0, s1 = q0 / P0, q1 / P1
    f = Fm.loc[crops_, col]
    scale_i = f * (s0 + s1) / 2 * (P1 - P0)
    mix_i = f * (s1 - s0) * (P0 + P1) / 2
    dW = W[col].loc[crops_, t1].sum() - W[col].loc[crops_, t0].sum()
    return dict(dWF=dW, scale=scale_i.sum(), mix=mix_i.sum(), resid=dW - scale_i.sum() - mix_i.sum(),
                scale_i=scale_i, mix_i=mix_i)

dec_rows, crop_rows = [], []
periods = [("1970-71", "2020-21"), ("1960-61", "2020-21"), ("1970-71", "1990-91"), ("1990-91", "2020-21"),
           ("1970-71", "1980-81"), ("1980-81", "1990-91"), ("1990-91", "2000-01"), ("2000-01", "2010-11"),
           ("2010-11", "2020-21")]
for t0, t1 in periods:
    for c in COL + ["total"]:
        if c == "total":
            parts = [decompose(t0, t1, k) for k in COL]
            r = dict(dWF=sum(p["dWF"] for p in parts), scale=sum(p["scale"] for p in parts),
                     mix=sum(p["mix"] for p in parts), resid=sum(p["resid"] for p in parts))
        else:
            r = decompose(t0, t1, c)
        dec_rows.append(dict(period=f"{t0}->{t1}", component=c, dWF_bn_m3=r["dWF"] / 1e9, scale_bn_m3=r["scale"] / 1e9,
                             mix_bn_m3=r["mix"] / 1e9, residual_bn_m3=r["resid"] / 1e9,
                             scale_pct=100 * r["scale"] / r["dWF"], mix_pct=100 * r["mix"] / r["dWF"],
                             resid_pct=100 * r["resid"] / r["dWF"]))
dec = pd.DataFrame(dec_rows); dec.to_csv(f"{OUT}/decomposition_by_colour_and_period.csv", index=False, float_format="%.4f")
R["decomposition"] = {f"{r.period}|{r.component}": {k: float(getattr(r, k)) for k in
                      ["dWF_bn_m3", "scale_bn_m3", "mix_bn_m3", "residual_bn_m3", "scale_pct", "mix_pct", "resid_pct"]}
                      for r in dec.itertuples()}

# by-crop contributions (primary window): additive contribution to the change, and to the mix effect
t0, t1 = "1970-71", "2020-21"
rows = []
for k in incl:
    row = dict(crop=k, group="Horticulture" if k in HORT else "Field crops",
               share_t0_pct=100 * Q.loc[k, t0] / Q.loc[incl, t0].sum(), share_t1_pct=100 * Q.loc[k, t1] / Q.loc[incl, t1].sum())
    for c in COL + ["total"]:
        row[f"dWF_{c}_bn_m3"] = (W[c].loc[k, t1] - W[c].loc[k, t0]) / 1e9
    for c in COL:
        dd = decompose(t0, t1, c); row[f"mix_{c}_bn_m3"] = dd["mix_i"][k] / 1e9
    row["mix_total_bn_m3"] = sum(row[f"mix_{c}_bn_m3"] for c in COL)
    rows.append(row)
cc = pd.DataFrame(rows).sort_values("dWF_total_bn_m3", ascending=False)
cc.to_csv(f"{OUT}/crop_contributions_1970_2020.csv", index=False, float_format="%.5f")
grp = cc.groupby("group")[[f"dWF_{c}_bn_m3" for c in COL + ["total"]]].sum()
R["group_contrib_bn_m3_1970_2020"] = grp.to_dict()
R["group_contrib_pct_1970_2020"] = {c: {g: float(100 * grp.loc[g, f"dWF_{c}_bn_m3"] / grp[f"dWF_{c}_bn_m3"].sum()) for g in grp.index}
                                     for c in COL + ["total"]}
R["top_crops_dWF_total_pct"] = {r.crop: float(100 * r.dWF_total_bn_m3 / cc.dWF_total_bn_m3.sum()) for r in cc.head(6).itertuples()}
R["production_growth_pct_1970_2020"] = float(100 * (Q.loc[incl, t1].sum() / Q.loc[incl, t0].sum() - 1))
fr0, fr1 = Q.loc[HORT, t0].sum(), Q.loc[HORT, t1].sum()
R["horticulture_share_of_included_production_pct"] = {"1970-71": float(100 * fr0 / Q.loc[incl, t0].sum()),
                                                      "2020-21": float(100 * fr1 / Q.loc[incl, t1].sum())}
R["horticulture_share_of_production_increase_pct"] = float(100 * (fr1 - fr0) / (Q.loc[incl, t1].sum() - Q.loc[incl, t0].sum()))
# mean per-tonne factor of groups (explains why a tonne-based mix effect is small)
for g, ks in [("field", [k for k in FIELD if k in incl]), ("horticulture", HORT)]:
    R[f"weighted_mean_factor_{g}_{t0}"] = float((Q.loc[ks, t0] * F.loc[ks, "total"]).sum() / Q.loc[ks, t0].sum())
    R[f"weighted_mean_factor_{g}_{t1}"] = float((Q.loc[ks, t1] * F.loc[ks, "total"]).sum() / Q.loc[ks, t1].sum())

# ------------------------------------------------------------------ Mann-Kendall (exact), Sen slope
def mk_S(y):
    n = len(y); return sum(np.sign(y[j] - y[i]) for i in range(n) for j in range(i + 1, n))

def mk_exact(y):
    y = np.asarray(y, float); n = len(y); S = mk_S(y)
    cnt = tot_ = 0
    for p in itertools.permutations(range(n)):
        tot_ += 1
        if abs(mk_S(y[list(p)])) >= abs(S): cnt += 1
    return S, cnt / tot_

def mk_asym(y):
    y = np.asarray(y, float); n = len(y); S = mk_S(y)
    _, tc = np.unique(y, return_counts=True)
    var = (n * (n - 1) * (2 * n + 5) - sum(t * (t - 1) * (2 * t + 5) for t in tc)) / 18
    z = 0 if S == 0 else (S - np.sign(S)) / np.sqrt(var)
    return 2 * (1 - stats.norm.cdf(abs(z)))

def trend(y, x):
    S, pe = mk_exact(y); pa = mk_asym(y)
    sl, ic, lo, hi = stats.theilslopes(y, x, 0.95)
    return dict(n=len(y), S=int(S), p_exact=pe, p_asym=pa, sen=sl, sen_lo=lo, sen_hi=hi)

def holm(p):
    p = np.asarray(p); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * p[i]); adj[i] = min(1, run)
    return adj

def bh(p):
    p = np.asarray(p); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 1
    for r in range(m - 1, -1, -1):
        i = o[r]; run = min(run, p[i] * m / (r + 1)); adj[i] = run
    return adj

def trend_table(idx, label):
    x = YNUM[idx]; rows = []
    s = tot["total"].values[idx] / 1e6                                  # million m3
    rows.append(dict(series="Total (20 crops)", **trend(s, x), family="total"))
    for c in COL:
        rows.append(dict(series=f"Total {c}", **trend(tot[c].values[idx] / 1e6, x), family="colour"))
    for k in incl:
        y = W["total"].loc[k].values[idx] / 1e6
        if (y > 0).sum() >= 5 and Q.loc[k].values[idx].min() > 0:       # tested only if produced in >=5 points & no zero gaps
            rows.append(dict(series=k, **trend(y, x), family="crop"))
    t = pd.DataFrame(rows)
    m = t.family == "crop"
    t.loc[m, "p_holm"] = holm(t.loc[m, "p_exact"].values); t.loc[m, "q_bh"] = bh(t.loc[m, "p_exact"].values)
    t.to_csv(f"{OUT}/mann_kendall_{label}.csv", index=False, float_format="%.5f")
    return t

idx6 = list(range(1, 7)); idx7 = list(range(7))
T6 = trend_table(idx6, "1970_2020_n6")
R["mk_primary"] = T6.set_index("series").to_dict("index")
R["mk_exact_p_floor_n6"] = 2 / 720; R["mk_exact_p_floor_n7"] = 2 / 5040
# full 7-point series: only meaningful for crops recorded in 1960-61 (and total, flagged as understated by missing horticulture)
x = YNUM
rows = []
for k in ["Rice", "Maize", "Wheat", "Other cereals", "Pulses", "Oilseeds"]:
    rows.append(dict(series=k, **trend(W["total"].loc[k].values / 1e6, x)))
rows.append(dict(series="Total (20 crops; 1960 horticulture missing)", **trend(tot["total"].values / 1e6, x)))
pd.DataFrame(rows).to_csv(f"{OUT}/mann_kendall_1960_2020_n7.csv", index=False, float_format="%.5f")
R["mk_7pt"] = {r["series"]: r for r in rows}
R["n_crop_tests_primary"] = int((T6.family == "crop").sum())
R["crops_tested_primary"] = list(T6[T6.family == "crop"].series)
R["crops_not_tested_primary"] = [k for k in incl if k not in R["crops_tested_primary"]]
# rice and maize non-monotonic?
R["rice_wf_1970_2020_pct"] = float(100 * (W["total"].loc["Rice", t1] / W["total"].loc["Rice", t0] - 1))
R["rice_wf_1960_2020_pct"] = float(100 * (W["total"].loc["Rice", "2020-21"] / W["total"].loc["Rice", "1960-61"] - 1))

# ------------------------------------------------------------------ concentration, priority crops
def gini(v):
    v = np.sort(np.asarray(v, float)); n = len(v); i = np.arange(1, n + 1)
    return float((2 * (i * v).sum()) / (n * v.sum()) - (n + 1) / n)      # G = 2*sum(i*x_(i))/(n*sum x) - (n+1)/n

y1 = "2020-21"
pri = {}
for c in COL + ["total"]:
    s = W[c].loc[incl, y1].sort_values(ascending=False); sh = 100 * s / s.sum()
    pri[c] = dict(top=[(k, float(sh[k])) for k in sh.index[:6]], cum4=float(sh.iloc[:4].sum()),
                  gini_incl_all_zero_free=gini(s[s > 0].values), n_nonzero=int((s > 0).sum()))
R["priority_2020"] = pri
R["gini_2020_all23_incl_zero_factor_crops"] = gini(W["total"][y1].values)
R["gini_2020_nonzero"] = gini(W["total"].loc[incl, y1][W["total"].loc[incl, y1] > 0].values)
R["rank_oilseeds_vs_wheat_2020"] = {"oilseeds_bn": float(W["total"].loc["Oilseeds", y1] / 1e9), "wheat_bn": float(W["total"].loc["Wheat", y1] / 1e9)}
R["rice_share_of_blue_2020_pct"] = float(100 * W["blue"].loc["Rice", y1] / tot["blue"][y1])
R["apple_walnut_share_of_total_dWF_pct"] = float(100 * (cc.set_index("crop").loc[["Apple", "Walnut"], "dWF_total_bn_m3"].sum() / cc.dWF_total_bn_m3.sum()))

# ------------------------------------------------------------------ sensitivity
def mix_pct(Fm=None, crops_=None, t0_="1970-71", t1_="2020-21"):
    tot_d = tot_m = tot_s = 0
    for c in COL:
        r = decompose(t0_, t1_, c, Fm, crops_); tot_d += r["dWF"]; tot_m += r["mix"]; tot_s += r["scale"]
    return 100 * tot_m / tot_d, 100 * tot_s / tot_d

def total_dWF_model(Fm, t0_="1970-71", t1_="2020-21", crops_=None):
    crops_ = crops_ or incl
    return sum(((Q.loc[crops_, t1_] - Q.loc[crops_, t0_]) * 0 + 0).sum() for _ in COL)

def growth(Fm, crops_=None):
    crops_ = crops_ or incl
    a = sum((Q.loc[crops_, "1970-71"] * Fm.loc[crops_, c]).sum() for c in COL); b = sum((Q.loc[crops_, "2020-21"] * Fm.loc[crops_, c]).sum() for c in COL)
    return 100 * (b / a - 1)
base_mix, base_scale = mix_pct()
sens = [dict(scenario="Baseline (pooled factors)", mix_pct=base_mix, scale_pct=base_scale, growth_pct=growth(F))]

def scaled(F0, mult):                       # mult: dict crop -> multiplier on all components
    G = F0.copy()
    for k, m in mult.items():
        G.loc[k, COL] = G.loc[k, COL] * m
    return G

OIL_CAT = 2400.0                            # global mean WF of oil crops, Mekonnen & Hoekstra (2011) HESS 15:1577, m3/t
sc = {"Oilseed factor set to oil-crop category mean (2,400 m3/t)": {"Oilseeds": OIL_CAT / F.loc["Oilseeds", "total"]},
      "Walnut factor x0.5": {"Walnut": 0.5}, "Walnut factor x0.25": {"Walnut": 0.25},
      "Oilseeds at 2,400 and walnut x0.5": {"Oilseeds": OIL_CAT / F.loc["Oilseeds", "total"], "Walnut": 0.5}}
for name, mult in sc.items():
    G_ = scaled(F, mult); m, s_ = mix_pct(G_); sens.append(dict(scenario=name, mix_pct=m, scale_pct=s_, growth_pct=growth(G_)))
# each of the main crops +/-50 %
for k in ["Rice", "Maize", "Wheat", "Apple", "Walnut", "Oilseeds"]:
    for mult in (0.5, 1.5):
        G_ = scaled(F, {k: mult}); m, s_ = mix_pct(G_); sens.append(dict(scenario=f"{k} factor x{mult}", mix_pct=m, scale_pct=s_, growth_pct=growth(G_)))
# grey-only / blue-only / green-only already in decomposition table; excluded crops with imputed factors
tf = F.loc[incl, "total"]; lo_q, hi_q = tf.quantile(0.10), tf.quantile(0.90)
comp_share = {c: float(sum(W[c].loc[incl].sum()) / sum(W["total"].loc[incl].sum())) for c in COL}
def with_excluded(total_factor):
    G = F.copy()
    for k in excl:
        G.loc[k, "total"] = total_factor
        for c in COL: G.loc[k, c] = total_factor * comp_share[c]
    return G
R["imputation_factors"] = dict(p10=float(lo_q), p90=float(hi_q))
imp = {}
ks = incl + excl
for lab, tfv in [("p10", lo_q), ("p90", hi_q)]:
    G = with_excluded(tfv)
    wf_imp = {y: float((Q.loc[excl, y] * G.loc[excl, "total"]).sum()) for y in YEARS}
    wf_all = {y: wf_imp[y] + float(tot["total"][y]) for y in YEARS}
    d0 = wf_all["2020-21"] - wf_all["1970-71"]
    mx = sum(decompose("1970-71", "2020-21", c, G, ks)["mix"] for c in COL)
    sc_ = sum(decompose("1970-71", "2020-21", c, G, ks)["scale"] for c in COL)
    sens.append(dict(scenario=f"Sugarcane, chilies, almonds added at {lab} factor ({tfv:,.0f} m3/t)",
                     mix_pct=100 * mx / d0, scale_pct=100 * sc_ / d0, growth_pct=100 * (wf_all["2020-21"] / wf_all["1970-71"] - 1)))
    imp[lab] = dict(added_wf_2020_bn=wf_imp["2020-21"] / 1e9, share_of_total_2020_pct=100 * wf_imp["2020-21"] / wf_all["2020-21"],
                    wf_growth_pct_1970_2020=100 * (wf_all["2020-21"] / wf_all["1970-71"] - 1))
R["imputation_bounds"] = imp

# time-varying water-use intensity (three-factor decomposition: scale, mix, intensity)
def decomp3(r_by2020, which, t0_="1970-71", t1_="2020-21"):
    """Factors fall linearly by r_by2020 between 1970 and 2020 (which: 'gb' = green+blue only [CO2/ET-type], 'all')."""
    def Ft(year):
        g = F.copy(); frac = (int(year[:4]) - 1970) / 50.0
        for c in COL:
            if which == "all" or c in ("green", "blue"):
                g[c] = g[c] * (1 - r_by2020 * frac)
        return g
    F0, F1 = Ft(t0_), Ft(t1_); Fb = (F0 + F1) / 2
    q0, q1 = Q.loc[incl, t0_], Q.loc[incl, t1_]; P0, P1 = q0.sum(), q1.sum(); s0, s1 = q0 / P0, q1 / P1
    out = dict(scale=0, mix=0, intens=0, d=0)
    for c in COL:
        wf0 = (q0 * F0.loc[incl, c]).sum(); wf1 = (q1 * F1.loc[incl, c]).sum()
        out["scale"] += (Fb.loc[incl, c] * (s0 + s1) / 2 * (P1 - P0)).sum()
        out["mix"] += (Fb.loc[incl, c] * (s1 - s0) * (P0 + P1) / 2).sum()
        out["intens"] += ((F1.loc[incl, c] - F0.loc[incl, c]) * (q0 + q1) / 2).sum()
        out["d"] += wf1 - wf0
        out.setdefault("wf1", 0); out["wf1"] += wf1; out.setdefault("wf0", 0); out["wf0"] += wf0
    out["growth_pct"] = 100 * (out["wf1"] / out["wf0"] - 1)
    return out
tv = []
for lab, r_, w_ in [("CO2/ET-type: green+blue factors -5% by 2020-21", 0.05, "gb"),
                    ("CO2/ET-type: green+blue factors -10% by 2020-21", 0.10, "gb"),
                    ("Yield-type: all factors -20% by 2020-21", 0.20, "all"),
                    ("Yield-type: all factors -40% by 2020-21", 0.40, "all")]:
    o = decomp3(r_, w_)
    tv.append(dict(scenario=lab, wf_growth_pct=o["growth_pct"], scale_pct=100 * o["scale"] / o["d"],
                   mix_pct=100 * o["mix"] / o["d"], intensity_pct=100 * o["intens"] / o["d"],
                   resid_pct=100 * (o["d"] - o["scale"] - o["mix"] - o["intens"]) / o["d"]))
pd.DataFrame(tv).to_csv(f"{OUT}/sensitivity_time_varying_factors.csv", index=False, float_format="%.3f")
R["sens_time_varying"] = tv
R["baseline_growth_pct_1970_2020"] = R["growth_pct_1970_2020"]["total"]

# Monte-Carlo over factor uncertainty: independent lognormal multiplier per crop x colour
SD = {"green": 0.25, "blue": 0.40, "grey": 0.50}      # log-sd, assumed; see Methods
N = 10000; mixes = np.empty(N); scales = np.empty(N); dW = np.empty(N); blue_g = np.empty(N)
q0, q1 = Q.loc[incl, "1970-71"].values, Q.loc[incl, "2020-21"].values
P0, P1 = q0.sum(), q1.sum(); s0, s1 = q0 / P0, q1 / P1
Fi = {c: F.loc[incl, c].values for c in COL}
for n in range(N):
    dd = mm = ss = 0; bl0 = bl1 = 0
    for c in COL:
        f = Fi[c] * np.exp(RNG.normal(-SD[c] ** 2 / 2, SD[c], len(incl)))
        dd += (f * (q1 - q0)).sum(); mm += (f * (s1 - s0) * (P0 + P1) / 2).sum(); ss += (f * (s0 + s1) / 2 * (P1 - P0)).sum()
        if c == "blue": bl0, bl1 = (f * q0).sum(), (f * q1).sum()
    mixes[n] = 100 * mm / dd; scales[n] = 100 * ss / dd; dW[n] = dd / 1e9; blue_g[n] = 100 * (bl1 / bl0 - 1)
R["monte_carlo"] = dict(N=N, log_sd=SD, mix_pct_median=float(np.median(mixes)), mix_pct_p2_5=float(np.percentile(mixes, 2.5)),
                        mix_pct_p97_5=float(np.percentile(mixes, 97.5)), frac_abs_mix_lt_10=float((np.abs(mixes) < 10).mean()),
                        frac_mix_negative=float((mixes < 0).mean()), dWF_bn_median=float(np.median(dW)),
                        dWF_bn_p2_5=float(np.percentile(dW, 2.5)), dWF_bn_p97_5=float(np.percentile(dW, 97.5)),
                        blue_growth_pct_median=float(np.median(blue_g)), blue_growth_pct_p2_5=float(np.percentile(blue_g, 2.5)),
                        blue_growth_pct_p97_5=float(np.percentile(blue_g, 97.5)))
pd.DataFrame(sens).to_csv(f"{OUT}/sensitivity_factor_scenarios.csv", index=False, float_format="%.3f")
R["sens_factor"] = sens
np.save(f"{OUT}/mc_mix_pct.npy", mixes)

# start-year sensitivity: 1960 base treats horticulture as zero
R["mix_pct_1960_base"] = {"total": float(dec[(dec.period == "1960-61->2020-21") & (dec.component == "total")].mix_pct.iloc[0])}

# ------------------------------------------------------------------ forecasting (supplement only): consistent likelihood basis
def fit_models(y, x):
    n = len(y); t = (x - x[0]) / 10.0; out = {}
    def gauss_ll(res):  # profile Gaussian log-likelihood on the ORIGINAL scale
        s2 = (res ** 2).mean(); return -n / 2 * (np.log(2 * np.pi * s2) + 1)
    for name, deg in [("linear", 1), ("quadratic", 2)]:
        co = np.polyfit(t, y, deg); res = y - np.polyval(co, t); k = deg + 1; ll = gauss_ll(res)
        out[name] = dict(k=k, ll=ll, res=res, co=co)
    cl = np.polyfit(t, np.log(y), 1); rl = np.log(y) - np.polyval(cl, t); s2 = (rl ** 2).mean()
    ll_log = -n / 2 * (np.log(2 * np.pi * s2) + 1); ll_orig = ll_log - np.log(y).sum()        # Jacobian -> original scale
    res = y - np.exp(np.polyval(cl, t)); out["exponential (log-linear)"] = dict(k=2, ll=ll_orig, res=res, co=cl, s2=s2)
    for m in out.values():
        k = m["k"]; m["AIC"] = 2 * k - 2 * m["ll"] + 0; m["AICc"] = m["AIC"] + 2 * k * (k + 1) / max(n - k - 1, 1)
        m["BIC"] = k * np.log(n) - 2 * m["ll"]
        m["R2_orig"] = 1 - (m["res"] ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return out, t
fc = {}
for lab, y_, x_ in [("1970-2020 (n=6), bn m3", tot["total"].values[1:] / 1e9, YNUM[1:]),
                    ("1960-2020 (n=7), bn m3", tot["total"].values / 1e9, YNUM)]:
    mm, _ = fit_models(y_, x_.astype(float)); fc[lab] = {k: {a: float(v[a]) for a in ["k", "ll", "AIC", "AICc", "BIC", "R2_orig"]} for k, v in mm.items()}
# reviewer's check: original (erroneous-unit) 23-crop total, n=7, m3/1000 units as tabulated
orig_tab = W["total"].sum().values / 1e6   # original-table units
mm, _ = fit_models(orig_tab, YNUM.astype(float))
fc["original submission series (tabulated units), n=7"] = {k: {a: float(v[a]) for a in ["k", "ll", "AIC", "BIC", "R2_orig"]} for k, v in mm.items()}
# naive AIC as likely computed in the submission: n*ln(RSS/n)+2k with log-scale RSS for the exponential model
y_ = orig_tab; t_ = (YNUM - 1960) / 10.0
naive = {}
for nm, deg in [("linear", 1), ("quadratic", 2)]:
    co = np.polyfit(t_, y_, deg); rss = ((y_ - np.polyval(co, t_)) ** 2).sum(); naive[nm] = 7 * np.log(rss / 7) + 2 * (deg + 1)
cl = np.polyfit(t_, np.log(y_), 1); rss_l = ((np.log(y_) - np.polyval(cl, t_)) ** 2).sum(); naive["exponential (log scale RSS)"] = 7 * np.log(rss_l / 7) + 4
fc["naive_AIC_n_ln_rss_over_n_plus_2k"] = {k: float(v) for k, v in naive.items()}
R["model_comparison"] = fc
# holdout / rolling origin on the 1970-2020 series
y = tot["total"].values[1:] / 1e9; x = (YNUM[1:] - 1970) / 10.0
ro = []
for name in ["linear", "exponential"]:
    errs = []
    for m in range(4, 6):                       # train on first m points, predict next (rolling origin, 1-step)
        if name == "linear": co = np.polyfit(x[:m], y[:m], 1); p = np.polyval(co, x[m])
        else: co = np.polyfit(x[:m], np.log(y[:m]), 1); p = np.exp(np.polyval(co, x[m]))
        errs.append(abs(p - y[m]) / y[m] * 100)
    # final holdout: train through 2000-01 (4 pts), predict 2010-11 and 2020-21
    if name == "linear": co = np.polyfit(x[:4], y[:4], 1); ph = np.polyval(co, x[4:])
    else: co = np.polyfit(x[:4], np.log(y[:4]), 1); ph = np.exp(np.polyval(co, x[4:]))
    ro.append(dict(model=name, rolling_1step_APE_pct=errs, holdout_pred=list(map(float, ph)), holdout_obs=list(map(float, y[4:])),
                   holdout_APE_pct=list(map(float, abs(ph - y[4:]) / y[4:] * 100))))
R["rolling_origin"] = ro
# scenario projections to 2030/2040 (illustrative, conditional on constant factors and constant mix)
yy = tot["total"].values[1:] / 1e9; last = yy[-1]; cagr = (yy[-1] / yy[0]) ** (1 / 50) - 1
sen = stats.theilslopes(yy, YNUM[1:])[0]
scen = {}
for yr in (2030, 2040):
    h = yr - 2020
    scen[yr] = dict(constant_absolute_increase_bn=float(last + sen * h), historical_CAGR_bn=float(last * (1 + cagr) ** h),
                    half_CAGR_bn=float(last * (1 + cagr / 2) ** h), plateau_bn=float(last))
R["scenarios"] = dict(cagr_pct=float(100 * cagr), sen_bn_per_year=float(sen), values=scen)

# ------------------------------------------------------------------ misc quoted numbers
R["largest_single_decade_increase_bn"] = float((tot["total"].diff() / 1e9).max())
R["max_decade_label"] = str((tot["total"].diff() / 1e9).idxmax())
R["blue_wf_2020_bn_m3"] = float(tot["blue"]["2020-21"] / 1e9)
R["blue_wf_1970_bn_m3"] = float(tot["blue"]["1970-71"] / 1e9)
json.dump(R, open(f"{OUT}/results.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("done ->", OUT)
