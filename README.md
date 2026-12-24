# Retail Sales Analysis – Alteryx Designer

A five-lesson learning project based on an Alteryx Designer workflow. One pipeline takes raw, messy sales data for an electronics retailer, cleans it, and answers five business questions. It produces six Excel outputs and an automated PDF report.

The Alteryx workflow is recreated here in Python (`workflow.py`), with every step named after the Designer tool it mirrors, so the project runs anywhere — no Alteryx licence needed. Each lesson folder holds that lesson's script and its output file, exactly like the Designer version.

## Business questions

| Lesson | Use case | Question | New tools |
|---|---|---|---|
| 1 | Regional Sales Performance | How much did each region sell? | Input Data, Select, Data Cleansing, Unique, Formula, Summarize, Output Data |
| 2 | Customer Segment Sales | Which customer segment brings the most sales? | Join, Sort |
| 3 | Top Products & High-Value Orders | Which orders are above ₹20,000, and what are the top 5 products? | Filter, Sample |
| 4 | Monthly Sales Trend | How do sales change month by month, by region? | DateTime, Cross Tab |
| 5 | Sales Summary Report | Can we produce a ready-to-share PDF report? | Table, Report Text, Layout, Render |

Each lesson builds on the previous one, so Lesson 5 contains all five branches.

## Workflow design

The shared cleaning steps prepare the data once. The Formula output then branches into one path per business question, and each path ends in its own output file. Colours follow the tool's tab in the Designer palette.

```mermaid
flowchart LR
    IN[/"Input Data<br/>sales_data.csv"/] --> SEL["Select<br/>text to numbers"]
    SEL --> DC["Data Cleansing<br/>case, spaces, nulls"]
    DC --> UNI{{"Unique<br/>OrderID"}}
    UNI -- U --> F1["Formula<br/>SalesAmount"]
    UNI -. D .-> DUP(["1 duplicate removed"])

    F1 --> SR["Summarize<br/>by Region"]
    SR --> O1[("region_sales.xlsx")]
    SR --> TB["Table"] --> RT["Report Text<br/>title"] --> LY["Layout<br/>vertical"] --> RD["Render<br/>PDF"] --> O7[("region_report.pdf")]

    CUS[/"Input Data<br/>customers.csv"/] -- R --> JN{{"Join<br/>CustomerID"}}
    F1 -- L --> JN
    JN -- J --> SS["Summarize<br/>by Segment"] --> S2["Sort<br/>descending"] --> O2[("segment_sales.xlsx")]

    F1 --> FL{{"Filter<br/>SalesAmount over 20000"}}
    FL -- T --> S3["Sort<br/>descending"] --> O3[("high_value_orders.xlsx")]

    F1 --> SP["Summarize<br/>by Product"] --> S4["Sort<br/>descending"] --> SA["Sample<br/>first 5"] --> O4[("top_products.xlsx")]

    F1 --> DT["DateTime<br/>yyyy-MM-dd"] --> F2["Formula<br/>Month"]
    F2 --> SM["Summarize<br/>by Month"] --> O5[("monthly_sales.xlsx")]
    F2 --> CT["Cross Tab<br/>Month x Region"] --> O6[("month_region_sales.xlsx")]

    classDef io fill:#e3f3ea,stroke:#2f8a55,color:#17232b
    classDef prep fill:#e2ecf8,stroke:#2a66b0,color:#17232b
    classDef join fill:#efe6f8,stroke:#7a4bb0,color:#17232b
    classDef parse fill:#f8e4e2,stroke:#b8433a,color:#17232b
    classDef transform fill:#fbecdc,stroke:#c9741f,color:#17232b
    classDef report fill:#eef1dc,stroke:#6b7a28,color:#17232b
    classDef out fill:#ffffff,stroke:#5a6872,color:#17232b
    classDef note fill:#f5f7f8,stroke:#b0bcc3,color:#5a6872,stroke-dasharray:3 3

    class IN,CUS io
    class SEL,DC,UNI,F1,F2,FL,S2,S3,S4,SA prep
    class JN join
    class DT parse
    class SR,SS,SP,SM,CT transform
    class TB,RT,LY,RD report
    class O1,O2,O3,O4,O5,O6,O7 out
    class DUP note
```

**Tab colours:** green = In/Out · blue = Preparation · purple = Join · red = Parse · orange = Transform · olive = Reporting. Labels on arrows are tool output anchors (U/D, L/R/J, T).

### How the lessons build

```mermaid
flowchart TD
    L1["<b>Lesson 1 · Regional Sales</b><br/>Clean the data, add SalesAmount,<br/>summarize by region"]
    L2["<b>Lesson 2 · Customer Segment</b><br/>Join customers on CustomerID,<br/>summarize by segment"]
    L3["<b>Lesson 3 · Top Products</b><br/>Filter high-value orders,<br/>Top 5 with Sort + Sample"]
    L4["<b>Lesson 4 · Monthly Trend</b><br/>DateTime, Month formula,<br/>Summarize + Cross Tab"]
    L5["<b>Lesson 5 · Sales Report</b><br/>Table, Report Text,<br/>Layout, Render to PDF"]
    L1 -- "Save As + new branch" --> L2
    L2 -- "Save As + new branch" --> L3
    L3 -- "Save As + new branch" --> L4
    L4 -- "Save As + new branch" --> L5
```

Every branch reconciles to the same Q1 total of ₹12,24,000, which confirms no rows were lost or double-counted along the way. The test suite (`tests/`) checks exactly that.

## Data

- `Data/sales_data.csv`: 50 orders (Jan–Mar 2026) plus one deliberate duplicate. It includes mixed-case and padded region names, blank values and numbers stored as text, for cleaning practice.
- `Data/customers.csv`: 50 customers with name, city and segment. It joins to sales on `CustomerID`.

This is a generated practice dataset. The names and figures are not real.

## Repository layout

```
Data/                       input CSV files
Lesson1_Regional_Sales/     workflow + region_sales.xlsx
Lesson2_Customer_Segment/   workflow + segment_sales.xlsx
Lesson3_Top_Products/       workflow + high_value_orders.xlsx, top_products.xlsx
Lesson4_Monthly_Trend/      workflow + monthly_sales.xlsx, month_region_sales.xlsx
Lesson5_Sales_Report/       workflow + region_report.pdf
docs/overview.html          visual walkthrough of the project (open in a browser)
workflow.py                 the shared pipeline — one function per Alteryx tool
run_all.py                  regenerates every output
tests/                      reconciliation tests for all five lessons
```

## How to run it

```bash
pip install -r requirements.txt
python run_all.py     # regenerates all six Excel outputs and the PDF report
pytest                # verifies every branch reconciles to ₹12,24,000
```

To run one lesson on its own, run its script, e.g. `python Lesson1_Regional_Sales/lesson1_regional_sales.py`.

## Results (Q1 2026)

Every branch reconciles to the same total of **₹12,24,000** across 50 orders.

- **Top region:** North, ₹4,24,400
- **Top segment:** Consumer, ₹5,71,000
- **Top product:** Laptop, ₹8,35,000 (68% of sales)
- **Trend:** sales rose from ₹3,32,300 in January to ₹4,68,700 in March, while West fell sharply in March
- **Data quality:** one order (1021) has no region and is kept visible in the outputs
- **Regional performance:** `regional_performance()` in `workflow.py` extends the Lesson 1 totals with average order value and sales share — North leads on both (₹30,314.29 average across 14 orders, 34.67% of Q1 sales), ahead of South (22.06%), East (21.39%) and West (20.41%)

## Author

Neelima Popuri — a Python recreation of an Alteryx Designer learning project, December 2026.
