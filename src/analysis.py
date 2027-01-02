"""Analysis functions used by notebooks/analysis.ipynb."""
import re
from itertools import combinations

import networkx as nx
import pandas as pd

from src.cleaning import CLEAN_PATH

ANALYSIS_START_YEAR = 2015


ANALYSIS_END_YEAR = 2019


def load_data(path=CLEAN_PATH):
    # Note: the "E-Commerce & M-Commerce platform" -> "E-Commerce" merge is applied
    # at the source, in cleaning.py SECTOR_MAP -- not patched here. This keeps
    # one source of truth: the CSV on disk already reflects the merged categories.
    df_clean = pd.read_csv(path, parse_dates=["date"])
    df_analysis = df_clean[df_clean["year"].between(ANALYSIS_START_YEAR, ANALYSIS_END_YEAR)
                           & df_clean["is_startup"]].copy()
    return df_clean, df_analysis


def format_money(value):
    if pd.isna(value):
        return "N/A"
    abs_v = abs(value)
    if abs_v >= 1e9:
        return f"${value/1e9:.2f}B"
    if abs_v >= 1e6:
        return f"${value/1e6:.1f}M"
    if abs_v >= 1e3:
        return f"${value/1e3:.0f}K"
    return f"${value:.0f}"


INVESTOR_FAMILIES = [
    (r"softbank", "SoftBank"), (r"^sequoia", "Sequoia Capital"),
    (r"^accel( |$)", "Accel Partners"), (r"^tiger global", "Tiger Global"),
    (r"^saif", "SAIF Partners"), (r"^kalaari", "Kalaari Capital"),
    (r"^blume", "Blume Ventures"),
]


def normalize_investor_name(name):
    key = name.strip().lower().rstrip(".")
    for pattern, label in INVESTOR_FAMILIES:
        if re.search(pattern, key):
            return label
    return name.strip()


def split_investors(value):
    """One entry per firm. 'and' / '&' are split only when a tracked firm is named,
    so firms such as 'Bennett, Coleman and Company' are not broken up further."""
    names = []
    for part in value.split(","):
        pieces = [part]
        if re.search(r"softbank|sequoia|accel|tiger global|saif|kalaari|blume", part, re.I):
            pieces = re.split(r"\s+and\s+|\s*&\s*|\.\s+", part)
        for piece in pieces:
            low = piece.strip().lower().rstrip(".")
            if low and low not in ("others", "other investors", "existing investors", "nan", "n/a", "-") \
                    and "undisclosed" not in low:
                names.append(normalize_investor_name(piece))
    return list(dict.fromkeys(names))


def funding_trend_by_year(data):
    recorded = data.groupby("year").size().rename("recorded_events")
    disclosed = data.dropna(subset=["amount_usd"]).groupby("year").agg(
        disclosed_funding_deals=("amount_usd", "count"),
        total_funding=("amount_usd", "sum"),
    )
    return pd.concat([recorded, disclosed], axis=1).sort_index()


MIN_DEALS_FOR_SECTOR_RANKING = 5


def top_funded_sectors(data, n=10, min_deals=MIN_DEALS_FOR_SECTOR_RANKING):
    recorded = data.groupby("industry_vertical").size().rename("recorded_events")
    disclosed = data.dropna(subset=["amount_usd"]).groupby("industry_vertical")["amount_usd"].agg(
        disclosed_funding_deals="count", total_funding="sum", median_deal="median"
    )
    combined = pd.concat([recorded, disclosed], axis=1)
    eligible = combined[combined["disclosed_funding_deals"].fillna(0) >= min_deals]
    return eligible.sort_values("total_funding", ascending=False).head(n)


def city_wise_funding(data, n=10):
    recorded = data.groupby("region").size().rename("recorded_events")
    disclosed = data.dropna(subset=["amount_usd"]).groupby("region")["amount_usd"].agg(
        disclosed_funding_deals="count", total_funding="sum"
    )
    combined = pd.concat([recorded, disclosed], axis=1)
    return combined.sort_values("total_funding", ascending=False).head(n)


