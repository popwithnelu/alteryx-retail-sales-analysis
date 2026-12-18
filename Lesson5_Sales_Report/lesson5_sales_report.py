"""Lesson 5 - Sales Summary Report.

Question: can we produce a ready-to-share PDF report?
New tools: Table, Report Text, Layout, Render.
Output: region_report.pdf (the Lesson 1 regional summary, rendered)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from workflow import build_report, load_and_clean, regional_sales

if __name__ == "__main__":
    df = load_and_clean()
    out = build_report(regional_sales(df), Path(__file__).parent / "region_report.pdf")
    print(f"wrote {out}")
