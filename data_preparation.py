"""
Data preparation for the Palmer Penguins dataset.

Steps:
    1. Load the raw CSV (downloaded once, then reused from data/raw/)
    2. Standardise text values
    3. Fix data types and invalid numbers
    4. Handle missing values
    5. Remove duplicate rows
    6. Validate and save the cleaned file plus a short summary

Run:
    python data_preparation.py
"""

from pathlib import Path

import pandas as pd

SOURCE_URLS = [
    "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv",
    "https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv",
]

RAW_PATH = Path("data/raw/penguins.csv")
CLEAN_PATH = Path("data/processed/penguins_clean.csv")
REPORT_PATH = Path("reports/cleaning_summary.md")

CATEGORICAL_COLS = ["species", "island", "sex"]
FLOAT_COLS = ["bill_length_mm", "bill_depth_mm"]
INT_COLS = ["flipper_length_mm", "body_mass_g"]
MEASURE_COLS = FLOAT_COLS + INT_COLS
ORDER = ["species", "island"] + MEASURE_COLS + ["sex"]
VALID_SEX = ["Male", "Female"]


def load_raw():
    """Read the raw data. Download it on the first run, reuse the saved copy afterwards."""
    if RAW_PATH.exists():
        print(f"Using saved copy: {RAW_PATH}")
        df = pd.read_csv(RAW_PATH)
        df.columns = df.columns.str.strip().str.lower()
        return df[ORDER]

    df = None
    for url in SOURCE_URLS:
        try:
            candidate = pd.read_csv(url)
            candidate.columns = candidate.columns.str.strip().str.lower()
            if set(ORDER) <= set(candidate.columns):
                df = candidate
                print(f"Downloaded data from: {url}")
                break
        except Exception as err:
            print(f"Could not read {url}: {err}")

    if df is None:
        raise RuntimeError(
            "Download failed. Save the penguins CSV manually as data/raw/penguins.csv and run again."
        )

    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_PATH, index=False)
    return df[ORDER]


def clean(start):
    """Return the cleaned DataFrame and a list of log lines describing each step."""
    log = []
    df = start.copy()

    # Step 1: text columns - trim spaces, consistent capitalisation, blanks become missing
    for col in CATEGORICAL_COLS:
        df[col] = df[col].astype("string").str.strip().str.title()
        df[col] = df[col].replace({"": pd.NA})
    log.append("Trimmed spaces and standardised capitalisation in species, island and sex.")

    # Step 2: sex can only be Male or Female, anything else is treated as missing
    bad_sex = int((df["sex"].notna() & ~df["sex"].isin(VALID_SEX)).sum())
    df["sex"] = df["sex"].where(df["sex"].isin(VALID_SEX), pd.NA)
    log.append(f"sex: {bad_sex} invalid labels (not Male or Female) set to missing.")

    # Step 3: measurement columns - force numeric, invalid values become missing
    for col in MEASURE_COLS:
        before = int(df[col].isna().sum())
        df[col] = pd.to_numeric(df[col], errors="coerce")
        converted = int(df[col].isna().sum()) - before
        invalid = int((df[col] <= 0).sum())
        df[col] = df[col].where(df[col] > 0)
        log.append(
            f"{col}: {converted} non-numeric entries and {invalid} zero/negative entries set to missing."
        )

    # Step 4: rows without species or island cannot be identified, so they are dropped
    keep = df[["species", "island"]].notna().all(axis=1)
    log.append(f"Dropped {int((~keep).sum())} rows with no species or island.")
    df = df.loc[keep].copy()

    # Step 5: rows with no measurements at all carry no usable information
    empty = df[MEASURE_COLS].isna().all(axis=1)
    log.append(f"Dropped {int(empty.sum())} rows where all four body measurements are missing.")
    df = df.loc[~empty].copy()

    # Step 6: missing sex is labelled Unknown instead of being guessed
    n_sex = int(df["sex"].isna().sum())
    df["sex"] = df["sex"].fillna("Unknown")
    log.append(f"Filled {n_sex} missing sex values with 'Unknown'.")

    # Step 7: any remaining missing measurement gets the median of its species
    for col in MEASURE_COLS:
        n = int(df[col].isna().sum())
        if n:
            df[col] = df[col].fillna(df.groupby("species")[col].transform("median"))
            df[col] = df[col].fillna(df[col].median())
        log.append(f"{col}: {n} remaining missing values filled with the species median.")

    # Step 8: exact duplicate rows
    dups = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()
    log.append(f"Dropped {dups} exact duplicate rows.")

    # Step 9: final data types
    df[FLOAT_COLS] = df[FLOAT_COLS].astype("float64")
    for col in INT_COLS:
        df[col] = df[col].round().astype("int64")
    for col in CATEGORICAL_COLS:
        df[col] = df[col].astype("category")
    df = df.reset_index(drop=True)
    log.append(
        "Set data types: float for bill sizes, integer for flipper length and body mass, "
        "category for species, island and sex."
    )

    # Step 10: final checks
    assert df.isna().sum().sum() == 0, "Missing values remain"
    assert df.duplicated().sum() == 0, "Duplicates remain"
    assert (df[MEASURE_COLS] > 0).all().all(), "Non-positive measurements remain"
    assert set(df["sex"].astype(str)) <= {"Male", "Female", "Unknown"}, "Unexpected sex label"
    log.append("Final checks passed: no missing values, no duplicates, all measurements positive.")

    return df, log


def build_summary(start, df, log):
    """Create the markdown summary with a before/after comparison."""
    table = pd.DataFrame(
        {
            "dtype_before": start.dtypes.astype(str),
            "dtype_after": df.dtypes.astype(str),
            "missing_before": start.isna().sum(),
            "missing_after": df.isna().sum(),
        }
    )
    lines = [
        "# Cleaning summary",
        "",
        f"- Rows before: {len(start)}",
        f"- Rows after: {len(df)}",
        f"- Columns: {df.shape[1]}",
        "",
        "## Steps",
        "",
    ]
    lines += [f"{i}. {text}" for i, text in enumerate(log, start=1)]
    lines += [
        "",
        "## Before and after",
        "",
        "```",
        table.to_string(),
        "```",
        "",
        "## Descriptive statistics (cleaned data)",
        "",
        "```",
        df[MEASURE_COLS].describe().round(2).to_string(),
        "```",
        "",
    ]
    return "\n".join(lines)


def main():
    start = load_raw()

    print("\n--- Audit of the raw data ---")
    print(f"Shape: {start.shape}")
    print(start.dtypes.to_string())
    print("\nMissing values per column:")
    print(start.isna().sum().to_string())
    print(f"\nDuplicate rows: {int(start.duplicated().sum())}")

    df, log = clean(start)

    print("\n--- Cleaning log ---")
    for text in log:
        print("-", text)

    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_PATH, index=False)
    REPORT_PATH.write_text(build_summary(start, df, log), encoding="utf-8")

    print(f"\nSaved cleaned data to {CLEAN_PATH}")
    print(f"Saved summary to {REPORT_PATH}")
    print(f"Final shape: {df.shape}")


if __name__ == "__main__":
    main()
