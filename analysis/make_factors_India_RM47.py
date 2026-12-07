#!/usr/bin/env python3
"""India-level and J&K-level crop water footprint factors from Mekonnen & Hoekstra (2010), The green, blue and grey water footprint of crops and
derived crop products, Value of Water Research Report 47, Vol. 2 (Appendix II: WF per tonne at national and sub-national level, 1996-2005;
m3/t of fresh product; the India block is on Appendix II pp. 289-300 of the report, PDF pages 311-322). Values transcribed from the PDF text layer
by position (column 'CNTRY-average' of India = national average; column 'Jammu and Kashmir' = state value) and checked against rendered pages.
Each tuple is (green, blue, grey); None = no value printed in the report.
Fill rule (documented assumption): a missing component takes the India value (for J&K) and then the global M&H 2011 value (data_package/..._m3_per_t.csv).
Writes ../data_package/water_footprint_factors_JKRM47_m3_per_t.csv (J&K state values = PRIMARY factor set, also written to water_footprint_factors_m3_per_t.csv),
water_footprint_factors_IndiaRM47_m3_per_t.csv (India national averages; sensitivity), water_footprint_factors_RM47_mapping.csv (crops/rows used, fills).
Run make_factors_MH2011.py first (global M&H 2011 factors, used as the last-resort fill)."""
import os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PK = os.path.join(HERE, "..", "data_package")
RM = {
 "Wheat": dict(fao=15, IN=(634, 1171, 295), JK=(874, 78, 275)),
 "Rice": dict(fao=27, IN=(1394, 452, 224), JK=(1088, 781, 222)),
 "Barley": dict(fao=44, IN=(1246, 781, 96), JK=(785, None, 88)),
 "Maize": dict(fao=56, IN=(2239, 103, 195), JK=(2263, 62, 184)),
 "Millet": dict(fao=79, IN=(3719, 76, 233), JK=(3039, 80, 186)),
 "Sorghum": dict(fao=83, IN=(5694, 98, 233), JK=(6102, 1, 223)),
 "Potatoes": dict(fao=116, IN=(221, 36, 34), JK=(237, 40, 37)),
 "Beans dry": dict(fao=176, IN=(8801, 167, 1632), JK=(9163, 121, 1582)),
 "Peas dry": dict(fao=187, IN=(4026, 84, 644), JK=(4438, 26, 751)),
 "Chick peas": dict(fao=191, IN=(3178, 86, 762), JK=(3266, 30, 782)),
 "Lentils": dict(fao=201, IN=(7671, 338, 885), JK=(6520, 861, 948)),
 "Sugar cane": dict(fao=156, IN=(122, 141, 17), JK=(None, None, None)),
 "Almonds": dict(fao=221, IN=(None, None, None), JK=(None, None, None)),
 "Walnuts": dict(fao=222, IN=(8937, 1571, None), JK=(7117, 846, None)),
 "Rapeseed": dict(fao=270, IN=(1654, 1508, 236), JK=(1852, 24, 171)),
 "Mustard": dict(fao=292, IN=(None, None, None), JK=(None, None, None)),
 "Seed cotton": dict(fao=328, IN=(6490, 1866, 965), JK=(8515, None, 854)),
 "Tobacco": dict(fao=826, IN=(3108, 325, 413), JK=(2836, 712, 382)),
 "Chillies dry": dict(fao=689, IN=(5859, 1498, 506), JK=(4624, 770, 396)),
 "Apples": dict(fao=515, IN=(1381, 421, 123), JK=(1453, 79, 130)),
 "Pears": dict(fao=521, IN=(1045, 340, 91), JK=(1061, 44, 95)),
 "Apricots": dict(fao=526, IN=(2127, 615, 184), JK=(1182, 299, 111)),
 "Cherries": dict(fao=531, IN=(2028, 660, 177), JK=(2146, 96, 195)),
 "Peaches": dict(fao=534, IN=(1197, 343, 104), JK=(1008, 191, 92)),
 "Plums": dict(fao=536, IN=(1428, 465, 124), JK=(1580, 69, 142)),
 "Oranges": dict(fao=490, IN=(802, 3, 76), JK=(538, 3, 51)),
 "Grapes": dict(fao=560, IN=(300, None, 29), JK=(265, None, 29)),
 "Mango": dict(fao=571, IN=(1239, 571, 100), JK=(957, 440, 81)),
}
MAP = {"Rice": ["Rice"], "Maize": ["Maize"], "Wheat": ["Wheat"], "Other cereals": ["Barley", "Millet", "Sorghum"], "Pulses": ["Beans dry", "Peas dry", "Chick peas", "Lentils"],
       "Oilseeds": ["Rapeseed"], "Potatoes": ["Potatoes"], "Cotton": ["Seed cotton"], "Tobacco": ["Tobacco"], "Sugarcane": ["Sugar cane"], "Chilies": ["Chillies dry"],
       "Almonds": ["Almonds"], "Walnut": ["Walnuts"], "Apple": ["Apples"], "Pear": ["Pears"], "Apricot": ["Apricots"], "Cherry": ["Cherries"], "Peach": ["Peaches"],
       "Plum": ["Plums"], "Citrus": ["Oranges"], "Grapes": ["Grapes"], "Mango": ["Mango"], "Guava": ["Mango"]}  # mustard (no India value) omitted; guava = mango/guava row
G = pd.read_csv(os.path.join(PK, "water_footprint_factors_MH2011_global_m3_per_t.csv"), index_col=0)  # global M&H 2011 (last-resort fill)
COL = ["green", "blue", "grey"]
res = {}; maprows = []
for lev, fn in (("IN", "IndiaRM47"), ("JK", "JKRM47")):
    rows = {}
    for k, ms in MAP.items():
        m = np.zeros(3); org = []
        for j, c in enumerate(COL):
            xs = []; src = set()
            for r in ms:
                x = RM[r][lev][j]
                if x is None and lev == "JK": x = RM[r]["IN"][j]; src.add("India") if x is not None else None
                if x is not None: xs.append(x)
            if xs: m[j] = np.mean(xs)
            else: m[j] = G.loc[k, c]; src.add("global")
            if src: org.append(f"{c}:" + "+".join(sorted(src)))
        rows[k] = m
        if lev == "JK": maprows.append({"crop": k, "RM47_rows_averaged_unweighted": "; ".join(ms), "components_filled_from_other_level": ", ".join(org) or "-"})
    df = pd.DataFrame(rows, index=COL).T.round(1); df["total"] = df.sum(axis=1); df.index.name = "crop"
    df.to_csv(os.path.join(PK, f"water_footprint_factors_{fn}_m3_per_t.csv")); res[lev] = df
res["JK"].to_csv(os.path.join(PK, "water_footprint_factors_m3_per_t.csv"))  # primary
pd.DataFrame(maprows).to_csv(os.path.join(PK, "water_footprint_factors_RM47_mapping.csv"), index=False)
print(pd.DataFrame(maprows).to_string())
