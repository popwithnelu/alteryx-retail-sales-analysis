"""Lesson 4 - Monthly Sales Trend.

Question: how do sales change month by month, by region?
New tools: DateTime, Cross Tab.
Outputs: monthly_sales.xlsx, month_region_sales.xlsx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from workflow import load_and_clean, month_region_sales, monthly_sales, write_excel

if __name__ == "__main__":
    df = load_and_clean()
    here = Path(__file__).parent
    print("wrote", write_excel(monthly_sales(df), here / "monthly_sales.xlsx"))
    print("wrote", write_excel(month_region_sales(df), here / "month_region_sales.xlsx"))
