"""Load the cleaned data into SQLite and run sql/queries.sql.

Run from the project root:  python -m src.load_sqlite
"""
import sqlite3

import pandas as pd

from src.analysis import split_investors
from src.cleaning import CLEAN_PATH, ROOT

DB_PATH = ROOT / "data" / "funding.db"
SQL_PATH = ROOT / "sql" / "queries.sql"


def build_database(db_path=DB_PATH):
    deals = pd.read_csv(CLEAN_PATH)
    deals = deals[deals["is_startup"]].copy()  # investment firms are not startup funding
    deals.insert(0, "deal_id", range(1, len(deals) + 1))

    # one row per (deal, investor), so investor questions can be answered with a JOIN
    links = deals[["deal_id", "investors"]].dropna().copy()
    links["investor"] = links["investors"].apply(split_investors)
    links = links.explode("investor").dropna(subset=["investor"])[["deal_id", "investor"]]

    con = sqlite3.connect(db_path)
    deals.to_sql("funding", con, if_exists="replace", index=False)
    links.to_sql("deal_investors", con, if_exists="replace", index=False)
    return con


def read_queries(path=SQL_PATH):
    """Each query starts with a '-- title:' comment and ends with a semicolon."""
    for block in path.read_text(encoding="utf-8").split("-- title:")[1:]:
        title, sql = block.split("\n", 1)
        yield title.strip(), sql.strip()


if __name__ == "__main__":
    con = build_database()
    for title, sql in read_queries():
        print(f"\n=== {title} ===")
        print(pd.read_sql_query(sql, con).to_string(index=False))
    con.close()
