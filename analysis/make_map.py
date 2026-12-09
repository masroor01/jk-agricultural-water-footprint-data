#!/usr/bin/env python3
"""Schematic study-area figure (no administrative or international boundaries are drawn).
Plots district headquarters of the Union Territory of Jammu and Kashmir (study area) and Leh and Kargil (Ladakh, excluded)
at their latitude and longitude on a graticule. No input data are needed."""
import os, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = {"Srinagar": (34.08, 74.80), "Baramulla": (34.20, 74.34), "Kupwara": (34.53, 74.26), "Anantnag": (33.73, 75.15), "Poonch": (33.77, 74.09),
         "Rajouri": (33.38, 74.31), "Kishtwar": (33.31, 75.77), "Doda": (33.15, 75.55), "Udhampur": (32.92, 75.14), "Kathua": (32.37, 75.52), "Jammu": (32.73, 74.86)}
LADAKH = {"Leh": (34.16, 77.58), "Kargil": (34.56, 76.13)}
fig, ax = plt.subplots(figsize=(6.4, 4.6))
ax.set_xlim(73.4, 78.6); ax.set_ylim(32.0, 35.0); ax.set_aspect(1 / math.cos(math.radians(33.5)))
ax.grid(color="#d0d0d0", lw=.5, zorder=0); ax.tick_params(labelsize=8)
ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
for n, (la, lo) in STUDY.items():
    big = n in ("Srinagar", "Jammu")
    ax.plot(lo, la, "o", ms=7 if big else 4.5, color="#1f7a1f", mec="k", mew=.6, zorder=4)
    ax.text(lo + .07, la - .1 if n != "Baramulla" else la + .03, n, fontsize=8.5 if big else 7.5, weight="bold" if big else None, zorder=5)
for n, (la, lo) in LADAKH.items():
    ax.plot(lo, la, "s", ms=6, color="white", mec="#8a2f2a", mew=1.2, zorder=4)
    ax.text(lo + .07, la - .1, n, fontsize=7.5, color="#8a2f2a", zorder=5)
ax.text(74.9, 34.78, "Kashmir Valley and north-west", fontsize=8, color="#1f5e1f", ha="center", style="italic")
ax.text(74.1, 32.45, "Jammu region", fontsize=8, color="#1f5e1f", ha="center", style="italic")
ax.text(77.4, 34.78, "Ladakh (not part of the study area)", fontsize=8, color="#8a2f2a", ha="center", style="italic")
ax.plot([], [], "o", color="#1f7a1f", mec="k", mew=.6, label="Selected district headquarters, Union Territory of Jammu and Kashmir (study area)")
ax.plot([], [], "s", color="white", mec="#8a2f2a", mew=1.2, label="Leh and Kargil, Ladakh (excluded)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), fontsize=7.5, frameon=False)
ax.set_title("Schematic: points only, no boundaries drawn", fontsize=8.5, color="#444444")
fig.tight_layout()
out = os.path.join(HERE, "..", "figures_v2", "FigS_study_area_map.png"); fig.savefig(out, dpi=300); print(out)
