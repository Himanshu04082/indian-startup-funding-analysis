"""Checks for problems found during review. Run from the project root:  python -m pytest"""
import pandas as pd
import pytest

from src.analysis import split_investors
from src.cleaning import CLEAN_PATH, NON_STARTUPS, clean_amount


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(CLEAN_PATH)


def test_amount_with_plus_sign_is_kept():
    assert clean_amount(pd.Series(["14,342,000+"])).iloc[0] == 14_342_000


def test_undisclosed_amount_is_missing():
    assert clean_amount(pd.Series(["undisclosed"])).isna().all()


def test_name_variants_share_one_key(df):
    names = df["startup_name"].str.lower()
    assert df.loc[names.isin(["ola", "ola cabs", "olacabs"]), "startup_key"].nunique() == 1


def test_softbank_variants_are_grouped():
    assert split_investors("Softbank, SoftBank Vision Fund") == ["SoftBank"]


def test_investment_firms_are_flagged(df):
    assert not df.loc[df["startup_key"].isin(NON_STARTUPS), "is_startup"].any()


def test_paytm_is_in_noida(df):
    assert set(df.loc[df["startup_key"] == "paytm", "city"]) == {"Noida"}


def test_no_rows_lost(df):
    assert len(df) == 3044
