from __future__ import annotations

from pathlib import Path
import pandas as pd
import streamlit as st

from src.cleaning import load_and_clean
from src.metrics import cohort_retention, forecast, kpis, monthly, product_analysis, rfm
from src.dashboard_data import filter_orders
from src.retention_playbook import build_retention_playbook
from src.ingestion import load_uploaded_dataset

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "orders.csv"

st.set_page_config(page_title="Commerce Intelligence | Growth Command Center", page_icon="◈", layout="wide")

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
      :root { --ink:#e8eef8; --muted:#91a0b7; --line:rgba(148,163,184,.14); }
      html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
      .stApp { background:radial-gradient(ellipse at 12% 0%,rgba(31,91,113,.22),transparent 34%),#08111e; color:var(--ink); }
      [data-testid="stHeader"] { background:rgba(8,17,30,.82); }
      [data-testid="stSidebar"] { background:#0b1726; border-right:1px solid var(--line); }
      [data-testid="stMetric"] { background:linear-gradient(145deg,rgba(20,37,56,.96),rgba(14,27,43,.96)); border:1px solid var(--line); padding:17px 18px; border-radius:14px; }
      [data-testid="stMetricLabel"] p { color:#9eacc1; font-size:.78rem; }
      [data-testid="stMetricValue"] { color:#f3f7fc; font-family:'Manrope',sans-serif; font-weight:800; }
      h1,h2,h3 { font-family:'Manrope',sans-serif !important; letter-spacing:-.035em; }
      h1 { font-size:2.05rem !important; } h2 { font-size:1.28rem !important; }
      .hero { border:1px solid rgba(69,214,197,.22); background:linear-gradient(115deg,rgba(17,45,59,.96),rgba(17,29,45,.96) 58%,rgba(26,42,63,.92)); border-radius:18px; padding:25px 28px; margin:4px 0 22px; box-shadow:0 18px 55px rgba(0,0,0,.18); }
      .eyebrow { color:#69dfd0; text-transform:uppercase; letter-spacing:.16em; font-size:.68rem; font-weight:700; }
      .hero-title { color:#f4f8fc; font-family:'Manrope',sans-serif; font-weight:800; font-size:1.72rem; margin:8px 0 6px; }
      .hero-copy { color:#aab8ca; font-size:.92rem; max-width:760px; line-height:1.65; }
      .section-note { color:#93a3b8; font-size:.83rem; margin-top:-8px; }
      div[data-testid="stTabs"] button { color:#aebbd0; font-weight:600; }
      div[data-testid="stTabs"] button[aria-selected="true"] { color:#63dfd0; border-bottom-color:#45d6c5; }
      div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
      .stDownloadButton>button { border:1px solid rgba(69,214,197,.34); border-radius:10px; background:rgba(69,214,197,.10); color:#c8fff7; }
      hr { border-color:var(--line); } footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

@st.cache_data(show_spinner="Loading and validating commerce data…")
def load_data() -> pd.DataFrame:
    return load_and_clean(DATA_PATH)

def money(value: float) -> str:
    return "$" + f"{value:,.0f}"

def section_title(title: str, note: str | None = None) -> None:
    st.subheader(title)
    if note:
        st.markdown(f'<p class="section-note">{note}</p>', unsafe_allow_html=True)

st.sidebar.markdown("## ◈ Commerce Intelligence")
st.sidebar.caption("GROWTH COMMAND CENTER")
st.sidebar.divider()
st.sidebar.markdown("### Data workspace")
uploaded_file = st.sidebar.file_uploader(
    "Import order data",
    type=["csv", "xlsx", "xls"],
    help="Upload an order export. Files are processed in memory for this session and are not saved to the repository.",
)

try:
    if uploaded_file is not None:
        raw, import_report = load_uploaded_dataset(uploaded_file.getvalue(), uploaded_file.name)
        st.sidebar.success(f"Imported {import_report['usable_rows']:,} validated rows")
        with st.sidebar.expander("Import quality report"):
            st.write(f"Source rows: {import_report['source_rows']:,}")
            st.write(f"Duplicate rows removed: {import_report['duplicate_rows_removed']:,}")
            st.write(f"Invalid dates repaired: {import_report['invalid_dates_repaired']:,}")
            st.write(f"Rows with invalid numeric values: {import_report['rows_with_invalid_numeric_values']:,}")
            st.write(f"Unique customers: {import_report['customers']:,}")
    else:
        raw = load_data()
        st.sidebar.info("Demo workspace · synthetic sample data")
except Exception as exc:
    st.error(f"Could not load the commerce dataset: {exc}")
    st.stop()

st.sidebar.divider()

min_date, max_date = raw.order_date.min().date(), raw.order_date.max().date()
date_range = st.sidebar.date_input("Analysis period", value=(min_date, max_date), min_value=min_date, max_value=max_date)
channels = sorted(raw.channel.dropna().unique().tolist())
regions = sorted(raw.region.dropna().unique().tolist())
categories = sorted(raw.category.dropna().unique().tolist())
selected_channels = st.sidebar.multiselect("Sales channels", channels, default=channels)
selected_regions = st.sidebar.multiselect("Regions", regions, default=regions)
selected_categories = st.sidebar.multiselect("Categories", categories, default=categories)
st.sidebar.divider()
st.sidebar.caption(f"{len(raw):,} source records · {raw.customer_id.nunique():,} customer IDs")
st.sidebar.caption("Demo workspace · synthetic sample data")

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

data = filter_orders(raw, start_date=start_date, end_date=end_date, channels=selected_channels, regions=selected_regions, categories=selected_categories)
if data.empty:
    st.warning("No records match the selected filters. Expand the date range or restore one of the filter selections.")
    st.stop()

completed = data[data.is_completed].copy()
if completed.empty:
    st.warning("The selected slice contains no completed orders. Revenue and retention metrics are unavailable.")
    st.stop()

kpi = kpis(data).iloc[0]
monthly_data = monthly(data)
rfm_data = rfm(completed) if completed.customer_id.nunique() >= 5 else pd.DataFrame()
cohort_data = cohort_retention(completed)
products = product_analysis(data)

st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">Commerce performance / intelligence suite</div>
      <div class="hero-title">Know what drives growth. Act before revenue leaks.</div>
      <div class="hero-copy">A decision workspace for revenue performance, customer retention and product economics. Explore the commercial signals behind every order and turn them into focused actions.</div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption(f"Showing {len(data):,} records from {pd.Timestamp(start_date).strftime('%d %b %Y')} to {pd.Timestamp(end_date).strftime('%d %b %Y')} · {len(completed):,} completed orders")

metric_cols = st.columns(5)
metric_cols[0].metric("Net revenue", money(kpi.revenue))
metric_cols[1].metric("Gross profit", money(kpi.gross_profit))
metric_cols[2].metric("Gross margin", f"{kpi.margin_pct:.1%}")
metric_cols[3].metric("Average order value", money(kpi.avg_order_value))
metric_cols[4].metric("Repeat customer rate", f"{kpi.repeat_customer_rate:.1%}")

overview, retention, products_tab, customer_actions = st.tabs(["Overview", "Retention & cohorts", "Product economics", "Customer actions"])

with overview:
    left, right = st.columns([1.55, 1])
    with left:
        section_title("Revenue and profit trajectory", "Monthly net revenue and gross profit for the selected segment.")
        if not monthly_data.empty:
            st.area_chart(monthly_data.set_index("month")[["revenue", "gross_profit"]], height=310)
        else:
            st.info("Not enough monthly data for a trend chart.")
    with right:
        section_title("Channel contribution", "Where completed-order revenue is generated.")
        channel_summary = completed.groupby("channel", as_index=False).agg(revenue=("net_revenue", "sum"), profit=("gross_profit", "sum"), orders=("order_id", "nunique")).sort_values("revenue", ascending=False)
        if not channel_summary.empty:
            st.bar_chart(channel_summary.set_index("channel")[["revenue", "profit"]], height=310)
    section_title("Commercial performance by region")
    region_summary = completed.groupby("region", as_index=False).agg(revenue=("net_revenue", "sum"), gross_profit=("gross_profit", "sum"), orders=("order_id", "nunique"), customers=("customer_id", "nunique"))
    region_summary["margin"] = region_summary.gross_profit / region_summary.revenue.replace(0, pd.NA)
    st.dataframe(region_summary.sort_values("revenue", ascending=False).style.format({"revenue": "$ {:,.0f}", "gross_profit": "$ {:,.0f}", "margin": "{:.1%}"}), use_container_width=True, hide_index=True)
    if len(monthly_data) >= 4:
        try:
            section_title("Revenue outlook", "A conservative trend baseline; not a guaranteed outcome.")
            forecast_data = forecast(monthly_data, horizon=3)
            st.dataframe(forecast_data.style.format({"forecast_revenue": "$ {:,.0f}"}), use_container_width=True, hide_index=True)
        except Exception:
            st.info("The selected segment does not contain enough stable history for a reliable forecast.")

with retention:
    left, right = st.columns([1.3, 1])
    with left:
        section_title("Cohort retention", "Share of each first-purchase cohort returning in later months.")
        if not cohort_data.empty:
            heatmap = cohort_data.pivot(index="cohort_month", columns="period", values="retention")
            heatmap.index = pd.to_datetime(heatmap.index).strftime("%Y-%m")
            heatmap.columns = [f"M{int(c)}" for c in heatmap.columns]
            st.dataframe(heatmap.style.format("{:.0%}").background_gradient(cmap="YlGnBu", axis=None), use_container_width=True)
        else:
            st.info("No cohort data is available for this filter selection.")
    with right:
        section_title("Customer segment mix", "RFM-based groups using the selected date range.")
        if not rfm_data.empty:
            segment_mix = rfm_data.groupby("segment", as_index=False).agg(customers=("customer_id", "count"), customer_value=("monetary", "sum")).sort_values("customers", ascending=False)
            st.bar_chart(segment_mix.set_index("segment")[["customers"]], height=280)
            st.dataframe(segment_mix.style.format({"customer_value": "$ {:,.0f}"}), use_container_width=True, hide_index=True)
        else:
            st.info("Select a wider segment with at least five customers to calculate RFM groups.")

with products_tab:
    section_title("Product profitability", "Rank products by gross profit, not just sales volume.")
    if not products.empty:
        st.dataframe(products.head(30).style.format({"revenue": "$ {:,.0f}", "profit": "$ {:,.0f}", "avg_discount": "{:.1%}", "margin_pct": "{:.1%}"}), use_container_width=True, hide_index=True)
        category_summary = completed.groupby("category", as_index=False).agg(revenue=("net_revenue", "sum"), profit=("gross_profit", "sum"), discount=("discount_value", "sum"))
        category_summary["margin"] = category_summary.profit / category_summary.revenue.replace(0, pd.NA)
        section_title("Category margin and discount exposure")
        st.dataframe(category_summary.sort_values("profit", ascending=False).style.format({"revenue": "$ {:,.0f}", "profit": "$ {:,.0f}", "discount": "$ {:,.0f}", "margin": "{:.1%}"}), use_container_width=True, hide_index=True)
    else:
        st.info("No product performance is available for this filter selection.")

with customer_actions:
    section_title("Prioritised customer list", "Operational RFM signals to guide retention and win-back campaigns.")
    if not rfm_data.empty:
        actions = rfm_data.copy()
        actions["recommended_action"] = actions.segment.map({"Champions": "Reward loyalty and protect experience", "Loyal": "Cross-sell relevant products", "At risk": "Launch a targeted win-back", "Potential": "Nurture toward a second purchase"})
        actions = actions.sort_values(["risk_score", "monetary"], ascending=[False, False])
        st.dataframe(actions[["customer_id", "segment", "recency", "frequency", "monetary", "risk_score", "recommended_action"]].head(100).style.format({"monetary": "$ {:,.0f}", "risk_score": "{:.2f}"}), use_container_width=True, hide_index=True)
        st.download_button("Export customer action list (CSV)", actions.to_csv(index=False).encode("utf-8"), file_name="customer_action_list.csv", mime="text/csv")

        section_title("Retention campaign planner", "Turn segment signals into testable campaign briefs with margin-aware incentive guardrails.")
        playbook = build_retention_playbook(rfm_data)
        st.dataframe(
            playbook.style.format({"customer_revenue": "$ {:,.0f}", "avg_risk_score": "{:.2f}"}),
            use_container_width=True,
            hide_index=True,
        )
        st.download_button(
            "Export retention campaign plan (CSV)",
            playbook.to_csv(index=False).encode("utf-8"),
            file_name="retention_campaign_plan.csv",
            mime="text/csv",
        )
        st.caption("RFM risk is a heuristic prioritisation signal, not a calibrated churn probability. Validate campaign consent, unit economics and holdout design before activation.")
    else:
        st.info("At least five distinct customers are required for RFM prioritisation.")

st.divider()
left, right = st.columns([1, 1])
with left:
    st.download_button("Export filtered orders (CSV)", data.to_csv(index=False).encode("utf-8"), file_name="filtered_orders.csv", mime="text/csv")
with right:
    st.caption("Metrics are recalculated from the selected records. Sample data is synthetic; validate definitions and source quality before operational use.")
