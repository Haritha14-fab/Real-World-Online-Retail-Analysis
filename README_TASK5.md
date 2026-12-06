# Task 5 GÇö Analytics Report & Insights Documentation

## Project
**Online Retail Business Performance Analysis**

This project turns transactional online-retail data into business KPIs, trend analysis, product and country performance summaries, customer-level metrics, and visual reports.

## Dataset
Use the UCI Online Retail dataset (Excel workbook commonly named `Online Retail.xlsx`). Download it from the UCI Machine Learning Repository and place the file at:

`data/Online Retail.xlsx`

The dataset is not bundled in this ZIP. This keeps the project lightweight and avoids redistributing the source dataset.

## Run on Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python analytics_report.py --input "data/Online Retail.xlsx" --output-dir outputs
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

## Outputs
The script creates:
- `outputs/kpi_summary.csv` GÇö headline metrics
- `outputs/monthly_sales.csv` GÇö monthly revenue and invoice counts
- `outputs/top_products.csv` GÇö highest-revenue products
- `outputs/country_performance.csv` GÇö country-level performance
- `outputs/customer_metrics.csv` GÇö customer-level purchasing metrics
- `outputs/data_quality.csv` GÇö missing values and duplicate-row checks
- `outputs/monthly_sales.png`, `outputs/top_products.png`, `outputs/top_countries.png` GÇö charts
- `outputs/analysis_summary.txt` GÇö automatically generated findings

## Analytical definitions
- **Line revenue** = Quantity +ù UnitPrice.
- **Positive sales** use rows with Quantity > 0 and UnitPrice > 0.
- **Net sales proxy** excludes cancelled invoices (invoice numbers beginning with `C`) and non-positive quantities/prices. It is still a transaction-level proxy, not audited accounting revenue.
- **Average order value** = total positive sales proxy ++ distinct eligible invoices.
- **Customer metrics** are calculated only where CustomerID is available.

## Important
Do not copy sample numbers into your submission without running the script on the dataset. The outputs generated from your downloaded file are the evidence for the report. Interpret results as associations and descriptive patterns, not proof of causation.
