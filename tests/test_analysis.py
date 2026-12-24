"""Every branch of the workflow must reconcile to the same Q1 total."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from workflow import (
    DATA,
    high_value_orders,
    load_and_clean,
    load_customers,
    month_region_sales,
    monthly_sales,
    regional_performance,
    regional_sales,
    segment_sales,
    top_products,
)

import pandas as pd

TOTAL = 1_224_000


def test_cleaning_removes_duplicate_and_keeps_50_orders():
    raw = pd.read_csv(DATA / "sales_data.csv", dtype=str, keep_default_na=False)
    df = load_and_clean()
    assert len(raw) == 51  # one deliberate duplicate in the raw file
    assert len(df) == 50
    assert df["OrderID"].is_unique


def test_total_reconciles_everywhere():
    df = load_and_clean()
    assert df["SalesAmount"].sum() == TOTAL
    assert regional_sales(df)["SalesAmount"].sum() == TOTAL
    assert segment_sales(df, load_customers())["SalesAmount"].sum() == TOTAL
    assert monthly_sales(df)["SalesAmount"].sum() == TOTAL
    assert month_region_sales(df)["Total"].sum() == TOTAL


def test_headline_results():
    df = load_and_clean()
    regions = regional_sales(df).set_index("Region")["SalesAmount"]
    assert regions.idxmax() == "North" and regions["North"] == 424_400
    segments = segment_sales(df, load_customers()).set_index("Segment")["SalesAmount"]
    assert segments.idxmax() == "Consumer" and segments["Consumer"] == 571_000
    products = top_products(df, n=10).set_index("Product")["SalesAmount"]
    assert products.idxmax() == "Laptop" and products["Laptop"] == 835_000


def test_monthly_trend():
    df = load_and_clean()
    months = monthly_sales(df).set_index("Month")["SalesAmount"]
    assert months["2026-01"] == 332_300
    assert months["2026-02"] == 423_000
    assert months["2026-03"] == 468_700
    cross = month_region_sales(df).set_index("Month")
    assert cross.loc["2026-03", "West"] < cross.loc["2026-01", "West"]


def test_high_value_orders_and_top_products():
    df = load_and_clean()
    hv = high_value_orders(df)
    assert len(hv) > 0 and (hv["SalesAmount"] > 20_000).all()
    top5 = top_products(df)
    assert len(top5) == 5
    assert top5["SalesAmount"].is_monotonic_decreasing


def test_blank_region_is_kept_visible():
    df = load_and_clean()
    order = df.loc[df["OrderID"] == 1021]
    assert len(order) == 1 and order.iloc[0]["Region"] == "(Blank)"
    regions = regional_sales(df).set_index("Region")["SalesAmount"]
    assert regions["(Blank)"] == 18_000


def test_regional_performance_share_and_average():
    import pytest

    df = load_and_clean()
    perf = regional_performance(df)
    assert perf["SalesAmount"].sum() == TOTAL
    assert perf["SalesAmount"].is_monotonic_decreasing
    assert perf.iloc[0]["Region"] == "North"
    # Shares cover the whole total (allowing for rounding to 2 decimals).
    assert abs(perf["SalesSharePct"].sum() - 100.0) < 0.1
    north = perf.set_index("Region").loc["North"]
    assert north["AvgOrderValue"] == round(424_400 / north["Orders"], 2)
    assert "(Blank)" in set(perf["Region"])
    with pytest.raises(ValueError):
        regional_performance(df.iloc[0:0])
