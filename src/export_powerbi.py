"""Write the two tables used by the Power BI dashboard (2015-2019).

Run from the project root:  python -m src.export_powerbi
"""
import pandas as pd

from src.analysis import load_data, split_investors
from src.cleaning import ROOT

OUT = ROOT / "dashboard"


def export():
    _, df = load_data()
    df.insert(0, "deal_id", range(1, len(df) + 1))
    for col in ["region", "industry_vertical", "funding_stage"]:
        df[col] = df[col].fillna("Unknown")

    cols = ["deal_id", "date", "year", "startup_key", "startup_name", "industry_vertical",
            "region", "funding_stage", "amount_usd"]
    df[cols].to_csv(OUT / "funding.csv", index=False, date_format="%Y-%m-%d")

    links = df[["deal_id", "investors"]].dropna().copy()
    links["investor"] = links["investors"].apply(split_investors)
    links = links.explode("investor").dropna(subset=["investor"])
    links[["deal_id", "investor"]].to_csv(OUT / "deal_investors.csv", index=False)

    total = df["amount_usd"].sum()
    print(f"Recorded events:     {len(df)}")
    print(f"Disclosed deals:     {df['amount_usd'].count()}")
    print(f"Total funding:       ${total / 1e9:.2f}B")
    print(f"Median deal:         ${df['amount_usd'].median() / 1e6:.2f}M")
    print(f"Disclosure rate:     {df['amount_usd'].count() / len(df):.1%}")
    print(f"Top 10 deals share:  {df['amount_usd'].nlargest(10).sum() / total:.1%}")


if __name__ == "__main__":
    export()
