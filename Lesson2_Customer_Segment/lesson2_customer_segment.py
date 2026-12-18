"""Lesson 2 - Customer Segment Sales.

Question: which customer segment brings the most sales?
New tools: Join (customers on CustomerID), Sort.
Output: segment_sales.xlsx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from workflow import load_and_clean, load_customers, segment_sales, write_excel

if __name__ == "__main__":
    df = load_and_clean()
    out = write_excel(
        segment_sales(df, load_customers()),
        Path(__file__).parent / "segment_sales.xlsx",
    )
    print(f"wrote {out}")
