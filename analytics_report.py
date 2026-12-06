"""
Task 5: Online Retail Business Performance Analysis
Run:
    python analytics_report.py --input "data/Online Retail.xlsx" --output-dir outputs
"""
from pathlib import Path
import argparse
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def clean_columns(df):
    df = df.copy()
    df.columns = [re.sub(r"[^a-z0-9]+", "_", str(c).strip().lower()).strip("_") for c in df.columns]
    aliases = {
        "invoiceno": "invoice", "invoice_no": "invoice",
        "stockcode": "stock_code", "description": "description",
        "quantity": "quantity", "invoicedate": "invoice_date",
        "invoice_date": "invoice_date", "unitprice": "unit_price",
        "unit_price": "unit_price", "customerid": "customer_id",
        "customer_id": "customer_id", "country": "country"
    }
    return df.rename(columns={c: aliases.get(c, c) for c in df.columns})

def save_chart(series, title, ylabel, path, horizontal=False):
    plt.figure(figsize=(10, 5.5))
    if horizontal:
        series.sort_values().plot(kind="barh")
    else:
        series.plot(kind="line", marker="o")
    plt.title(title)
    plt.ylabel(ylabel)
    plt.xlabel("")
    plt.tight_layout()
    plt.savefig(path, dpi=160)
    plt.close()

