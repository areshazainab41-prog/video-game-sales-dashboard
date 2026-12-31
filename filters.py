"""Data loading, cleaning and filtering functions."""
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent / "data"
REGION_COLS = ["na_sales", "pal_sales", "jp_sales", "other_sales"]
NUMERIC_COLS = ["critic_score", "total_sales"] + REGION_COLS
TEXT_COLS = ["title", "console", "genre", "publisher", "developer"]


def load_raw_data():
    """Read the first CSV file found in the data/ folder."""
    files = sorted(DATA_DIR.glob("*.csv"))
    if not files:
        raise FileNotFoundError("Put your CSV file inside the data/ folder.")
    return pd.read_csv(files[0])


def clean_data(raw):
    """Return a cleaned copy of the raw data."""
    df = raw.drop_duplicates().copy()

    # 1. Image paths and website update dates are not useful for analysis
    df = df.drop(columns=["img", "last_update"], errors="ignore")

    # 2. Make sure numbers are numbers and dates are dates
    for col in NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
    df["release_year"] = df["release_date"].dt.year

    # 3. Remove extra spaces and label missing categories
    for col in TEXT_COLS:
        df[col] = df[col].str.strip().fillna("Unknown")

    # Missing sales, scores and dates stay empty: inventing them would mislead the charts
    return df.reset_index(drop=True)


def apply_filters(df, dates=None, genres=None, consoles=None, publishers=None,
                  numeric_col=None, numeric_range=None, search=""):
    """Apply the sidebar filters. An empty or None filter changes nothing."""
    out = df
    if dates:
        start, end = pd.Timestamp(dates[0]), pd.Timestamp(dates[1])
        out = out[out["release_date"].between(start, end)]
    if genres:
        out = out[out["genre"].isin(genres)]
    if consoles:
        out = out[out["console"].isin(consoles)]
    if publishers:
        out = out[out["publisher"].isin(publishers)]
    if numeric_col and numeric_range:
        out = out[out[numeric_col].between(*numeric_range)]
    if search.strip():
        # Search every text column, including new ones in another dataset
        text = out.select_dtypes(exclude=["number", "datetime"]).fillna("").astype(str)
        found = text.apply(lambda c: c.str.contains(search.strip(), case=False, regex=False))
        out = out[found.any(axis=1)]
    return out
