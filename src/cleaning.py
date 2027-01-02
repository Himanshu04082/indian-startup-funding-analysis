"""Cleaning pipeline. Rebuild the clean CSV with: python -m src.cleaning"""
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "startup_funding.csv"


CLEAN_PATH = ROOT / "data" / "processed" / "startup_funding_clean.csv"


_ARTIFACT_MAP = {
    chr(92) + chr(92) + "xc2" + chr(92) + chr(92) + "xa0": " ",
    chr(92) + chr(92) + "xe2" + chr(92) + chr(92) + "x80" + chr(92) + chr(92) + "x99": "'",
    chr(92) + chr(92) + "xe2" + chr(92) + chr(92) + "x80" + chr(92) + chr(92) + "x98": "'",
    chr(92) + chr(92) + "xe2" + chr(92) + chr(92) + "x80" + chr(92) + chr(92) + "x93": "-",
    chr(92) + chr(92) + "xe2" + chr(92) + chr(92) + "x80" + chr(92) + chr(92) + "x94": "-",
    chr(92) + chr(92) + "n": " ",
    chr(92) + chr(39): "'",
}


_GENERIC_HEX_ARTIFACT = re.compile(chr(92) + chr(92) + r"x[a-fA-F0-9]{2}")


def clean_text(series):
    s = series.astype(str)
    for artifact, replacement in _ARTIFACT_MAP.items():
        s = s.str.replace(artifact, replacement, regex=False)
    s = s.str.replace(_GENERIC_HEX_ARTIFACT, "", regex=True)
    s = s.apply(lambda x: unicodedata.normalize("NFKC", x) if isinstance(x, str) else x)
    s = s.str.replace(r"\s+", " ", regex=True).str.strip()
    s = s.replace({"nan": np.nan, "None": np.nan, "": np.nan})
    return s


def clean_dates(series):
    s = series.astype(str).str.strip()
    s = s.str.replace(".", "/", regex=False).str.replace("//", "/", regex=False)
    s = s.str.replace(r"^(\d{2})/(\d{2})(\d{4})$", r"\1/\2/\3", regex=True)
    s = s.str.replace(r"/(\d{3})$", lambda m: "/2" + m.group(1), regex=True)
    return pd.to_datetime(s, format="%d/%m/%Y", errors="coerce")


def clean_amount(series):
    s = series.astype(str).str.replace(",", "", regex=False).str.replace("$", "", regex=False)
    s = s.str.replace("+", "", regex=False)  # "14,342,000+" is a real amount
    s = s.str.strip().str.lower()
    s = s.replace({"undisclosed": np.nan, "unknown": np.nan, "nan": np.nan, "n/a": np.nan, "-": np.nan})
    return pd.to_numeric(s, errors="coerce")


SECTOR_MAP = {
    "ecommerce": "E-Commerce", "e-commerce": "E-Commerce", "e commerce": "E-Commerce",
    "e-commerce & m-commerce platform": "E-Commerce",
    "ecommerce marketplace": "E-Commerce", "ecommerce platform": "E-Commerce",
    "online ecommerce marketplace": "E-Commerce",
    "consumer internet": "Consumer Internet",
    "technology": "Technology", "it": "Technology", "information technology": "Technology",
    "big data & analytics platform": "Technology",
    "healthcare": "Healthcare", "health and wellness": "Healthcare",
    "finance": "Finance",
    "fintech": "FinTech", "fin-tech": "FinTech",
    "logistics": "Logistics", "logistics tech": "Logistics",
    "education": "Education", "online education platform": "Education",
    "ed-tech": "EdTech", "edtech": "EdTech",
    "food & beverage": "Food & Beverage", "food and beverage": "Food & Beverage",
    "food & beverages": "Food & Beverage", "food and beverages": "Food & Beverage",
    "food": "Food & Beverage", "food delivery platform": "Food & Beverage",
    "online food delivery": "Food & Beverage",
    "transportation": "Transportation", "transport": "Transportation",
    "real estate": "Real Estate", "saas": "SaaS",
    "others": "Others", "services": "Others",
    "automobile": "Automobile", "social media": "Social Media",
    "fmcg": "FMCG", "hospitality": "Hospitality",
}