def main():
    parser = argparse.ArgumentParser(description="Generate online retail analytics outputs.")
    parser.add_argument("--input", required=True, help="Path to Online Retail Excel or CSV file")
    parser.add_argument("--output-dir", default="outputs", help="Directory for generated outputs")
    args = parser.parse_args()

    source = Path(args.input)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    if not source.exists():
        raise FileNotFoundError(f"Dataset not found: {source}. Download it and place it in the data folder.")

    if source.suffix.lower() in [".xlsx", ".xls"]:
        raw = pd.read_excel(source)
    elif source.suffix.lower() == ".csv":
        raw = pd.read_csv(source, encoding_errors="replace")
    else:
        raise ValueError("Input must be .xlsx, .xls, or .csv")

    df = clean_columns(raw)
    required = {"invoice", "quantity", "unit_price", "invoice_date", "country"}
    missing_cols = required - set(df.columns)
    if missing_cols:
        raise ValueError(f"Required columns missing: {sorted(missing_cols)}")

    df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["line_value"] = df["quantity"] * df["unit_price"]

    quality = pd.DataFrame({
        "metric": ["raw_rows", "raw_columns", "duplicate_rows", "missing_invoice", "missing_invoice_date",
                   "missing_quantity", "missing_unit_price", "missing_customer_id"],
        "value": [len(raw), len(raw.columns), int(raw.duplicated().sum()),
                  int(df["invoice"].isna().sum()), int(df["invoice_date"].isna().sum()),
                  int(df["quantity"].isna().sum()), int(df["unit_price"].isna().sum()),
                  int(df["customer_id"].isna().sum()) if "customer_id" in df else len(df)]
    })
    quality.to_csv(out / "data_quality.csv", index=False)

    # Exclude cancellations and invalid/non-positive transaction lines for sales KPIs.
    eligible = df[
        df["invoice"].notna()
        & ~df["invoice"].astype(str).str.startswith("C", na=False)
        & df["invoice_date"].notna()
        & df["quantity"].gt(0)
        & df["unit_price"].gt(0)
    ].copy()
    eligible["sales"] = eligible["quantity"] * eligible["unit_price"]
    eligible["month"] = eligible["invoice_date"].dt.to_period("M").astype(str)

    total_sales = float(eligible["sales"].sum())
    invoices = int(eligible["invoice"].nunique())
    customers = int(eligible["customer_id"].nunique()) if "customer_id" in eligible else 0
    units = int(eligible["quantity"].sum())
    aov = total_sales / invoices if invoices else 0.0

    kpis = pd.DataFrame([
        ("Raw records", len(raw), "Rows in source file"),
        ("Eligible sales records", len(eligible), "Positive quantity/price; cancelled invoices excluded"),
        ("Sales value proxy", round(total_sales, 2), "Quantity × UnitPrice; not audited net revenue"),
        ("Eligible invoices", invoices, "Distinct non-cancelled invoice identifiers"),
        ("Unique identified customers", customers, "Distinct CustomerID; excludes missing IDs"),
        ("Units sold", units, "Sum of positive quantities"),
        ("Average order value", round(aov, 2), "Sales value proxy divided by eligible invoices"),
        ("Countries represented", int(eligible["country"].nunique()), "Distinct countries in eligible sales"),
        ("Products represented", int(eligible["stock_code"].nunique()) if "stock_code" in eligible else 0, "Distinct stock codes"),
    ], columns=["kpi", "value", "definition"])
    kpis.to_csv(out / "kpi_summary.csv", index=False)

    monthly = eligible.groupby("month", as_index=False).agg(
        sales=("sales", "sum"), invoices=("invoice", "nunique"), units=("quantity", "sum")
    ).sort_values("month")
    monthly.to_csv(out / "monthly_sales.csv", index=False)

    if "description" in eligible:
        products = eligible.groupby("description", dropna=False).agg(
            sales=("sales", "sum"), units=("quantity", "sum"), invoices=("invoice", "nunique")
        ).reset_index().sort_values("sales", ascending=False)
    else:
        products = eligible.groupby("stock_code").agg(
            sales=("sales", "sum"), units=("quantity", "sum"), invoices=("invoice", "nunique")
        ).reset_index().sort_values("sales", ascending=False)
    products.head(20).to_csv(out / "top_products.csv", index=False)

    countries = eligible.groupby("country").agg(
        sales=("sales", "sum"), invoices=("invoice", "nunique"), units=("quantity", "sum")
    ).reset_index().sort_values("sales", ascending=False)
    countries.to_csv(out / "country_performance.csv", index=False)

    if "customer_id" in eligible:
        customer_metrics = eligible[eligible["customer_id"].notna()].groupby("customer_id").agg(
            sales=("sales", "sum"), invoices=("invoice", "nunique"),
            units=("quantity", "sum"), last_purchase=("invoice_date", "max")
        ).reset_index().sort_values("sales", ascending=False)
        customer_metrics.to_csv(out / "customer_metrics.csv", index=False)

    if not monthly.empty:
        save_chart(monthly.set_index("month")["sales"], "Monthly Sales Trend", "Sales value", out / "monthly_sales.png")
    if not products.empty:
        p = products.head(10).set_index(products.head(10).columns[0])["sales"]
        save_chart(p, "Top 10 Products by Sales Value", "Sales value", out / "top_products.png", horizontal=True)
    if not countries.empty:
        c = countries.head(10).set_index("country")["sales"]
        save_chart(c, "Top 10 Countries by Sales Value", "Sales value", out / "top_countries.png", horizontal=True)

    lines = [
        "ONLINE RETAIL — AUTOMATED ANALYSIS SUMMARY",
        f"Source file: {source.name}",
        f"Raw records: {len(raw):,}",
        f"Eligible sales records: {len(eligible):,}",
        f"Sales value proxy: {total_sales:,.2f}",
        f"Eligible invoices: {invoices:,}",
        f"Unique identified customers: {customers:,}",
        f"Average order value: {aov:,.2f}",
        f"Units sold: {units:,}",
    ]
    if not monthly.empty:
        peak = monthly.loc[monthly["sales"].idxmax()]
        lines.append(f"Highest-sales month: {peak['month']} ({peak['sales']:,.2f})")
    if not products.empty:
        lines.append(f"Top product by sales: {products.iloc[0, 0]} ({products.iloc[0]['sales']:,.2f})")
    if not countries.empty:
        lines.append(f"Top country by sales: {countries.iloc[0]['country']} ({countries.iloc[0]['sales']:,.2f})")
    lines += [
        "",
        "Interpretation notes:",
        "- Sales value is a transaction-level proxy, not profit or audited accounting revenue.",
        "- Cancelled invoices and non-positive quantities/prices were excluded from eligible sales KPIs.",
        "- Customer analysis excludes rows without a customer identifier.",
        "- Use the CSV outputs and charts as evidence; validate business actions with operational context."
    ]
    (out / "analysis_summary.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nCompleted. Outputs saved to: {out.resolve()}")

if __name__ == "__main__":
    main()
