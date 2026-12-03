#!/usr/bin/env python3
"""Figures for the revised manuscript. Reads analysis/results/*, writes ../figures/*.png (300 dpi)."""
import json, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "results")
FIG = os.path.join(HERE, "..", "figures"); os.makedirs(FIG, exist_ok=True)
R = json.load(open(f"{RES}/results.json"))
_PK = os.path.join(HERE, "..", "data", "crop_year_production_and_wf.csv")
d = pd.read_csv(_PK if os.path.exists(_PK) else os.path.join(HERE, "..", "data_fix", "corrected_wf_long.csv"))
Q = d.pivot(index="crop", columns="year", values="production_000t")
W = {c: d.pivot(index="crop", columns="year", values=f"wf_{c}_m3") for c in ["green", "blue", "grey", "total"]}
YRS = ["1970-71", "1980-81", "1990-91", "2000-01", "2010-11", "2020-21"]
INC = R["included_crops"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 10, "axes.titleweight": "bold", "figure.dpi": 100, "savefig.dpi": 300})
CG, CB, CR = "#2E8B57", "#1F77B4", "#8C6D31"        # green, blue, grey(brown-grey, distinguishable in greyscale)
PAL = {"Rice": "#4C78A8", "Maize": "#F2B134", "Wheat": "#B07AA1", "Other field crops": "#9D9D9D",
       "Apple": "#D6483E", "Walnut": "#8B5A2B", "Other fruit": "#E8A598"}
def save(f, n): f.savefig(f"{FIG}/{n}.png", bbox_inches="tight", facecolor="white"); plt.close(f)
lab = lambda y: y[:4] + "–" + y[5:]

def grp(k):
    if k in ("Rice", "Maize", "Wheat", "Apple", "Walnut"): return k
    return "Other fruit" if k in ["Pear", "Cherry", "Peach", "Plum", "Apricot", "Mango", "Grapes", "Citrus", "Guava"] else "Other field crops"
order = ["Rice", "Maize", "Wheat", "Other field crops", "Apple", "Walnut", "Other fruit"]

# ---- Figure 1: production
P = Q.loc[INC, YRS].groupby(grp).sum().loc[order]
f, ax = plt.subplots(1, 2, figsize=(9.2, 3.8))
b = np.zeros(len(YRS))
for g in order:
    ax[0].bar([lab(y) for y in YRS], P.loc[g] / 1000, bottom=b, color=PAL[g], label=g, width=.72); b += P.loc[g].values / 1000
ax[0].set_ylabel("Production (million t, fresh weight)"); ax[0].set_title("a  Production by crop group")
sh = 100 * P / P.sum(); b = np.zeros(len(YRS))
for g in order:
    ax[1].bar([lab(y) for y in YRS], sh.loc[g], bottom=b, color=PAL[g], width=.72); b += sh.loc[g].values
ax[1].set_ylabel("Share of production (%)"); ax[1].set_title("b  Share of production (by mass)")
for a in ax: a.tick_params(axis="x", rotation=40)
f.legend(*ax[0].get_legend_handles_labels(), loc="center left", bbox_to_anchor=(1.0, .5), frameon=False)
f.tight_layout(); save(f, "Fig1_production")

# ---- Figure 2: WF by colour
T = pd.read_csv(f"{RES}/totals_included_crops.csv", index_col=0).loc[YRS]
f, ax = plt.subplots(1, 2, figsize=(9.2, 3.8))
b = np.zeros(len(YRS))
for c, col in [("green", CG), ("blue", CB), ("grey", CR)]:
    ax[0].bar([lab(y) for y in YRS], T[c] / 1e9, bottom=b, color=col, label=c.capitalize(), width=.72); b += T[c].values / 1e9
for i, v in enumerate(b): ax[0].text(i, v + .15, f"{v:.1f}", ha="center", fontsize=8)
ax[0].set_ylabel("Water footprint (billion m³ per year)"); ax[0].set_title("a  Crop water footprint by colour"); ax[0].legend(frameon=False)
for c, col in [("green", CG), ("blue", CB), ("grey", CR)]:
    ax[1].plot([lab(y) for y in YRS], 100 * T[c] / T[c].iloc[0], "-o", color=col, label=f"{c.capitalize()} WF", ms=4)