STAGE_MAP = {
    "seed funding": "Seed Funding", "seed": "Seed Funding", "seed round": "Seed Funding",
    "seed funding round": "Seed Funding",
    "privateequity": "Private Equity", "debt-funding": "Debt Funding", "debt": "Debt Funding",
    "pre series a": "Pre-Series A", "series b (extension)": "Series B",
    "angel": "Seed/Angel Funding", "angel round": "Seed/Angel Funding",
    "angel funding": "Seed/Angel Funding", "crowd funding": "Crowd Funding",
    "seed/ angel funding": "Seed/Angel Funding", "seed / angel funding": "Seed/Angel Funding",
    "seed/angel funding": "Seed/Angel Funding", "seed / angle funding": "Seed/Angel Funding",
    "angel / seed funding": "Seed/Angel Funding",
    "private equity": "Private Equity", "private equity round": "Private Equity",
    "debt funding": "Debt Funding", "pre-series a": "Pre-Series A",
    "series a": "Series A", "series b": "Series B", "series c": "Series C",
    "series d": "Series D", "series e": "Series E", "series f": "Series F",
    "series g": "Series G", "series h": "Series H",
    "corporate round": "Corporate Round", "venture round": "Venture Round",
    "venture": "Venture Round", "equity": "Equity", "funding round": "Other",
    "maiden round": "Other",
}


CITY_MAP = {
    "bangalore": "Bengaluru", "bengaluru": "Bengaluru", "bengaluru and gurugram": "Bengaluru",
    "gurgaon": "Gurugram", "gurugram": "Gurugram",
    "new delhi": "Delhi", "delhi": "Delhi", "delhi & cambridge": "Delhi",
    "ahemadabad": "Ahmedabad", "ahemdabad": "Ahmedabad", "ahmedabad": "Ahmedabad",
    "bhubneswar": "Bhubaneswar", "bhubaneswar": "Bhubaneswar",
    "kolkatta": "Kolkata", "kolkata": "Kolkata", "kormangala": "Bengaluru",
    "nw delhi": "Delhi", "andheri": "Mumbai", "chembur": "Mumbai", "taramani": "Chennai",
    "sfo": "San Francisco", "us": "USA", "usa": "USA", "san jose,": "San Jose",
    "missourie": "Missouri",
}


def standardize_category(series, mapping):
    key = series.str.strip().str.lower()
    mapped = key.map(mapping)
    return mapped.where(mapped.notna(), series.str.strip())


def clean_city(series):
    s = series.fillna("")
    primary = s.str.split(r"[/&]|\band\b", regex=True).str[0].str.strip()
    mapped = standardize_category(primary, CITY_MAP)
    return mapped.replace({"": np.nan, "India": np.nan})


STARTUP_ALIASES = {
    "ola": "olacabs", "oyo": "oyorooms", "paytmmarketplace": "paytm",
    "flipkartcom": "flipkart", "lenskartcom": "lenskart", "firstcrycom": "firstcry",
    "topprcom": "toppr", "cardekhocom": "cardekho", "healthianscom": "healthians",
    "wooplrcom": "wooplr", "1mghealthkartplus": "1mg", "rapidobiketaxi": "rapido",
    "urbanclaptechnologiespvtltd": "urbanclap",
}


def resolve_startup_entity(series):
    name = series.str.strip().str.strip('"')
    key = name.str.lower().str.replace(r"[^a-z0-9]", "", regex=True).replace(STARTUP_ALIASES)
    return name, key


# Rows where the "startup" is an investment or established financial firm, so the amount
# is not startup funding (the source's own sub-vertical says so for the first four).
NON_STARTUPS = {"truenorth", "alteriacapital", "piventures", "epiqcapital", "edelweiss"}


SUSPICIOUS_THRESHOLD = 2_500_000_000  # just above Flipkart/Paytm's largest verified rounds


def flag_outliers(df):
    df = df.copy()
    df["amount_usd_original"] = df["amount_usd"].copy()
    df["is_flagged_outlier"] = False
    df["outlier_reason"] = None

    rapido_mask = (df["startup_name"].str.contains("Rapido", case=False, na=False)
                   & (df["amount_usd"] > SUSPICIOUS_THRESHOLD))
    df.loc[rapido_mask, "is_flagged_outlier"] = True
    df.loc[rapido_mask, "outlier_reason"] = (
        "Recorded amount ($3.9B) exceeds even Flipkart/Paytm's largest verified rounds "
        "for a Series B bike-taxi round; treated as a data-entry error. "
        "Original value preserved in amount_usd_original; amount_usd set to NaN so it "
        "is excluded from totals."
    )
    df.loc[rapido_mask, "amount_usd"] = np.nan
    return df


# Documented corrections; the *_raw columns keep the source values.
COMPANY_SECTOR = {"flipkart": "E-Commerce"}   # one company, several source labels


