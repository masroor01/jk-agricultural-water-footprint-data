# Jammu & Kashmir Agricultural Water Footprint Data, 1960–61 to 2020–21

Decadal crop production and water footprint (green, blue, grey) accounts for 23 major crops
in Jammu & Kashmir, India, across seven decadal cross-sections from 1960–61 to 2020–21.

This dataset underlies the water footprint decomposition and trend analysis submitted for
peer review. It is provided here to support replication and independent verification of the
results.

## Contents

| File | Description | Units |
|---|---|---|
| `data/production_000_tonnes.csv` | Crop production by decade | '000 tonnes |
| `data/total_water_footprint_m3.csv` | Total water footprint by decade (green + blue + grey) | m³ |
| `data/green_water_footprint_m3.csv` | Green water footprint by decade | m³ |
| `data/blue_water_footprint_m3.csv` | Blue water footprint by decade | m³ |
| `data/grey_water_footprint_m3.csv` | Grey water footprint by decade | m³ |

Each file has one row per crop (23 crops) plus a `Total` row, and one column per decadal
point (1960–61, 1970–71, 1980–81, 1990–91, 2000–01, 2010–11, 2020–21).

## Method

Water footprints were estimated as WF = Q × WFF, where Q is crop production and WFF is the
crop- and colour-specific water footprint factor (m³ tonne⁻¹) reported by Mekonnen & Hoekstra
(2010, *The green, blue and grey water footprint of crops and derived crop products*,
UNESCO-IHE Value of Water Research Report Series No. 47). A single global-average WFF per crop
is applied across all seven decades.

## Sources

- **Production data**: Directorate of Horticulture, Jammu and Kashmir; Digest of Statistics,
  Government of Jammu and Kashmir.
- **Water footprint factors**: Mekonnen, M. M., & Hoekstra, A. Y. (2010, 2011).

## Note on totals

`Total` rows are reproduced as reported in the source study. In a small number of decadal
points the `Total` row differs from the column sum of green + blue + grey water footprint by
a few m³ (≤4 m³ out of totals in the millions) — an artefact of rounding in the underlying
per-crop water footprint factors, not a data-entry error.

## License

Data released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please cite
the associated manuscript when reusing this data.

## Citation

Bhat, I. F., Shaheen, F. A., Majid, M., & Qazi, M. R. *Beyond Crop Diversification: Six
Decades of Agricultural Water Footprint Dynamics in the Western Himalayas.* Manuscript
submitted for publication.