ax[1].plot([lab(y) for y in YRS], 100 * T["production_t"] / T["production_t"].iloc[0], "k--", label="Production (t)")
ax[1].set_ylabel("Index (1970–71 = 100)"); ax[1].set_title("b  Growth relative to 1970–71"); ax[1].legend(frameon=False, fontsize=8)
for a in ax: a.tick_params(axis="x", rotation=40)
f.tight_layout(); save(f, "Fig2_wf_colours")

# ---- Figure 3: crop contributions to change
cc = pd.read_csv(f"{RES}/crop_contributions_1970_2020.csv")
f, ax = plt.subplots(1, 3, figsize=(10.5, 3.9), sharey=False)
for a, (c, col, t) in zip(ax, [("green", CG, "a  Green"), ("blue", CB, "b  Blue"), ("grey", CR, "c  Grey")]):
    s = cc.set_index("crop")[f"dWF_{c}_bn_m3"].sort_values(ascending=False)
    top = s.head(7); oth = s.iloc[7:].sum()
    v = pd.concat([top, pd.Series({"Other (13 crops)": oth})])[::-1]
    a.barh(v.index, v.values * 1000, color=col, alpha=.9); a.axvline(0, color="k", lw=.6)
    a.set_title(t + " WF"); a.set_xlabel("Change 1970–71 to 2020–21 (million m³)")
f.tight_layout(); save(f, "Fig3_crop_contributions")

# ---- Figure 4: decomposition + sensitivity
dec = pd.read_csv(f"{RES}/decomposition_by_colour_and_period.csv"); dec = dec[dec.period == "1970-71->2020-21"].set_index("component")
sens = pd.read_csv(f"{RES}/sensitivity_factor_scenarios.csv"); tv = pd.read_csv(f"{RES}/sensitivity_time_varying_factors.csv")
f, ax = plt.subplots(1, 2, figsize=(10.5, 4.3), gridspec_kw={"width_ratios": [1, 1.5]})
x = np.arange(4); labs = ["Green", "Blue", "Grey", "Total"]; comps = ["green", "blue", "grey", "total"]
ax[0].bar(x - .2, [dec.loc[c, "scale_bn_m3"] for c in comps], .38, color="#555555", label="Scale")
ax[0].bar(x + .2, [dec.loc[c, "mix_bn_m3"] for c in comps], .38, color="#E69F00", label="Crop mix")
ax[0].axhline(0, color="k", lw=.6); ax[0].set_xticks(x); ax[0].set_xticklabels(labs)
ax[0].set_ylabel("Contribution to change (billion m³)"); ax[0].set_title("a  Scale and crop-mix effects, 1970–71 to 2020–21"); ax[0].legend(frameon=False)
for i, c in enumerate(comps):
    ax[0].text(i + .2, dec.loc[c, "mix_bn_m3"] + (.12 if dec.loc[c, "mix_bn_m3"] >= 0 else -.35), f"{dec.loc[c,'mix_pct']:.0f}%", ha="center", fontsize=8)
rows = [("Baseline", float(sens.mix_pct.iloc[0]))]
pick = ["Oilseed factor set", "Walnut factor x0.5", "Walnut factor x0.25", "Rice factor x0.5", "Rice factor x1.5", "Apple factor x0.5", "Apple factor x1.5",
        "Maize factor x0.5", "Maize factor x1.5", "Walnut factor x1.5", "Sugarcane, chilies, almonds added at p90"]
for p in pick:
    r = sens[sens.scenario.str.startswith(p)].iloc[0]; rows.append((r.scenario.replace(" (2,400 m3/t)", "").replace(" (4,333 m3/t)", ""), float(r.mix_pct)))
for r in tv.itertuples(): rows.append((r.scenario, float(r.mix_pct)))
names = [r[0] for r in rows][::-1]; vals = [r[1] for r in rows][::-1]
mc = R["monte_carlo"]
ax[1].axvspan(mc["mix_pct_p2_5"], mc["mix_pct_p97_5"], color="#E69F00", alpha=.18, label="Monte Carlo 95% range (factor uncertainty)")
ax[1].axvline(0, color="k", lw=.6); ax[1].plot(vals, range(len(vals)), "o", color="#333333", ms=4)
ax[1].set_yticks(range(len(vals))); ax[1].set_yticklabels(names, fontsize=7); ax[1].set_xlabel("Crop-mix effect (% of total change in WF)")
ax[1].set_title("b  Sensitivity of the crop-mix effect"); ax[1].legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.4, -0.14))
f.tight_layout(); save(f, "Fig4_decomposition_sensitivity")

