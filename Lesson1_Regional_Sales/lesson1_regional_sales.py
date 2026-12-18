"""Lesson 1 - Regional Sales Performance.

Question: how much did each region sell?
New tools: Input Data, Select, Data Cleansing, Unique, Formula, Summarize,
Output Data. Output: region_sales.xlsx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from workflow import load_and_clean, regional_sales, write_excel

if __name__ == "__main__":
    df = load_and_clean()
    out = write_excel(regional_sales(df), Path(__file__).parent / "region_sales.xlsx")
    print(f"wrote {out}")
