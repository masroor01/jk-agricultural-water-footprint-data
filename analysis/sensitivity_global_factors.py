#!/usr/bin/env python3
"""Independent robustness check: replace the authors' implied factors by global-average crop factors of
Mekonnen & Hoekstra (2011, HESS 15:1577-1600, Table 3; 1996-2005; m3/t; green, blue, grey) and redo the decomposition.
Mapping of J&K crop groups to M&H crops is an explicit assumption (see MAP). Writes results_v2/sensitivity_global_factors.csv/.json"""
import json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, "..", "data_package", "crop_year_production_and_wf_v2.csv"))
Q = d.pivot(index="crop", columns="year", values="production_000t") * 1000          # t
YRS = ["1980-81", "1990-91", "2000-01", "2010-11", "2020-21"]
MH = {  # (green, blue, grey), M&H 2011 Table 3 (global averages, fresh product)
 "Rice, paddy": (1146, 341, 187), "Maize": (947, 81, 194), "Wheat": (1277, 342, 207), "Barley": (1213, 79, 131), "Millet": (4306, 57, 115), "Sorghum": (2857, 103, 87),
 "Potatoes": (191, 33, 63), "Beans, dry": (3945, 125, 983), "Peas, dry": (1453, 33, 493), "Chick peas": (2972, 224, 981), "Lentils": (4324, 489, 1060),
 "Rapeseed": (1703, 231, 336), "Mustard seeds": (2463, 1, 345), "Seed cotton": (2282, 1306, 440), "Tobacco": (2021, 205, 700), "Sugar cane": (139, 57, 13),
 "Chillies, dry": (5869, 1125, 371), "Almonds, shell": (4632, 1908, 1507), "Walnuts, shell": (2805, 1299, 814), "Apples": (561, 133, 127), "Pears": (645, 94, 183),
 "Apricots": (694, 502, 92), "Cherries": (961, 531, 112), "Peaches": (583, 188, 139), "Plums": (1570, 188, 422), "Oranges": (401, 110, 49), "Grapes": (425, 97, 87), "Mangoes/guavas": (1314, 362, 124)}
mean = lambda *k: tuple(np.mean([MH[x][i] for x in k]) for i in range(3))
MAP = {"Rice": MH["Rice, paddy"], "Maize": MH["Maize"], "Wheat": MH["Wheat"], "Other cereals": mean("Barley", "Millet", "Sorghum"), "Pulses": mean("Beans, dry", "Peas, dry", "Chick peas", "Lentils"),
       "Oilseeds": mean("Rapeseed", "Mustard seeds"), "Potatoes": MH["Potatoes"], "Cotton": MH["Seed cotton"], "Tobacco": MH["Tobacco"], "Sugarcane": MH["Sugar cane"], "Chilies": MH["Chillies, dry"],
       "Almonds": MH["Almonds, shell"], "Walnut": MH["Walnuts, shell"], "Apple": MH["Apples"], "Pear": MH["Pears"], "Apricot": MH["Apricots"], "Cherry": MH["Cherries"], "Peach": MH["Peaches"],
       "Plum": MH["Plums"], "Citrus": MH["Oranges"], "Grapes": MH["Grapes"], "Mango": MH["Mangoes/guavas"], "Guava": MH["Mangoes/guavas"]}
crops = [c for c in Q.index if c in MAP]; assert len(crops) == len(Q.index), set(Q.index) - set(MAP)
F = pd.DataFrame({c: MAP[c] for c in crops}, index=["green", "blue", "grey"]).T
W = {c: (Q.loc[crops, YRS].mul(F[c], axis=0)) for c in F.columns}; W["total"] = sum(W[c] for c in ["green", "blue", "grey"])
rows = []
for c in ["green", "blue", "grey", "total"]:
    for y0, y1 in [("1980-81", "2020-21"), ("2010-11", "2020-21")]:
        dW = W[c][y1].sum() - W[c][y0].sum(); P0, P1 = Q[y0].sum(), Q[y1].sum(); s0, s1 = Q[y0] / P0, Q[y1] / P1
        if c == "total": fac = F.sum(axis=1)
        else: fac = F[c]
        scale = (fac * (s0 + s1) / 2 * (P1 - P0)).sum(); mix = (fac * (s1 - s0) * (P0 + P1) / 2).sum()
        rows.append(dict(window=f"{y0}->{y1}", component=c, wf0_bn=W[c][y0].sum() / 1e9, wf1_bn=W[c][y1].sum() / 1e9, dWF_bn=dW / 1e9, growth_pct=100 * dW / W[c][y0].sum(),
                         scale_pct=100 * scale / dW, mix_pct=100 * mix / dW, resid_pct=100 * (dW - scale - mix) / dW))
out = pd.DataFrame(rows); out.to_csv(os.path.join(HERE, "results_v2", "sensitivity_global_factors.csv"), index=False)
F.round(1).to_csv(os.path.join(HERE, "results_v2", "global_factor_set_MH2011_mapped.csv"))
tot2020 = W["total"]["2020-21"]; top = (tot2020 / tot2020.sum() * 100).sort_values(ascending=False).head(5).round(1).to_dict()
blue2020 = (W["blue"]["2020-21"] / W["blue"]["2020-21"].sum() * 100).sort_values(ascending=False).head(3).round(1).to_dict()
json.dump({"n_crops": len(crops), "top_total_2020_pct": top, "top_blue_2020_pct": blue2020}, open(os.path.join(HERE, "results_v2", "sensitivity_global_factors.json"), "w"), indent=1)
pd.set_option("display.width", 200); print(out.round(2).to_string()); print(top, blue2020)
