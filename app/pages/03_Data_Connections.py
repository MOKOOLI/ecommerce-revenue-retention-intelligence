from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="Data connections | Commerce Intelligence", page_icon="◈", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root{--line:rgba(148,170,194,.14);--teal:#55e0ce}
    html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
    .stApp{background:radial-gradient(ellipse at 12% -8%,rgba(31,111,125,.22),transparent 36%),#07111d;color:#edf4fb}
    [data-testid="stMain"] .block-container{max-width:1380px;padding-top:2rem}
    [data-testid="stSidebar"]{background:linear-gradient(180deg,#0b1928,#091522);border-right:1px solid var(--line)}
    h1,h2,h3{font-family:'Manrope',sans-serif!important;letter-spacing:-.04em}
    .topline{display:flex;justify-content:space-between;align-items:center;padding-bottom:17px;border-bottom:1px solid var(--line);margin-bottom:24px}
    .brand{font-family:'Manrope',sans-serif;font-weight:800;letter-spacing:-.04em;color:#edf7fb}
    .brand small{display:block;color:#7895aa;font:600 .65rem 'DM Sans';letter-spacing:.13em;margin-top:3px}
    .pill{border:1px solid rgba(85,224,206,.25);border-radius:999px;padding:7px 12px;color:#8ce8dc;background:rgba(47,183,165,.08);font-size:.68rem;font-weight:700}
    .hero{border:1px solid rgba(85,224,206,.22);background:radial-gradient(ellipse at 90% 0%,rgba(53,172,174,.17),transparent 38%),linear-gradient(115deg,#10313c,#0d1d2d 68%,#13283a);border-radius:20px;padding:27px 30px;margin-bottom:22px}
    .eyebrow{color:#73e5d5;font-size:.66rem;font-weight:800;letter-spacing:.16em}
    .hero h1{font-size:1.9rem!important;margin:.55rem 0!important}
    .hero p{color:#aabed0;max-width:760px;line-height:1.7;margin-bottom:0}
    .connector{height:100%;border:1px solid var(--line);background:linear-gradient(145deg,rgba(18,36,53,.96),rgba(11,25,40,.96));border-radius:16px;padding:20px}
    .connector h3{margin:.5rem 0!important;font-size:1.05rem!important}
    .connector p{color:#91a8bd;font-size:.82rem;line-height:1.6;min-height:50px}
    .icon{width:42px;height:42px;border-radius:12px;display:grid;place-items:center;background:rgba(85,224,206,.1);border:1px solid rgba(85,224,206,.18);color:#82e8dc;font-size:1.2rem;font-weight:800}
    .status{color:#d4c18a;font-size:.67rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase}
    </style>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("## ◈ Commerce Intelligence")
st.sidebar.caption("DATA OPERATIONS")
st.sidebar.info("Preview environment · connectors inactive")

st.markdown(
    """
    <div class="topline">
      <div class="brand">COMMERCE INTELLIGENCE<small>DATA CONNECTIONS</small></div>
      <span class="pill">● CONNECTOR PREVIEW</span>
    </div>
    <div class="hero">
      <div class="eyebrow">UNIFIED COMMERCE DATA LAYER</div>
      <h1>Bring every commerce signal into one view.</h1>
      <p>Prepare your data stack for a connected revenue and retention workspace. Connector cards show the planned integration surface; no external account is currently connected.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.subheader("Available connection paths")
st.caption("Integration roadmap · all statuses below are intentionally marked as not connected.")
cards = [
    ("S", "Shopify", "Orders, customers, products, discounts and refunds.", "Planned connector"),
    ("W", "WooCommerce", "Store orders, customer records, catalog and coupon activity.", "Planned connector"),
    ("A", "CSV / Excel", "Upload standardized order exports for immediate analysis.", "Available in dashboard"),
    ("R", "REST API", "Bring in custom commerce systems through scoped API credentials.", "Architecture planned"),
    ("M", "Marketing platforms", "Campaign attribution and customer engagement events.", "Future integration"),
    ("D", "Data warehouse", "Connect governed datasets from a central analytics warehouse.", "Future integration"),
]
cols = st.columns(3, gap="medium")
for i, (symbol, title, description, status) in enumerate(cards):
    with cols[i % 3]:
        st.markdown(
            f'<div class="connector"><div class="icon">{symbol}</div><h3>{title}</h3><p>{description}</p><div class="status">◌ {status}</div></div>',
            unsafe_allow_html=True,
        )
        st.write("")

st.divider()
left, right = st.columns([1.1, .9], gap="large")
with left:
    st.subheader("Connection readiness")
    readiness = [
        ("Workspace identity", "Requires authenticated workspace context"),
        ("Credential vault", "Requires server-side secret management"),
        ("Sync scheduler", "Requires background job infrastructure"),
        ("Import audit trail", "Schema drafted; runtime not connected"),
        ("Tenant isolation", "Requires verified identity + PostgreSQL RLS runtime"),
    ]
    for title, detail in readiness:
        st.markdown(f"**{title}**")
        st.caption(detail)
with right:
    st.subheader("Recommended first connection")
    st.markdown(
        """
        **Shopify → Commerce Intelligence**

        Start with read-only scopes for orders, products and customers. Normalize source records into the shared order contract, preserve source IDs, and record sync checkpoints per workspace.

        Before enabling a live connector, the product needs verified sign-in, a credential vault, tenant-scoped persistence, retry-safe sync jobs and an auditable disconnect/revoke flow.
        """
    )
    st.info("No credentials are requested or stored on this preview page.")
