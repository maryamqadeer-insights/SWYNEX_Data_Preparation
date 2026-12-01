# Cleaning summary

- Rows before: 344
- Rows after: 342
- Columns: 7

## Steps

1. Trimmed spaces and standardised capitalisation in species, island and sex.
2. sex: 0 invalid labels (not Male or Female) set to missing.
3. bill_length_mm: 0 non-numeric entries and 0 zero/negative entries set to missing.
4. bill_depth_mm: 0 non-numeric entries and 0 zero/negative entries set to missing.
5. flipper_length_mm: 0 non-numeric entries and 0 zero/negative entries set to missing.
6. body_mass_g: 0 non-numeric entries and 0 zero/negative entries set to missing.
7. Dropped 0 rows with no species or island.
8. Dropped 2 rows where all four body measurements are missing.
9. Filled 9 missing sex values with 'Unknown'.
10. bill_length_mm: 0 remaining missing values filled with the species median.
11. bill_depth_mm: 0 remaining missing values filled with the species median.
12. flipper_length_mm: 0 remaining missing values filled with the species median.
13. body_mass_g: 0 remaining missing values filled with the species median.
14. Dropped 0 exact duplicate rows.
15. Set data types: float for bill sizes, integer for flipper length and body mass, category for species, island and sex.
16. Final checks passed: no missing values, no duplicates, all measurements positive.

## Before and after

```
                  dtype_before dtype_after  missing_before  missing_after
species                 object    category               0              0
island                  object    category               0              0
bill_length_mm         float64     float64               2              0
bill_depth_mm          float64     float64               2              0
flipper_length_mm      float64       int64               2              0
body_mass_g            float64       int64               2              0
sex                     object    category              11              0
```

## Descriptive statistics (cleaned data)

```
       bill_length_mm  bill_depth_mm  flipper_length_mm  body_mass_g
count          342.00         342.00             342.00       342.00
mean            43.92          17.15             200.92      4201.75
std              5.46           1.97              14.06       801.95
min             32.10          13.10             172.00      2700.00
25%             39.22          15.60             190.00      3550.00
50%             44.45          17.30             197.00      4050.00
75%             48.50          18.70             213.00      4750.00
max             59.60          21.50             231.00      6300.00
```
