"""Retail Sales Analysis — the five-lesson Alteryx Designer workflow, in Python.

Each function is named for the Alteryx tool it mirrors, so the Python pipeline
follows the Designer canvas step for step:

    Input Data -> Select -> Data Cleansing -> Unique -> Formula (SalesAmount)
    then one branch per business question (Lessons 1-4), and a reporting
    branch (Lesson 5) that renders the regional summary to PDF.

Data is synthetic practice data (see Data/): 50 orders for an electronics
retailer, Jan-Mar 2026, plus one deliberate duplicate row and the usual
mess (mixed-case regions, padded text, numbers stored as text).
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "Data"

HIGH_VALUE_THRESHOLD = 20000


# ---------------------------------------------------------------- cleaning
def load_and_clean(data_dir: Path = DATA) -> pd.DataFrame:
    """Input Data + Select + Data Cleansing + Unique + Formula + DateTime."""
    sales = pd.read_csv(data_dir / "sales_data.csv", dtype=str, keep_default_na=False)

    # Select: text columns that should be numbers become numbers
    # (thousands separators and padding spaces are removed first).
    for col in ("Quantity", "UnitPrice"):
        sales[col] = (
            sales[col].str.replace(",", "", regex=False).str.strip()
        )
        sales[col] = pd.to_numeric(sales[col])

    # Data Cleansing: trim spaces, standardise case, keep blanks visible.
    sales["Region"] = sales["Region"].str.strip().str.title()
    sales["Region"] = sales["Region"].replace("", "(Blank)")
    sales["Product"] = sales["Product"].str.strip()
    sales["CustomerID"] = sales["CustomerID"].str.strip()
    sales["OrderID"] = pd.to_numeric(sales["OrderID"])

    # Unique: one row per OrderID (the raw file carries one deliberate duplicate).
    sales = sales.drop_duplicates(subset="OrderID", keep="first")

    # DateTime: two formats appear in the raw file; parse ISO first,
    # then fall back to dd/mm/yyyy for the remaining rows.
    parsed = pd.to_datetime(sales["OrderDate"], format="%Y-%m-%d", errors="coerce")
    fallback = pd.to_datetime(sales["OrderDate"], format="%d/%m/%Y", errors="coerce")
    sales["OrderDate"] = parsed.fillna(fallback)

    # Formula: the one calculated field every lesson builds on.
    sales["SalesAmount"] = sales["Quantity"] * sales["UnitPrice"]

    # Formula (Lesson 4): calendar month label, e.g. 2026-01.
    sales["Month"] = sales["OrderDate"].dt.strftime("%Y-%m")

    return sales.sort_values("OrderID").reset_index(drop=True)


def load_customers(data_dir: Path = DATA) -> pd.DataFrame:
    """Input Data for the customers file (joins to sales on CustomerID)."""
    return pd.read_csv(data_dir / "customers.csv", dtype=str)


# ---------------------------------------------------------------- lesson 1
def regional_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize by Region -> region_sales.xlsx"""
    out = (
        df.groupby("Region", as_index=False)
        .agg(Orders=("OrderID", "count"), SalesAmount=("SalesAmount", "sum"))
        .sort_values("SalesAmount", ascending=False)
    )
    return out


def regional_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize by Region, then Formula: average order value and sales share.

    Extends Lesson 1's regional totals with two derived columns so regions
    can be compared on order quality (AvgOrderValue) and contribution
    (SalesSharePct, shares sum to 100) as well as raw sales. Regions are
    sorted by SalesAmount descending; the blank region stays visible.
    Raises ValueError for an empty frame or a zero total.
    """
    if df.empty:
        raise ValueError("regional_performance needs at least one order")
    total = df["SalesAmount"].sum()
    if total == 0:
        raise ValueError("regional_performance needs a non-zero sales total")
    out = regional_sales(df).copy()
    out["AvgOrderValue"] = (out["SalesAmount"] / out["Orders"]).round(2)
    out["SalesSharePct"] = (100 * out["SalesAmount"] / total).round(2)
    return out.reset_index(drop=True)


# ---------------------------------------------------------------- lesson 2
def segment_sales(df: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    """Join on CustomerID, Summarize by Segment, Sort descending."""
    joined = df.merge(customers, on="CustomerID", how="left")
    out = (
        joined.groupby("Segment", as_index=False)
        .agg(Orders=("OrderID", "count"), SalesAmount=("SalesAmount", "sum"))
        .sort_values("SalesAmount", ascending=False)
    )
    return out


# ---------------------------------------------------------------- lesson 3
def high_value_orders(df: pd.DataFrame, threshold: int = HIGH_VALUE_THRESHOLD) -> pd.DataFrame:
    """Filter SalesAmount above the threshold, Sort descending."""
    out = df.loc[df["SalesAmount"] > threshold].copy()
    return out.sort_values("SalesAmount", ascending=False).reset_index(drop=True)


def top_products(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Summarize by Product, Sort descending, Sample the first n."""
    out = (
        df.groupby("Product", as_index=False)
        .agg(Orders=("OrderID", "count"), SalesAmount=("SalesAmount", "sum"))
        .sort_values("SalesAmount", ascending=False)
    )
    return out.head(n).reset_index(drop=True)


# ---------------------------------------------------------------- lesson 4
def monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize by Month -> monthly_sales.xlsx"""
    out = (
        df.groupby("Month", as_index=False)
        .agg(Orders=("OrderID", "count"), SalesAmount=("SalesAmount", "sum"))
        .sort_values("Month")
    )
    return out


def month_region_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Cross Tab: months down the side, regions across the top."""
    out = pd.crosstab(df["Month"], df["Region"], values=df["SalesAmount"], aggfunc="sum")
    out = out.fillna(0).astype(int)
    out["Total"] = out.sum(axis=1)
    return out.reset_index()


# ---------------------------------------------------------------- lesson 5
def build_report(region_df: pd.DataFrame, out_path: Path) -> Path:
    """Table + Report Text + Layout + Render: the regional summary as a PDF."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    styles = getSampleStyleSheet()
    total = int(region_df["SalesAmount"].sum())
    orders = int(region_df["Orders"].sum())
    top = region_df.iloc[0]

    doc = SimpleDocTemplate(str(out_path), pagesize=A4,
                            title="Regional Sales Report - Q1 2026")
    story = [
        Paragraph("Retail Sales Analysis - Regional Sales Report", styles["Title"]),
        Paragraph(
            f"Q1 2026 (Jan-Mar): {orders} orders, total sales of "
            f"Rs. {total:,}. Top region: {top['Region']} with "
            f"Rs. {int(top['SalesAmount']):,}. One order has no region and is "
            "kept visible below as (Blank).",
            styles["BodyText"],
        ),
        Spacer(1, 16),
    ]
    data = [["Region", "Orders", "Sales (Rs.)"]]
    for _, row in region_df.iterrows():
        data.append([row["Region"], int(row["Orders"]), f"{int(row['SalesAmount']):,}"])
    data.append(["Total", orders, f"{total:,}"])
    table = Table(data, colWidths=[180, 80, 140])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2f8a55")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#e3f3ea")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#5a6872")),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
    ]))
    story.append(table)
    doc.build(story)
    return out_path


# ---------------------------------------------------------------- outputs
def write_excel(df: pd.DataFrame, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(out_path, index=False, engine="openpyxl")
    return out_path
