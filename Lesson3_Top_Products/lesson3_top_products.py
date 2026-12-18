"""Lesson 3 - Top Products & High-Value Orders.

Question: which orders are above Rs. 20,000, and what are the top 5 products?
New tools: Filter, Sample.
Outputs: high_value_orders.xlsx, top_products.xlsx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from workflow import high_value_orders, load_and_clean, top_products, write_excel

if __name__ == "__main__":
    df = load_and_clean()
    here = Path(__file__).parent
    cols = ["OrderID", "OrderDate", "CustomerID", "Region", "Product",
            "Quantity", "UnitPrice", "SalesAmount"]
    print("wrote", write_excel(high_value_orders(df)[cols], here / "high_value_orders.xlsx"))
    print("wrote", write_excel(top_products(df), here / "top_products.xlsx"))
