# Jammu & Kashmir crop water footprint: data and code (version 3, Digest-consistent)

Crop water footprint (green, blue, grey) accounts for crops of Jammu & Kashmir, India, with the code that reproduces every number and figure of the associated manuscript (revision submitted to *Scientific Reports*).

## What changed relative to versions 1 and 2 of this repository
1. **Version 2** corrected a units error (production in thousand tonnes was multiplied by per-tonne factors, so footprints were 1,000 times too small).
2. **Version 3 (this one)** corrects a data-provenance problem. When the production values were compared with the *Digest of Statistics 2022-23, Government of Jammu & Kashmir*, the '1970-71' column turned out to match Digest year 1974-75, and the '2020-21' column matched 2018-19 (field crops) and 2019-20 (horticulture). The dataset was therefore rebuilt: **every value is the Digest value for the labelled year wherever the Digest has one**, the 1960-61 and 1970-71 columns are dropped (no matching Digest rows), and all results were recomputed. Version 2 numbers (for example a 2020-21 total of 10.3 bn m3) are superseded; the version 3 total for 2020-21 is 8.88 bn m3.
3. Area data (Digest Tables 4.02 and 5.00) and annual series (2004-05 to 2022-23) were added, with an area-based LMDI decomposition.

## Layout (scripts use relative paths; run from their own folder)
| Folder | Content |
|---|---|
| `data_package/crop_year_production_and_wf_v2.csv` | **Primary dataset**: production (thousand t) and WF (m3) by crop and decadal year, with a `source` column ("Digest of Statistics 2022-23" or "Authors' compilation (not in Digest; unverified)") and the earlier value (`v1_production_000t`). |
| `data_package/v2_changes_vs_v1.csv` | Records that changed relative to the earlier submission |
| `data_package/water_footprint_factors_m3_per_t.csv` | Per-tonne factors (unrounded; pooled). Sugarcane, chilies and almonds have none. Oilseed and walnut values are implausibly high (flagged in the paper). Source of each factor still to be documented by the authors. |
| `data_package/crop_year_production_and_wf.csv` | The earlier (as-submitted, units-corrected) series, kept as an input for provenance comparison only. **Do not use for analysis.** |
| `area_lmdi/digest_area_production.csv` | Area and production extracted from the Digest, with PDF page references |
| `area_lmdi/parse_digest.py` | Extraction script (needs a per-page text JSON of the Digest PDF; not included) |
| `area_lmdi/reconcile.py`, `lmdi.py` | Reconciliation with the earlier values; LMDI-I decomposition |
| `analysis/build_dataset_v2.py` | Builds the primary dataset |
| `analysis/wf_analysis_v2.py` | All statistics: decomposition, Mann-Kendall (exact and Hamed-Rao), sensitivity, Monte Carlo (writes `analysis/results_v2/`) |
| `analysis/sensitivity_global_factors.py` | Independent check with global-average factors of Mekonnen & Hoekstra (2011, Table 3), all 23 crops |
| `analysis/make_figures_v2.py` | Figures |

## Reproduce
```
cd area_lmdi && python reconcile.py && python lmdi.py && cd ../analysis
python build_dataset_v2.py && python wf_analysis_v2.py && python sensitivity_global_factors.py && python make_figures_v2.py
```
Requires Python 3.9+, numpy, pandas, scipy, matplotlib, pymannkendall.

## Caveats
* 16 crop-year records (apple, pear, cherry, walnut before 2004-05; grapes and guava) are not in the Digest and are unverified; they carry 22-40% of the footprint in 1980-81 to 2000-01.
* Footprints are conditional on fixed per-tonne factors; they are accounting results, not measures of water scarcity.
* Whether pre-2019 Digest values exclude Ladakh is not stated in the source.

## Licence
CC BY 4.0 (see LICENSE). Underlying statistics are from the Digest of Statistics, Government of Jammu & Kashmir.
