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
      :root { --ink:#edf4fb; --muted:#8fa3b8; --line:rgba(148,170,194,.13); --teal:#55e0ce; --panel:#101f30; }
      html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
      .stApp { background:radial-gradient(ellipse at 10% -8%,rgba(31,111,125,.24),transparent 36%),radial-gradient(ellipse at 94% 18%,rgba(36,75,111,.15),transparent 30%),#07111d; color:var(--ink); }
      [data-testid="stMain"] .block-container { max-width:1540px; padding-top:2rem; padding-bottom:3rem; }
      [data-testid="stHeader"] { background:rgba(7,17,29,.88); border-bottom:1px solid rgba(148,170,194,.07); }
      [data-testid="stSidebar"] { background:linear-gradient(180deg,#0b1928,#091522); border-right:1px solid var(--line); }
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 { color:#f2f7fc; font-size:1.02rem !important; letter-spacing:-.02em; }
      [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color:#6f899f; letter-spacing:.12em; font-size:.62rem; font-weight:700; }
      [data-testid="stMetric"] { min-height:128px; display:flex; flex-direction:column; justify-content:center; background:linear-gradient(145deg,rgba(20,39,57,.98),rgba(12,27,42,.98)); border:1px solid rgba(126,164,188,.15); padding:19px 20px; border-radius:16px; box-shadow:0 12px 32px rgba(0,0,0,.12); transition:transform .18s ease,border-color .18s ease; }
      [data-testid="stMetric"]:hover { transform:translateY(-2px); border-color:rgba(85,224,206,.38); }
      [data-testid="stMetricLabel"] p { color:#91a8bd; font-size:.75rem; font-weight:600; letter-spacing:.02em; }
      [data-testid="stMetricValue"] { color:#f4f8fc; font-family:'Manrope',sans-serif; font-weight:800; font-size:1.75rem; letter-spacing:-.055em; }
      h1,h2,h3 { font-family:'Manrope',sans-serif !important; letter-spacing:-.04em; }
      h1 { font-size:2.05rem !important; } h2 { font-size:1.28rem !important; }
      .brandbar { display:flex; align-items:center; justify-content:space-between; gap:16px; padding:0 2px 16px; margin-bottom:16px; border-bottom:1px solid var(--line); }
      .brandlockup { display:flex; align-items:center; gap:11px; color:#eaf4fb; font-family:'Manrope',sans-serif; font-weight:800; letter-spacing:-.035em; font-size:1rem; }
      .brandmark { display:grid; place-items:center; width:34px; height:34px; border-radius:11px; color:#06211f; font-size:1.1rem; background:linear-gradient(140deg,#77f0d8,#39b9b9); box-shadow:0 7px 22px rgba(69,214,197,.2); }
      .brandmeta { color:#7f9bb0; font-size:.7rem; letter-spacing:.08em; text-transform:uppercase; }
      .livepill { border:1px solid rgba(85,224,206,.25); border-radius:999px; padding:6px 11px; color:#8ce8dc; background:rgba(47,183,165,.08); font-size:.68rem; font-weight:700; letter-spacing:.04em; white-space:nowrap; }
      .hero { position:relative; overflow:hidden; border:1px solid rgba(85,224,206,.23); background:radial-gradient(ellipse at 88% 12%,rgba(53,172,174,.18),transparent 36%),linear-gradient(115deg,rgba(15,48,59,.98),rgba(13,29,45,.98) 60%,rgba(19,40,58,.96)); border-radius:22px; padding:29px 32px; margin:4px 0 22px; box-shadow:0 22px 65px rgba(0,0,0,.2); }
      .hero:after { content:''; position:absolute; width:250px; height:250px; right:-70px; top:-115px; border:1px solid rgba(103,230,216,.15); border-radius:50%; box-shadow:0 0 0 25px rgba(103,230,216,.025),0 0 0 55px rgba(103,230,216,.02); pointer-events:none; }
      .eyebrow { color:#73e5d5; text-transform:uppercase; letter-spacing:.17em; font-size:.66rem; font-weight:800; }
      .hero-title { color:#f4f8fc; font-family:'Manrope',sans-serif; font-weight:800; font-size:clamp(1.45rem,2.4vw,2rem); letter-spacing:-.055em; line-height:1.18; margin:10px 0 8px; max-width:820px; }
      .hero-copy { color:#aabed0; font-size:.9rem; max-width:790px; line-height:1.7; }
      .hero-foot { display:flex; flex-wrap:wrap; gap:8px; margin-top:18px; }
      .herotag { border:1px solid rgba(147,204,208,.16); border-radius:999px; padding:6px 10px; color:#b5d3d9; background:rgba(4,17,28,.22); font-size:.67rem; font-weight:600; }
      .section-note { color:#8fa5b9; font-size:.81rem; margin-top:-8px; line-height:1.55; }
      div[data-testid="stTabs"] { border-bottom:1px solid var(--line); }
      div[data-testid="stTabs"] button { color:#9db0c3; font-weight:650; padding-top:13px; padding-bottom:13px; }
      div[data-testid="stTabs"] button[aria-selected="true"] { color:#6de3d4; border-bottom-color:#55e0ce; }
      div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:13px; overflow:hidden; background:rgba(12,25,39,.72); }
      div[data-testid="stAlert"] { border-radius:12px; }
      .stDownloadButton>button, .stButton>button { border:1px solid rgba(85,224,206,.32); border-radius:11px; background:linear-gradient(135deg,rgba(48,157,150,.17),rgba(40,103,127,.13)); color:#c8fff7; font-weight:700; transition:all .18s ease; }
      .stDownloadButton>button:hover, .stButton>button:hover { border-color:rgba(85,224,206,.65); background:rgba(55,180,164,.2); color:#fff; }
      [data-testid="stFileUploader"] { border:1px dashed rgba(102,170,183,.3); border-radius:13px; background:rgba(15,35,51,.5); padding:8px; }
      [data-testid="stSelectbox"], [data-testid="stMultiSelect"], [data-testid="stDateInput"] { border-radius:10px; }
      hr { border-color:var(--line); margin:1.6rem 0; } footer { visibility:hidden; }
      @media (max-width: 760px) { [data-testid="stMain"] .block-container { padding:1rem .85rem 2rem; } .hero { padding:22px 19px; border-radius:17px; } .hero-title { font-size:1.42rem; } [data-testid="stMetric"] { min-height:105px; padding:14px; } [data-testid="stMetricValue"] { font-size:1.35rem; } .brandmeta { display:none; } }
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
st.sidebar.caption("REVENUE · RETENTION · PROFITABILITY")
st.sidebar.markdown("---")
st.sidebar.markdown("**WORKSPACE**")
st.sidebar.caption("Executive analytics environment")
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
    <div class="brandbar">
      <div class="brandlockup"><span class="brandmark">◈</span><span>COMMERCE INTELLIGENCE<div class="brandmeta">REVENUE & RETENTION PLATFORM</div></span></div>
      <span class="livepill">● ANALYTICS WORKSPACE</span>
    </div>
    <div class="hero">
      <div class="eyebrow">EXECUTIVE COMMAND CENTER / COMMERCE PERFORMANCE</div>
      <div class="hero-title">Turn every transaction into a smarter growth decision.</div>
      <div class="hero-copy">A unified intelligence workspace for revenue performance, customer lifetime value and product economics. Identify what is accelerating growth, where margin is leaking and which customer relationships deserve action.</div>
      <div class="hero-foot"><span class="herotag">Revenue intelligence</span><span class="herotag">Retention analytics</span><span class="herotag">Product profitability</span><span class="herotag">Action planning</span></div>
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
