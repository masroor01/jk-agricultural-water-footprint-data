#!/usr/bin/env python3
"""v2 figures (Digest-consistent). Reads results_v2/, ../data_package/*_v2.csv, ../area_lmdi/. Writes ../figures_v2/*.png"""
import json, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "results_v2")
FIG = os.path.join(HERE, "..", "figures_v2"); os.makedirs(FIG, exist_ok=True)
R = json.load(open(f"{RES}/results.json"))
d = pd.read_csv(os.path.join(HERE, "..", "data_package", "crop_year_production_and_wf_v2.csv"))
Q = d.pivot(index="crop", columns="year", values="production_000t")
YRS = ["1980-81", "1990-91", "2000-01", "2010-11", "2020-21"]; INC = R["included_crops"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titleweight": "bold", "savefig.dpi": 300})
CG, CB, CR = "#2E8B57", "#1F77B4", "#8C6D31"
PAL = {"Rice": "#4C78A8", "Maize": "#F2B134", "Wheat": "#B07AA1", "Other field crops": "#9D9D9D", "Apple": "#D6483E", "Walnut": "#8B5A2B", "Other fruit": "#E8A598"}
def save(f, n): f.savefig(f"{FIG}/{n}.png", bbox_inches="tight", facecolor="white"); plt.close(f)
lab = lambda y: y[:4] + "–" + y[5:]
def grp(k):
    if k in ("Rice", "Maize", "Wheat", "Apple", "Walnut"): return k
    return "Other fruit" if k in ["Pear","Cherry","Peach","Plum","Apricot","Mango","Grapes","Citrus","Guava"] else "Other field crops"
order = list(PAL)
unv = set(R["unverified_records"])
# Fig 1
P = Q.loc[INC, YRS].groupby(grp).sum().loc[order]
f, ax = plt.subplots(1, 2, figsize=(9.2, 3.8)); b = np.zeros(5)
for g in order: ax[0].bar([lab(y) for y in YRS], P.loc[g]/1000, bottom=b, color=PAL[g], label=g, width=.72); b += P.loc[g].values/1000
ax[0].set_ylabel("Production (million t, fresh weight)"); ax[0].set_title("a  Production by crop group")
sh = 100*P/P.sum(); b = np.zeros(5)
for g in order: ax[1].bar([lab(y) for y in YRS], sh.loc[g], bottom=b, color=PAL[g], width=.72); b += sh.loc[g].values
ax[1].set_ylabel("Share of production (%)"); ax[1].set_title("b  Share of production (by mass)")
for a in ax:
    a.tick_params(axis="x", rotation=40)
    a.axvspan(-.5, 2.5, color="k", alpha=.05)
ax[0].text(1, ax[0].get_ylim()[1]*.97, "horticulture not in Digest", ha="center", va="top", fontsize=7, color="#555")
f.legend(*ax[0].get_legend_handles_labels(), loc="center left", bbox_to_anchor=(1.0, .5), frameon=False); f.tight_layout(); save(f, "Fig1_production")
# Fig 2
T = pd.read_csv(f"{RES}/totals_included_crops.csv", index_col=0).loc[YRS]; A = pd.read_csv(f"{RES}/annual_wf_16_crops_bn_m3.csv", index_col=0)
f, ax = plt.subplots(1, 2, figsize=(9.6, 3.8), gridspec_kw={"width_ratios": [1, 1.15]}); b = np.zeros(5)
for c, col in [("green", CG), ("blue", CB), ("grey", CR)]:
    ax[0].bar([lab(y) for y in YRS], T[c]/1e9, bottom=b, color=col, label=c.capitalize(), width=.72); b += T[c].values/1e9
top2 = b.max()*1.28; uv = [R["unverified_wf_share_pct"][y] for y in YRS[:3]]
for i, v in enumerate(b): ax[0].text(i, v+.15, f"{v:.1f}", ha="center", fontsize=8)
ax[0].axvspan(-.5, 2.5, color="k", alpha=.05); ax[0].text(1, top2*.98, f"{min(uv):.0f}–{max(uv):.0f}% of WF from\nunverified records", ha="center", va="top", fontsize=7, color="#555")
ax[0].set_ylim(0, top2); ax[0].set_ylabel("Water footprint (billion m³ per year)"); ax[0].set_title("a  Decadal points, 23 crops"); ax[0].legend(frameon=False, loc="upper left", bbox_to_anchor=(0, .70)); ax[0].tick_params(axis="x", rotation=40)
x = [int(y[:4]) for y in A.index]
for c, col in [("green", CG), ("blue", CB), ("grey", CR)]: ax[1].plot(x, A[c], "-o", color=col, ms=3, label=c.capitalize())
ax[1].plot(x, A["total"], "k-o", ms=3, label="Total"); ax[1].set_xticks(range(2005,2023,3)); ax[1].set_ylim(0); ax[1].set_ylabel("Water footprint (billion m³ per year)"); ax[1].set_title(f"b  Annual series, {len(A.columns) and R['annual_n_crops']} crops, Digest only"); ax[1].legend(frameon=False, ncol=2, fontsize=8)
f.tight_layout(); save(f, "Fig2_wf_colours")
# Fig 3 crop contributions
cc = pd.read_csv(f"{RES}/crop_contributions.csv")
f, ax = plt.subplots(1, 3, figsize=(10.5, 3.9))
for a, (c, col, t) in zip(ax, [("green", CG, "a  Green"), ("blue", CB, "b  Blue"), ("grey", CR, "c  Grey")]):
    s = cc.set_index("crop")[f"dWF_{c}_bn_m3"].sort_values(ascending=False); top = s.head(7); oth = s.iloc[7:]
    v = pd.concat([top, pd.Series({f"Other ({len(oth)} crops)": oth.sum()})])[::-1]
    a.barh(v.index, v.values*1000, color=col, alpha=.9); a.axvline(0, color="k", lw=.6); a.set_title(t+" WF"); a.set_xlabel("Change 1980–81 to 2020–21 (million m³)")
f.tight_layout(); save(f, "Fig3_crop_contributions")
# Fig 4 decomposition + sensitivity
dec = pd.read_csv(f"{RES}/decomposition_by_colour_and_period.csv"); dec = dec[dec.period == "1980-81->2020-21"].set_index("component")
sens = pd.read_csv(f"{RES}/sensitivity_factor_scenarios.csv"); tv = pd.read_csv(f"{RES}/sensitivity_time_varying_factors.csv")
f, ax = plt.subplots(1, 2, figsize=(10.5, 4.3), gridspec_kw={"width_ratios": [1, 1.5]}); x = np.arange(4); comps = ["green","blue","grey","total"]
ax[0].bar(x-.2, [dec.loc[c,"scale_bn_m3"] for c in comps], .38, color="#555", label="Scale"); ax[0].bar(x+.2, [dec.loc[c,"mix_bn_m3"] for c in comps], .38, color="#E69F00", label="Crop mix")
hi = max(dec.loc[c,"scale_bn_m3"] for c in comps); lo = min(0, min(dec.loc[c,"mix_bn_m3"] for c in comps)); ax[0].set_ylim(lo-.4, hi*1.08); ax[0].axhline(0, color="k", lw=.6); ax[0].set_xticks(x); ax[0].set_xticklabels(["Green","Blue","Grey","Total"]); ax[0].set_ylabel("Contribution to change (billion m³)")
ax[0].set_title("a  Scale and crop-mix effects, 1980–81 to 2020–21", fontsize=9); ax[0].legend(frameon=False)
for i, c in enumerate(comps): ax[0].text(i+.2, dec.loc[c,"mix_bn_m3"]+(.08 if dec.loc[c,"mix_bn_m3"]>=0 else -.25), f"{dec.loc[c,'mix_pct']:.0f}%", ha="center", fontsize=8)
rows = [("J&K state factors (baseline)", float(sens.mix_pct.iloc[0]))]
for p, short in [("India national", "India national-average factors"), ("Global-average", "Global-average factors"), ("Earlier factors", "Earlier factors (20 crops)")]:
    rows.append((short, float(sens[sens.scenario.str.startswith(p)].mix_pct.iloc[0])))
for p in ["Rice factor x0.5", "Rice factor x1.5", "Apple factor x0.5", "Apple factor x1.5", "Maize factor x0.5", "Maize factor x1.5", "Walnut factor x0.5", "Walnut factor x1.5", "Oilseeds factor x0.5", "Oilseeds factor x1.5"]:
    r = sens[sens.scenario.str.startswith(p)].iloc[0]; rows.append((r.scenario, float(r.mix_pct)))
for r in tv.itertuples(): rows.append((r.scenario, float(r.mix_pct)))
names = [r[0] for r in rows][::-1]; vals = [r[1] for r in rows][::-1]; mc = R["monte_carlo"]
ax[1].axvspan(mc["mix_pct_p2_5"], mc["mix_pct_p97_5"], color="#E69F00", alpha=.18, label="Monte Carlo 95% range"); ax[1].axvline(0, color="k", lw=.6)
ax[1].plot(vals, range(len(vals)), "o", color="#333", ms=4); ax[1].set_yticks(range(len(vals))); ax[1].set_yticklabels(names, fontsize=7)
ax[1].set_xlabel("Crop-mix effect (% of total change in WF)"); ax[1].set_title("b  Sensitivity of the crop-mix effect", fontsize=9)
ax[1].legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(.4, -.14)); f.tight_layout(); save(f, "Fig4_decomposition_sensitivity")
# Fig 5 LMDI
E = pd.read_csv(os.path.join(HERE, "..", "area_lmdi", "lmdi_effects.csv"))
wins = [("All 15 crops with area, 2004-05 to 2022-23 (longest span)", "2004–05 to 2022–23\n15 crops"), ("All 15 crops with area, 2010-11 to 2020-21", "2010–11 to 2020–21\n15 crops, single years"),
        ("3-year means centred on 2010-11 and 2020-21, 15 crops", "2010–11 to 2020–21\n15 crops, 3-yr means")]
