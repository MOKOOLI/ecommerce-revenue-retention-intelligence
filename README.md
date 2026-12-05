# Commerce Intelligence — Revenue & Retention Platform

A decision platform for online retailers that connects revenue performance, product economics and customer retention in one workspace.

## Product direction

The project is evolving from a static analytics report into a filterable commercial command center. The first product increment adds a dark, executive-style Streamlit experience with metrics recalculated from the selected date range, sales channels, regions and categories.

## Current capabilities

- Data cleaning and validation for order exports
- Net revenue, gross profit, margin, AOV and repeat-customer metrics
- Monthly revenue and profit trends
- Cohort retention and RFM customer segmentation
- Product and category profitability, including discount exposure
- Conservative 90-day revenue forecast
- Customer action list with segment-based retention suggestions
- CSV exports for filtered orders and customer actions
- In-session CSV and Excel (.xlsx) import with required-column validation, duplicate detection and a visible data-quality report

## Run locally

\`\`\`bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/dashboard.py
\`\`\`

Run the reproducible batch pipeline:

\`\`\`bash
python run_analysis.py
pytest -q
\`\`\`

## Data contract

Replace \`data/raw/orders.csv\` with an order export containing:

\`order_id, order_date, customer_id, product, category, channel, region, quantity, unit_price, unit_cost, discount_pct, status\`

The included dataset is synthetic and is intended for demonstration and development. Confirm column semantics, currency, refund handling and customer identity rules before using live business data.

## Metric definitions

- Net revenue: completed order quantity × unit price after discounts. Refunded and cancelled records are excluded from completed-order KPIs.
- Gross profit: net revenue less recorded product cost.
- Gross margin: gross profit divided by net revenue.
- Repeat customer rate: share of customers with more than one completed order in the selected dataset.
- Cohort retention: customers from a first-purchase month who purchase again in a later month.
- RFM risk score: a heuristic prioritisation signal, not a calibrated probability of churn.

## Trust and limitations

- The demo dataset is synthetic.
- Forecasts are planning baselines, not guarantees.
- RFM risk scores are operational heuristics and must not be presented as validated churn probabilities.
- The current app remains a single-workspace prototype. Upload handling is not authentication or tenant isolation; multi-user access controls, tenant-scoped persistence, governed connectors and production data controls are future product work.
