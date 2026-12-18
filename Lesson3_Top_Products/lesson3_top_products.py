"""Lesson 3 - Top Products & High-Value Orders.

Question: which orders are above Rs. 20,000, and what are the top 5 products?
New tools: Filter, Sample.
Outputs: high_value_orders.xlsx, top_products.xlsx
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from workflow import high_value_orders, load_and_clean, top_products, write_excel

HERE = Path(__file__).resolve().parent


def main() -> None:
    sales = load_and_clean()
    high = high_value_orders(sales)
    top = top_products(sales)
    write_excel(high, HERE / "high_value_orders.xlsx")
    write_excel(top, HERE / "top_products.xlsx")
    print(high.to_string(index=False))
    print(top.to_string(index=False))


if __name__ == "__main__":
    main()
