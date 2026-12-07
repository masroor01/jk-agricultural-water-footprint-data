# Jammu & Kashmir crop water footprint: data and code (version 5: Digest-consistent data, Jammu & Kashmir state factors)

Crop water footprint (green, blue, grey) accounts for crops of Jammu & Kashmir, India, with the code that reproduces every number and figure of the associated manuscript (revision submitted to *Scientific Reports*).

## What changed relative to earlier versions of this repository
1. **Version 2** corrected a units error (production in thousand tonnes was multiplied by per-tonne factors, so footprints were 1,000 times too small).
2. **Version 3** corrected a data-provenance problem: the '1970-71' and '2020-21' production columns did not match the labelled years of the *Digest of Statistics 2022-23, Government of Jammu & Kashmir*. The dataset was rebuilt so that every value is the Digest value for the labelled year wherever the Digest has one; 1960-61 and 1970-71 were dropped; area data and annual series (2004-05 to 2022-23) and an area-based LMDI were added.
3. **Version 4** replaced the per-tonne factors of versions 1-3 with the global averages of Mekonnen & Hoekstra (2011).
4. **Version 5 (this one) uses Jammu & Kashmir state values** as the primary factors: Mekonnen & Hoekstra (2010), Value of Water Research Report 47, Vol. 2, Appendix II (1996-2005), mapped to the J&K crops (`analysis/make_factors_India_RM47.py`; grouped crops are unweighted means and oilseeds are rapeseed, explicit assumptions; components not printed for the state come from the India, then the global, average). The factors of versions 1-3 turn out to match these state values for 13 crops and to differ for the others; they, the India averages and the global averages are sensitivity scenarios. Earlier headline numbers are superseded; the version 5 total for 2020-21 is 8.78 bn m3 (1980-81: 4.14 bn m3).

## Layout (scripts use relative paths; run from their own folder)
| Folder | Content |
|---|---|
| `data_package/crop_year_production_and_wf_v2.csv` | **Primary dataset**: production (thousand t) and WF (m3) by crop and decadal year, with a `source` column ("Digest of Statistics 2022-23" or "Authors' compilation (not in Digest; unverified)") and the earlier value (`v1_production_000t`). |
| `data_package/v2_changes_vs_v1.csv` | Records that changed relative to the earlier submission |
| `data_package/water_footprint_factors_m3_per_t.csv` | **Primary per-tonne factors** (J&K state values; same as `..._JKRM47_...`). `..._RM47_mapping.csv` lists the rows used and filled components per crop. Sensitivity sets: `..._IndiaRM47_...`, `..._MH2011_global_...` (with `..._MH2011_mapping.csv`), `..._legacy_...` (factors of the original submission). |
| `data_package/crop_year_production_and_wf.csv` | The earlier (as-submitted, units-corrected) series, kept as an input for provenance comparison only. **Do not use for analysis.** |
| `area_lmdi/digest_area_production.csv` | Area and production extracted from the Digest, with PDF page references |
| `area_lmdi/parse_digest.py` | Extraction script (needs a per-page text JSON of the Digest PDF; not included) |
| `area_lmdi/reconcile.py`, `lmdi.py` | Reconciliation with the earlier values; LMDI-I decomposition |
| `analysis/build_dataset_v2.py` | Builds the primary dataset |
| `analysis/wf_analysis_v2.py` | All statistics: decomposition, Mann-Kendall (exact and Hamed-Rao), sensitivity, Monte Carlo (writes `analysis/results_v2/`) |
| `analysis/make_factors_MH2011.py` | Global-average factors from M&H (2011) Table 3 (sensitivity set and last-resort fill) |
| `analysis/make_factors_India_RM47.py` | **Writes the primary factor file**, the India-average set and the mapping from values transcribed from Report 47, Vol. 2, Appendix II. Run after `make_factors_MH2011.py`. |
| `analysis/make_figures_v2.py` | Figures |
| `analysis/make_map.py` | Study-area map (Supplementary Fig. S3). Needs the Natural Earth 1:10m admin-1 shapefile (public domain, not included): `python make_map.py <folder with ne_10m_admin_1_states_provinces.*>`. Boundaries are schematic and not authoritative. |

## Reproduce
```
cd analysis && python make_factors_MH2011.py && python make_factors_India_RM47.py && cd ../area_lmdi && python reconcile.py && python lmdi.py && cd ../analysis
python build_dataset_v2.py && python wf_analysis_v2.py && python make_figures_v2.py
```
Requires Python 3.9+, numpy, pandas, scipy, matplotlib, pymannkendall.

## Caveats
* 19 crop-year records (apple, pear, cherry, walnut and almonds before 2004-05; grapes and guava) are not in the Digest and are unverified; they carry 25-45% of the footprint in 1980-81 to 2000-01.
* Footprints are conditional on fixed, modelled 1996-2005 per-tonne factors; they are accounting results, not measurements or measures of water scarcity. The ranking of crops in the blue footprint changes with the factor set.
* Whether pre-2019 Digest values exclude Ladakh is not stated in the source.

## Licence
CC BY 4.0 (see LICENSE). Underlying statistics are from the Digest of Statistics, Government of Jammu & Kashmir.