f, ax = plt.subplots(1, 3, figsize=(10.5, 3.8), sharey=True)
cols = {"activity_bn_m3": "#7F7F7F", "structure_bn_m3": "#E69F00", "yield_bn_m3": "#2E8B57"}; nm = {"activity_bn_m3": "Activity (total area)", "structure_bn_m3": "Area structure (crop mix)", "yield_bn_m3": "Yield"}
for a, (w, t) in zip(ax, wins):
    s = E[(E.window == w) & (E.colour == "total")].iloc[0]
    for i, k in enumerate(cols): a.bar(i, s[k], color=cols[k], label=nm[k])
    a.bar(3, s["dWF_bn_m3"], color="k"); a.axhline(0, color="k", lw=.6); a.set_xticks(range(4)); a.set_xticklabels(["Activity","Structure","Yield","Total"], fontsize=8); a.set_title(t, fontsize=8.5)
ax[0].set_ylabel("Contribution to change in WF (billion m³)"); f.tight_layout(); save(f, "Fig5_lmdi")
# SI: priority crops
f, ax = plt.subplots(1, 3, figsize=(10.5, 3.6))
for a, (c, col, t) in zip(ax, [("total","#444","a  Total WF"),("blue",CB,"b  Blue WF"),("grey",CR,"c  Grey WF")]):
    top = R["priority_2020"][c]["top"]; names = [k for k,_ in top][::-1]; v = [s for _,s in top][::-1]
    a.barh(names, v, color=col); a.set_xlabel("Share of 2020–21 WF (%)"); a.set_title(t); a.set_xlim(0, max(v)*1.2)
    for i, s in enumerate(v): a.text(s+.6, i, f"{s:.1f}", va="center", fontsize=8)
f.tight_layout(); save(f, "FigS_priority_crops")
Fc = pd.read_csv(os.path.join(HERE, "..", "data_package", "water_footprint_factors_m3_per_t.csv"), index_col=0).loc[INC].sort_values("total")
f, ax = plt.subplots(figsize=(5.6, 5.4)); ax.barh(Fc.index, Fc.green, color=CG, label="Green"); ax.barh(Fc.index, Fc.blue, left=Fc.green, color=CB, label="Blue"); ax.barh(Fc.index, Fc.grey, left=Fc.green+Fc.blue, color=CR, label="Grey")
ax.set_xlabel("Per-tonne factor (m³ t⁻¹)"); ax.legend(frameon=False); f.tight_layout(); save(f, "FigS_factors")
print("ok", FIG)
