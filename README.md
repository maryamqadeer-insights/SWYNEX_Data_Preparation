# SWYNEX Data Preparation

Task 1 of the SWYNEX Technologies internship: select a public dataset, clean the missing values, handle data types and document the assumptions.

## Dataset

Palmer Penguins is a public dataset of body measurements for 344 penguins from three species (Adelie, Chinstrap, Gentoo) on three islands (Biscoe, Dream, Torgersen) in Antarctica, collected between 2007 and 2009.

| Column | Meaning | Final type |
|---|---|---|
| species | Penguin species | category |
| island | Island where the penguin was observed | category |
| bill_length_mm | Bill length in millimetres | float |
| bill_depth_mm | Bill depth in millimetres | float |
| flipper_length_mm | Flipper length in millimetres | integer |
| body_mass_g | Body mass in grams | integer |
| sex | Male, Female or Unknown | category |

Source: Gorman KB, Williams TD, Fraser WR (2014). *PLoS ONE* 9(3): e90081. Data collected at Palmer Station LTER and released under CC0. The CSV is read from the public `seaborn-data` repository on GitHub.

## What was done

1. Loaded the raw file and checked its shape, data types, missing values and duplicates.
2. Standardised spacing and capitalisation in the text columns.
3. Converted the measurement columns to numbers and marked invalid values (text, zero, negative) as missing.
4. Dropped rows that cannot be used: no species or island, or no body measurements at all.
5. Handled the remaining missing values (see assumptions below).
6. Removed exact duplicate rows.
7. Set the final data types and ran checks that confirm no missing values, no duplicates and only positive measurements.
8. Saved the cleaned data and a summary with exact row counts for every step.

## Assumptions

| Issue | Decision | Reason |
|---|---|---|
| Different spacing or capitalisation in text | Standardised | These are formatting differences, not new categories |
| Sex other than Male or Female | Treated as missing | Only two valid labels exist |
| Non-numeric, zero or negative measurements | Treated as missing | A body measurement cannot be zero or negative |
| Row with no species or island | Dropped | It cannot be placed in any group |
| Row with no body measurements | Dropped | Filling every value would invent data |
| Missing sex | Labelled `Unknown` | Sex cannot be inferred reliably from the other columns |
| Any other missing measurement | Filled with the median of the same species | The median is not affected by extreme values |
| Exact duplicate rows | Dropped | Same record entered twice |
| Outliers | Kept | Measurements vary naturally between species |

## Repository structure


SWYNEX-Data-Preparation/
├── data_preparation.ipynb      Notebook with the full workflow and notes
├── data_preparation.py         Same workflow as a script
├── requirements.txt            Python package needed
├── data/
│   ├── raw/penguins.csv            Original data
│   └── processed/penguins_clean.csv    Cleaned data
└── reports/
    └── cleaning_summary.md     Counts for every step, before and after table


## How to run

Install the package:


pip install -r requirements.txt


Run the script:

python data_preparation.py

Or open `data_preparation.ipynb` in Jupyter or Google Colab and run all cells. Both versions give the same result. The raw file is downloaded on the first run, so an internet connection is needed once.

## Result

The exact number of rows, missing values and changes at every step is in [`reports/cleaning_summary.md`](reports/cleaning_summary.md). The cleaned file is [`data/processed/penguins_clean.csv`](data/processed/penguins_clean.csv).
