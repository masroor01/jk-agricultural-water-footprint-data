# Jammu & Kashmir crop water footprint: data and code (version 4: Digest-consistent data, Mekonnen & Hoekstra factors)

Crop water footprint (green, blue, grey) accounts for crops of Jammu & Kashmir, India, with the code that reproduces every number and figure of the associated manuscript (revision submitted to *Scientific Reports*).

## What changed relative to earlier versions of this repository
1. **Version 2** corrected a units error (production in thousand tonnes was multiplied by per-tonne factors, so footprints were 1,000 times too small).
2. **Version 3** corrected a data-provenance problem: the '1970-71' and '2020-21' production columns did not match the labelled years of the *Digest of Statistics 2022-23, Government of Jammu & Kashmir*. The dataset was rebuilt so that every value is the Digest value for the labelled year wherever the Digest has one; 1960-61 and 1970-71 were dropped; area data and annual series (2004-05 to 2022-23) and an area-based LMDI were added.
3. **Version 4 (this one) replaces the per-tonne factors.** The factors used in versions 1-3 had no documented origin and did not match published values. The primary factors are now the global-average crop water footprints of Mekonnen & Hoekstra (2011, HESS 15, 1577, Table 3; 1996-2005), mapped to the J&K crops (`analysis/make_factors_MH2011.py`; grouped crops are unweighted means, an explicit assumption). All 23 crops now have factors. The earlier factors are kept in `data_package/water_footprint_factors_legacy_m3_per_t.csv` and used only as a sensitivity scenario. Earlier headline numbers are superseded; the version 4 total for 2020-21 is 5.67 bn m3 (1980-81: 2.80 bn m3).

## Layout (scripts use relative paths; run from their own folder)
| Folder | Content |
|---|---|
| `data_package/crop_year_production_and_wf_v2.csv` | **Primary dataset**: production (thousand t) and WF (m3) by crop and decadal year, with a `source` column ("Digest of Statistics 2022-23" or "Authors' compilation (not in Digest; unverified)") and the earlier value (`v1_production_000t`). |
| `data_package/v2_changes_vs_v1.csv` | Records that changed relative to the earlier submission |
| `data_package/water_footprint_factors_m3_per_t.csv` | **Primary per-tonne factors** (M&H 2011 global averages, mapped). `..._MH2011_mapping.csv` lists the M&H rows used per crop. `..._legacy_m3_per_t.csv` holds the earlier undocumented factors (sensitivity only). |
| `data_package/crop_year_production_and_wf.csv` | The earlier (as-submitted, units-corrected) series, kept as an input for provenance comparison only. **Do not use for analysis.** |
| `area_lmdi/digest_area_production.csv` | Area and production extracted from the Digest, with PDF page references |
| `area_lmdi/parse_digest.py` | Extraction script (needs a per-page text JSON of the Digest PDF; not included) |
| `area_lmdi/reconcile.py`, `lmdi.py` | Reconciliation with the earlier values; LMDI-I decomposition |
| `analysis/build_dataset_v2.py` | Builds the primary dataset |
| `analysis/wf_analysis_v2.py` | All statistics: decomposition, Mann-Kendall (exact and Hamed-Rao), sensitivity, Monte Carlo (writes `analysis/results_v2/`) |
| `analysis/make_factors_MH2011.py` | Writes the primary factor files from M&H (2011) Table 3 values and the crop mapping |
| `analysis/make_figures_v2.py` | Figures |
| `analysis/make_map.py` | Study-area map (Supplementary Fig. S3). Needs the Natural Earth 1:10m admin-1 shapefile (public domain, not included): `python make_map.py <folder with ne_10m_admin_1_states_provinces.*>`. Boundaries are schematic and not authoritative. |

## Reproduce
```
cd analysis && python make_factors_MH2011.py && cd ../area_lmdi && python reconcile.py && python lmdi.py && cd ../analysis
python build_dataset_v2.py && python wf_analysis_v2.py && python make_figures_v2.py
```
Requires Python 3.9+, numpy, pandas, scipy, matplotlib, pymannkendall.

## Caveats
* 16 crop-year records (apple, pear, cherry, walnut before 2004-05; grapes and guava) are not in the Digest and are unverified; they carry 19-39% of the footprint in 1980-81 to 2000-01.
* Footprints are conditional on fixed global-average per-tonne factors that do not reflect J&K conditions; they are accounting results, not measures of water scarcity.
* Whether pre-2019 Digest values exclude Ladakh is not stated in the source.

## Licence
CC BY 4.0 (see LICENSE). Underlying statistics are from the Digest of Statistics, Government of Jammu & Kashmir.
