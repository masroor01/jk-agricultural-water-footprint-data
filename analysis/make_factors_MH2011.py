#!/usr/bin/env python3
"""Global-average crop water footprint factors of Mekonnen & Hoekstra (2011), Hydrol. Earth Syst. Sci. 15, 1577-1600,
Table 3 (1996-2005; m3 per tonne of fresh product; green, blue, grey). Mapping of J&K crop groups to M&H crops is an explicit assumption (see MAP).
Writes ../data_package/water_footprint_factors_MH2011_global_m3_per_t.csv (global averages; sensitivity scenario and fill) and water_footprint_factors_MH2011_mapping.csv (which M&H rows were used)."""
import os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PK = os.path.join(HERE, "..", "data_package")
MH = {  # (green, blue, grey); Table 3 of M&H (2011)
 "Rice, paddy": (1146, 341, 187), "Maize": (947, 81, 194), "Wheat": (1277, 342, 207), "Barley": (1213, 79, 131), "Millet": (4306, 57, 115), "Sorghum": (2857, 103, 87),
 "Potatoes": (191, 33, 63), "Beans, dry": (3945, 125, 983), "Peas, dry": (1453, 33, 493), "Chick peas": (2972, 224, 981), "Lentils": (4324, 489, 1060),
 "Rapeseed": (1703, 231, 336), "Mustard seeds": (2463, 1, 345), "Seed cotton": (2282, 1306, 440), "Tobacco, unmanufactured": (2021, 205, 700), "Sugar cane": (139, 57, 13),
 "Chillies and peppers, dry": (5869, 1125, 371), "Almonds, with shell": (4632, 1908, 1507), "Walnuts, with shell": (2805, 1299, 814), "Apples": (561, 133, 127), "Pears": (645, 94, 183),
 "Apricots": (694, 502, 92), "Cherries": (961, 531, 112), "Peaches and nectarines": (583, 188, 139), "Plums and sloes": (1570, 188, 422), "Oranges": (401, 110, 49),
 "Grapes": (425, 97, 87), "Mangoes, mangosteens, guavas": (1314, 362, 124)}
MAP = {"Rice": ["Rice, paddy"], "Maize": ["Maize"], "Wheat": ["Wheat"], "Other cereals": ["Barley", "Millet", "Sorghum"], "Pulses": ["Beans, dry", "Peas, dry", "Chick peas", "Lentils"],
       "Oilseeds": ["Rapeseed", "Mustard seeds"], "Potatoes": ["Potatoes"], "Cotton": ["Seed cotton"], "Tobacco": ["Tobacco, unmanufactured"], "Sugarcane": ["Sugar cane"],
       "Chilies": ["Chillies and peppers, dry"], "Almonds": ["Almonds, with shell"], "Walnut": ["Walnuts, with shell"], "Apple": ["Apples"], "Pear": ["Pears"], "Apricot": ["Apricots"],
       "Cherry": ["Cherries"], "Peach": ["Peaches and nectarines"], "Plum": ["Plums and sloes"], "Citrus": ["Oranges"], "Grapes": ["Grapes"], "Mango": ["Mangoes, mangosteens, guavas"],
       "Guava": ["Mangoes, mangosteens, guavas"]}
rows = {k: np.mean([MH[m] for m in v], axis=0) for k, v in MAP.items()}
F = pd.DataFrame(rows, index=["green", "blue", "grey"]).T; F["total"] = F.sum(axis=1); F.index.name = "crop"
F.sort_index().round(3).to_csv(os.path.join(PK, "water_footprint_factors_MH2011_global_m3_per_t.csv"))
pd.DataFrame([{"crop": k, "mh2011_rows_averaged_unweighted": "; ".join(v)} for k, v in MAP.items()]).to_csv(os.path.join(PK, "water_footprint_factors_MH2011_mapping.csv"), index=False)
print(F.round(0))