COMPANY_CITY = {"paytm": "Noida"}             # HQ; some source rows say Bengaluru / Delhi


NCR_CITIES = {"Delhi", "Gurugram", "Noida", "Faridabad", "Nw Delhi"}


_INTL_CITIES = {"San Francisco", "Menlo Park", "California", "New York", "Singapore", "London", "Dubai", "San Jose"}


FINAL_COLS = [
    "date", "year", "month", "month_num",
    "startup_name_raw", "startup_name", "startup_key",
    "industry_vertical_raw", "industry_vertical", "sub_vertical_raw",
    "city_raw", "city", "region", "is_startup",
    "investors_raw", "investors",
    "funding_stage_raw", "funding_stage",
    "amount_usd_original", "amount_usd", "is_flagged_outlier", "outlier_reason",
    "remarks_raw",
]


def count_encoding_artifacts(frame, cols):
    """Number of cells that still contain literal \\xNN encoding artifacts."""
    return sum(frame[c].astype(str).str.contains(_GENERIC_HEX_ARTIFACT, regex=True, na=False).sum()
               for c in cols)


def apply_company_overrides(df):
    """Documented per-company corrections, plus the Delhi NCR region column."""
    df = df.copy()
    df["industry_vertical"] = df["startup_key"].map(COMPANY_SECTOR).fillna(df["industry_vertical"])
    df["city"] = df["startup_key"].map(COMPANY_CITY).fillna(df["city"])
    df["region"] = df["city"].mask(df["city"].isin(NCR_CITIES), "Delhi NCR")
    return df


def run_pipeline(raw_path=RAW_PATH, clean_path=CLEAN_PATH):
    raw = pd.read_csv(raw_path)
    raw.columns = raw.columns.str.strip().str.replace(r"\s+", "_", regex=True).str.lower()
    raw = raw.rename(columns={
        "date_dd/mm/yyyy": "date_raw", "startup_name": "startup_name_raw",
        "industry_vertical": "industry_vertical_raw", "subvertical": "sub_vertical_raw",
        "city_location": "city_raw", "investors_name": "investors_raw",
        "investmentntype": "funding_stage_raw", "amount_in_usd": "amount_usd_raw",
        "remarks": "remarks_raw",
    })
    missing = {"date_raw", "startup_name_raw", "industry_vertical_raw", "city_raw",
               "investors_raw", "funding_stage_raw", "amount_usd_raw"} - set(raw.columns)
    if missing:
        raise ValueError(f"{raw_path}: required columns not found: {sorted(missing)}")
    n_raw = len(raw)

    text_cols = ["startup_name_raw", "industry_vertical_raw", "sub_vertical_raw", "city_raw",
                 "investors_raw", "funding_stage_raw", "amount_usd_raw", "date_raw", "remarks_raw"]
    df = raw.copy()
    for col in text_cols:
        df[col] = clean_text(df[col])

    df["date"] = clean_dates(df["date_raw"])
    df["amount_usd"] = clean_amount(df["amount_usd_raw"])
    assert pd.api.types.is_numeric_dtype(df["amount_usd"])

    df["industry_vertical"] = standardize_category(df["industry_vertical_raw"].fillna(""), SECTOR_MAP)
    df.loc[df["industry_vertical_raw"].isna(), "industry_vertical"] = np.nan

    df["funding_stage"] = standardize_category(df["funding_stage_raw"].fillna(""), STAGE_MAP)
    df.loc[df["funding_stage_raw"].isna(), "funding_stage"] = np.nan

    df["city"] = clean_city(df["city_raw"])

    df["startup_name"], df["startup_key"] = resolve_startup_entity(df["startup_name_raw"])

    df = apply_company_overrides(df)

    df = flag_outliers(df)
    df["is_startup"] = ~df["startup_key"].isin(NON_STARTUPS)

    df["investors"] = df["investors_raw"]

    df = df.drop_duplicates(subset=["startup_name", "date", "amount_usd_original"])

    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["month_num"] = df["date"].dt.month

    df = df[FINAL_COLS]

    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    assert (df["amount_usd"].dropna() >= 0).all()
    assert df["year"].dropna().between(2014, 2021).all()

    df.to_csv(clean_path, index=False)
    print(f"Raw rows: {n_raw} | Clean rows: {len(df)} | Missing amount: {df['amount_usd'].isna().sum()} | Flagged outliers: {int(df['is_flagged_outlier'].sum())}")
    return df


if __name__ == "__main__":
    run_pipeline()
