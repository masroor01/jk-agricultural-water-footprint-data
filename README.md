# Jammu & Kashmir crop water footprint data and code, 1960-61 to 2020-21 (v2, corrected)

Decadal crop production and green/blue/grey water footprint accounts for 23 crops in Jammu & Kashmir, India, at seven points from 1960-61 to 2020-21, with the code that reproduces every table and figure of the associated manuscript.

## IMPORTANT: correction to version 1
Version 1 of this repository reported all water footprints **1,000 times too small**. Production is tabulated in thousand tonnes, but the per-tonne water footprint factors had been applied to those values directly. In this version the footprint files are in **m3** after converting production to tonnes: total crop water footprint in 2020-21 is **10,285,473,000 m3 (10.29 billion m3)**, not 10.29 million m3. Percentages, shares and rankings are unchanged. Anyone who used the v1 absolute values should multiply them by 1,000 or re-download.

## Data (`data/`)
| File | Content | Units |
|---|---|---|
| `production_000_tonnes.csv` | Production by crop and year | thousand t |
| `total_/green_/blue_/grey_water_footprint_m3.csv` | Water footprint by crop and year | m3 (corrected) |
| `crop_year_production_and_wf.csv` | Long format: production (kt and t), WF by colour, `included_in_analysis` | kt, t, m3 |
| `water_footprint_factors_m3_per_t.csv` | Unrounded pooled factors (WF / production) per crop and colour | m3 per tonne |
| `crop_classification.csv` | Field vs horticulture; analysis inclusion | |
| `derived/` | Decomposition, Mann-Kendall, sensitivity and crop-contribution results quoted in the paper | |

Each wide file has one row per crop (23) plus `Total` (the column sum), and one column per year.

## Code (`code/`)
```
python code/wf_analysis.py      # numpy, pandas, scipy; writes code/results/
python code/make_figures.py     # matplotlib; writes figures/
```
Monte Carlo seed is fixed (20261203).

## Method summary
WF(crop, colour, year) = production (t) x factor (m3 per tonne). One factor per crop and colour is used for all years, so yield, irrigation and climate effects are not represented. Factors are those implied by the original calculation; their source table, geographic level and reference period are being documented by the authors. Footprint changes are split into production-scale and crop-mix effects by a symmetric shift-share decomposition, separately for each colour. Trends use exact Mann-Kendall tests and Theil-Sen slopes.

## Known data issues
- Horticultural crops and potato are recorded as zero in 1960-61 (apparent series start). The paper's analysis window is 1970-71 to 2020-21.
- Sugarcane, chilies and almonds have production but no water footprint factor and are excluded from the analysis (0.2% of 2020-21 production).
- The oilseed (about 17,246 m3/t) and walnut (about 7,966 m3/t; grey factor zero) factors look implausible and are tested in a sensitivity analysis.
- Whether pre-2019 figures include areas now in Ladakh is being confirmed by the authors.

## Sources
Production: Directorate of Horticulture, Jammu and Kashmir; Digest of Statistics, Government of Jammu and Kashmir (exact volumes, tables and pages to be listed). Factors: Mekonnen & Hoekstra (2010, 2011), to be itemised by crop.

## Licence
Data and code are released under [CC BY 4.0](LICENSE). Please cite the associated manuscript.

## Citation
Bhat, I. F., Shaheen, F. A., Majid, M. & Qazi, M. R. *Horticulture-led production growth accounts for the rising crop water footprint of Jammu and Kashmir, India.* Manuscript under revision. A Zenodo DOI will be added.