# ---- Figure 5: priority crops
f, ax = plt.subplots(1, 3, figsize=(10.5, 3.6))
for a, (c, col, t) in zip(ax, [("total", "#444444", "a  Total WF"), ("blue", CB, "b  Blue WF"), ("grey", CR, "c  Grey WF")]):
    top = R["priority_2020"][c]["top"]; names = [k for k, _ in top][::-1]; v = [s for _, s in top][::-1]
    a.barh(names, v, color=col); a.set_xlabel("Share of 2020–21 WF (%)"); a.set_title(t)
    for i, s in enumerate(v): a.text(s + .6, i, f"{s:.1f}", va="center", fontsize=8)
    a.text(.97, .05, f"Top 4: {R['priority_2020'][c]['cum4']:.0f}%", transform=a.transAxes, ha="right", fontsize=8)
    a.set_xlim(0, max(v) * 1.2)
f.tight_layout(); save(f, "Fig5_priority_crops")

# ---- SI figures
tot = pd.read_csv(f"{RES}/totals_included_crops.csv", index_col=0)
f, ax = plt.subplots(figsize=(5.2, 3.6))
ax.plot([lab(y) for y in tot.index], tot.total_bn if False else tot["total"] / 1e9, "-o", color="#333")
ax.plot(lab("1960-61"), tot["total"].iloc[0] / 1e9, "o", ms=9, mfc="none", mec="#D6483E")
ax.annotate("1960–61: horticulture, potato\nrecorded as zero (series start)", (0, tot["total"].iloc[0] / 1e9), (0.4, 7), arrowprops=dict(arrowstyle="->"), fontsize=8)
ax.set_ylabel("Total WF, 20 crops (billion m³)"); ax.tick_params(axis="x", rotation=40); f.tight_layout(); save(f, "FigS1_full_series")

y = tot["total"].values[1:] / 1e9; xx = np.array([1970, 1980, 1990, 2000, 2010, 2020])
f, ax = plt.subplots(figsize=(6, 4))
ax.plot(xx, y, "ko", label="Observed (20 crops)")
sc = R["scenarios"]["values"]; xs = [2020, 2030, 2040]
for k, (nm, ls, cl) in {"historical_CAGR_bn": ("Historical CAGR (%.1f%% a⁻¹)" % R["scenarios"]["cagr_pct"], "-", "#D6483E"),
                        "constant_absolute_increase_bn": ("Constant absolute increase (Sen slope)", "--", "#1F77B4"),
                        "half_CAGR_bn": ("Half the historical CAGR", ":", "#2E8B57"), "plateau_bn": ("Plateau at 2020–21 level", "-.", "#777")}.items():
    ax.plot(xs, [y[-1], sc["2030"][k], sc["2040"][k]], ls, color=cl, label=nm)
ax.set_ylabel("Total WF (billion m³)"); ax.legend(frameon=False, fontsize=8)
ax.set_title("Illustrative scenarios (constant factors, constant mix)", fontsize=9); f.tight_layout(); save(f, "FigS2_scenarios")

F = pd.read_csv(f"{RES}/factors_pooled_m3_per_t.csv", index_col=0).loc[INC]
f, ax = plt.subplots(figsize=(5.6, 5.4)); F2 = F.sort_values("total")
ax.barh(F2.index, F2["green"], color=CG, label="Green"); ax.barh(F2.index, F2["blue"], left=F2["green"], color=CB, label="Blue")
ax.barh(F2.index, F2["grey"], left=F2["green"] + F2["blue"], color=CR, label="Grey"); ax.set_xscale("log")
ax.set_xlabel("Implied factor (m³ t⁻¹, log axis; stacked, so bar end = total)"); ax.legend(frameon=False); f.tight_layout(); save(f, "FigS3_factors")
print("figures ->", FIG)
