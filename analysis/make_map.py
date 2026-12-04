#!/usr/bin/env python3
"""Draft study-area map. Usage: python make_map.py <dir with ne_10m_admin_1_states_provinces.*> (Natural Earth, public domain)."""
import sys, os, struct
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
def dbf(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; hl, rl = struct.unpack('<HH', b[8:12]); f = []; o = 32
    while b[o] != 13: f.append((b[o:o+11].split(b'\0')[0].decode(), b[o+16])); o += 32
    rows = []
    for i in range(n):
        r = b[hl+i*rl+1:hl+(i+1)*rl]; d = {}; k = 0
        for nm, l in f: d[nm] = r[k:k+l].decode('utf8', 'ignore').replace(chr(0), '').strip(); k += l
        rows.append(d)
    return rows
def shp(p):
    b = open(p, 'rb').read(); o = 100; out = []
    while o < len(b):
        _, cl = struct.unpack('>ii', b[o:o+8]); o += 8; rec = b[o:o+cl*2]; o += cl*2
        if struct.unpack('<i', rec[:4])[0] == 0: out.append([]); continue
        np_, npt = struct.unpack('<ii', rec[36:44]); parts = list(struct.unpack('<%di' % np_, rec[44:44+4*np_])) + [npt]; q = 44+4*np_
        pts = struct.unpack('<%dd' % (2*npt), rec[q:q+16*npt]); P = [(pts[2*i], pts[2*i+1]) for i in range(npt)]
        out.append([P[parts[i]:parts[i+1]] for i in range(np_)])
    return out
R = dbf(f"{D}/ne_10m_admin_1_states_provinces.dbf"); G = shp(f"{D}/ne_10m_admin_1_states_provinces.shp")
def draw(ax, sel, fc, ec="#9a9a9a", lw=.4, hatch=None, z=1):
    for r, g in zip(R, G):
        if sel(r):
            for ring in g: ax.add_patch(Polygon(ring, closed=True, fc=fc, ec=ec, lw=lw, hatch=hatch, zorder=z))
isjk = lambda r: r['admin'] == 'India' and r['name'] == 'Jammu and Kashmir'
islad = lambda r: r['admin'] == 'India' and r['name'] == 'Ladakh'
isind = lambda r: r['admin'] == 'India'
fig = plt.figure(figsize=(7.2, 5.4)); ax = fig.add_axes([.08, .09, .9, .89])
draw(ax, lambda r: True, "#eeeeee", z=1); draw(ax, isind, "#f7f4ea", ec="#777777", lw=.5, z=2)
draw(ax, islad, "#f7f4ea", ec="#b0504a", lw=1.0, hatch="////", z=3); draw(ax, isjk, "#8cc084", ec="#1f5e1f", lw=1.3, z=4)
ax.set_xlim(72.3, 80.9); ax.set_ylim(31.6, 37.3); ax.set_aspect(1/ 0.84)
ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)"); ax.tick_params(labelsize=8); ax.grid(color="#cccccc", lw=.3, zorder=0)
for nm, x, y in [("Srinagar", 74.80, 34.08), ("Jammu", 74.87, 32.73)]:
    ax.plot(x, y, "o", ms=4, color="k", zorder=6); ax.text(x+.12, y-.12, nm, fontsize=8, zorder=6)
ax.annotate("Union Territory of\nJammu and Kashmir\n(study area)", xy=(74.3, 33.2), xytext=(72.5, 36.0), fontsize=9, weight="bold", color="#1f5e1f", zorder=7, arrowprops=dict(arrowstyle="->", color="#1f5e1f"), bbox=dict(fc="white", ec="#1f5e1f", pad=2))
ax.text(77.6, 34.9, "Ladakh\n(not part of the\nstudy area)", fontsize=8, color="#8a2f2a", ha="center", zorder=6, bbox=dict(fc="white", ec="none", alpha=.75, pad=1))
ax2 = fig.add_axes([.745, .66, .23, .3], zorder=10); draw(ax2, isind, "#e6e6e6", ec="#888888", lw=.3); draw(ax2, isjk, "#2f8f2f", ec="#1f5e1f", lw=.5, z=4)
ax2.set_xlim(67, 98); ax2.set_ylim(6, 38); ax2.set_aspect("equal"); ax2.set_xticks([]); ax2.set_yticks([]); ax2.set_title("Location in India", fontsize=7, pad=2); ax2.patch.set_alpha(1)
out = os.path.join(HERE, "..", "figures_v2", "FigS_study_area_map.png"); fig.savefig(out, dpi=300); print(out)