def sector_city_matrix(data, top_sectors=6, top_cities=6):
    top_s = top_funded_sectors(data, top_sectors).index
    overseas = {"Menlo Park", "California", "San Francisco", "New York", "Singapore",
                "London", "Dubai", "San Jose", "San Jose,", "Palo Alto", "Santa Monica",
                "Tulangan", "US", "USA", "SFO", "Seattle", "Boston", "Dallas"}
    ranked = city_wise_funding(data, 50).index
    top_c = [c for c in ranked if c not in overseas][:top_cities]  # Indian regions only
    subset = data[data["industry_vertical"].isin(top_s) & data["region"].isin(top_c)].dropna(subset=["amount_usd"])
    return subset.pivot_table(index="region", columns="industry_vertical", values="amount_usd",
                               aggfunc="sum", fill_value=0)


def funding_by_stage(data):
    stage_order = ["Seed Funding", "Seed/Angel Funding", "Pre-Series A", "Series A", "Series B",
                   "Series C", "Series D", "Series E", "Series F", "Series G", "Private Equity",
                   "Debt Funding", "Venture Round", "Corporate Round"]
    recorded = data.groupby("funding_stage").size().rename("recorded_events")
    disclosed = data.dropna(subset=["amount_usd"]).groupby("funding_stage")["amount_usd"].agg(
        disclosed_funding_deals="count", total_funding="sum", median_ticket="median"
    )
    combined = pd.concat([recorded, disclosed], axis=1)
    combined = combined.reindex([s for s in stage_order if s in data["funding_stage"].unique()])
    return combined.dropna(how="all")


def mean_vs_median_by_sector(data, min_deals=15, n=10):
    counts = data.dropna(subset=["amount_usd"]).groupby("industry_vertical")["amount_usd"].count()
    eligible = counts[counts >= min_deals].index
    top_s = top_funded_sectors(data[data["industry_vertical"].isin(eligible)], n, min_deals=1).index
    subset = data[data["industry_vertical"].isin(top_s)].dropna(subset=["amount_usd"])
    return subset.groupby("industry_vertical")["amount_usd"].agg(
        mean_funding="mean", median_funding="median"
    ).loc[top_s]


def repeat_funding_events(data, n=15):
    display_name = data.groupby("startup_key")["startup_name"].agg(lambda x: x.mode().iloc[0])
    recorded_events = data.groupby("startup_key").size().rename("recorded_events")
    known_total = data.dropna(subset=["amount_usd"]).groupby("startup_key")["amount_usd"].sum().rename("known_total_funding")
    disclosed_count = data.dropna(subset=["amount_usd"]).groupby("startup_key").size().rename("disclosed_funding_deals")

    grouped = pd.concat([display_name, recorded_events, disclosed_count, known_total], axis=1)
    grouped["known_total_funding"] = grouped["known_total_funding"].fillna(0)
    grouped["disclosed_funding_deals"] = grouped["disclosed_funding_deals"].fillna(0).astype(int)
    grouped = grouped.sort_values("recorded_events", ascending=False)
    return grouped.head(n).set_index("startup_name")


def startup_timeline(data, name_query):
    subset = data[data["startup_name"].str.contains(name_query, case=False, na=False)]
    all_events = subset.sort_values("date")[["date", "amount_usd", "funding_stage", "investors"]]
    return all_events


def time_between_events(data):
    # uses all recorded events with a valid date, disclosed or not
    temp = data.dropna(subset=["date"]).sort_values(["startup_key", "date"])
    gaps = temp.groupby("startup_key")["date"].diff().dt.days
    return gaps.dropna()


def top_investors(data, n=15):
    temp = data.dropna(subset=["investors"]).copy()
    temp["investors"] = temp["investors"].apply(split_investors)
    temp = temp.explode("investors").dropna(subset=["investors"])

    return (
        temp.groupby("investors")
        .agg(deals_participated=("startup_name", "count"),
             startups_backed=("startup_key", "nunique"),
             funding_across_participated_deals=("amount_usd", "sum"))
        .sort_values("deals_participated", ascending=False)
        .head(n)
    )


def build_coinvestment_graph(data, top_n_investors=20):
    temp = data.dropna(subset=["investors"]).copy()
    temp["investor_list"] = temp["investors"].apply(split_investors)
    top_investor_names = set(top_investors(data, top_n_investors).index)

    G = nx.Graph()
    for investor_list in temp["investor_list"]:
        relevant = [i for i in investor_list if i in top_investor_names]
        for a, b in combinations(sorted(set(relevant)), 2):
            if G.has_edge(a, b):
                G[a][b]["weight"] += 1
            else:
                G.add_edge(a, b, weight=1)
    return G


def month_of_year_pattern(data):
    return data.groupby("month_num").size().rename("recorded_events").to_frame()
