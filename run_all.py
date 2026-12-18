"""Run all five lessons and regenerate every output (6 Excel files + 1 PDF)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LESSONS = [
    "Lesson1_Regional_Sales/lesson1_regional_sales.py",
    "Lesson2_Customer_Segment/lesson2_customer_segment.py",
    "Lesson3_Top_Products/lesson3_top_products.py",
    "Lesson4_Monthly_Trend/lesson4_monthly_trend.py",
    "Lesson5_Sales_Report/lesson5_sales_report.py",
]

if __name__ == "__main__":
    for lesson in LESSONS:
        result = subprocess.run(
            [sys.executable, str(ROOT / lesson)],
            capture_output=True, text=True,
        )
        print(result.stdout, end="")
        if result.returncode != 0:
            print(result.stderr)
            raise SystemExit(f"FAILED: {lesson}")
    print("All outputs regenerated.")
