from __future__ import annotations

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Workspace | Commerce Intelligence", page_icon="◈", layout="wide")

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
    .panel{border:1px solid var(--line);background:linear-gradient(145deg,rgba(18,36,53,.96),rgba(11,25,40,.96));border-radius:15px;padding:18px 20px;min-height:110px}
    .panel-label{color:#8fa8bc;font-size:.7rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
    .panel-value{color:#f2f7fc;font:800 1.35rem 'Manrope';margin-top:8px}
    .panel-note{color:#7f9bb0;font-size:.75rem;margin-top:4px}
    [data-testid="stForm"]{border:1px solid var(--line);border-radius:15px;background:rgba(13,28,43,.7);padding:20px}
    .stButton>button,button[kind="primary"]{border-radius:10px;border:1px solid rgba(85,224,206,.35);background:rgba(55,180,164,.16);color:#d8fff8;font-weight:700}
    div[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
    </style>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("## ◈ Commerce Intelligence")
st.sidebar.caption("WORKSPACE MANAGEMENT")
st.sidebar.info("Preview environment · sample workspace")

st.markdown(
    """
    <div class="topline">
      <div class="brand">COMMERCE INTELLIGENCE<small>WORKSPACE CONTROL CENTER</small></div>
      <span class="pill">● PREVIEW / SAMPLE DATA</span>
    </div>
    <div class="hero">
      <div class="eyebrow">ORGANIZATION SETTINGS</div>
      <h1>Your workspace, organized for growth.</h1>
      <p>Manage the workspace profile, understand the access model and prepare your team structure. This preview keeps changes in the current Streamlit session only.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "workspace_profile" not in st.session_state:
    st.session_state.workspace_profile = {
        "name": "Northstar Commerce",
        "slug": "northstar-commerce",
        "timezone": "Europe/Berlin",
        "currency": "USD",
        "description": "Commerce analytics and customer growth workspace.",
    }

profile = st.session_state.workspace_profile
members = pd.DataFrame(
    [
        {"Member": "Workspace owner", "Email": "owner@example.test", "Role": "Owner", "Status": "Sample"},
        {"Member": "Growth analyst", "Email": "analyst@example.test", "Role": "Analyst", "Status": "Sample"},
        {"Member": "Finance viewer", "Email": "finance@example.test", "Role": "Viewer", "Status": "Sample"},
    ]
)

m1, m2, m3 = st.columns(3)
for col, label, value, note in [
    (m1, "WORKSPACE PLAN", "Preview", "No billing or subscription connected"),
    (m2, "TEAM MEMBERS", "3 sample users", "Illustrative access roster"),
    (m3, "DATA REGION", "Not provisioned", "Choose region before production"),
]:
    with col:
        st.markdown(f'<div class="panel"><div class="panel-label">{label}</div><div class="panel-value">{value}</div><div class="panel-note">{note}</div></div>', unsafe_allow_html=True)

st.divider()
left, right = st.columns([1.15, .85], gap="large")
with left:
    st.subheader("Workspace profile")
    st.caption("Editable preview settings. Saved to this browser session only.")
    with st.form("workspace_profile_form"):
        name = st.text_input("Workspace name", value=profile["name"], max_chars=120)
        slug = st.text_input("Workspace slug", value=profile["slug"], max_chars=80)
        timezone = st.selectbox("Reporting timezone", ["Europe/Berlin", "UTC", "America/New_York", "Asia/Dubai", "Asia/Tehran"], index=["Europe/Berlin", "UTC", "America/New_York", "Asia/Dubai", "Asia/Tehran"].index(profile["timezone"]))
        currency = st.selectbox("Reporting currency", ["USD", "EUR", "GBP", "AED", "IRR"], index=["USD", "EUR", "GBP", "AED", "IRR"].index(profile["currency"]))
        description = st.text_area("Description", value=profile["description"], max_chars=300)
        saved = st.form_submit_button("Save preview settings", type="primary")
    if saved:
        if not name.strip() or not slug.strip():
            st.error("Workspace name and slug are required.")
        else:
            st.session_state.workspace_profile = {
                "name": name.strip(), "slug": slug.strip(), "timezone": timezone,
                "currency": currency, "description": description.strip(),
            }
            st.success("Preview settings saved for this session.")
with right:
    st.subheader("Access model")
    st.caption("Role capabilities planned for the authenticated product.")
    roles = [
        ("Owner", "Full workspace control, members and settings"),
        ("Admin", "Manage members, data and workspace settings"),
        ("Analyst", "Explore, import and export business data"),
        ("Viewer", "Read-only access to approved dashboards"),
    ]
    for title, description in roles:
        st.markdown(f'<div class="panel" style="min-height:auto;margin-bottom:10px"><div class="panel-label">{title}</div><div style="color:#b4c6d5;font-size:.82rem;margin-top:6px">{description}</div></div>', unsafe_allow_html=True)

st.divider()
st.subheader("Team directory")
st.caption("Illustrative roster only. Invitations and persisted memberships are not enabled in this preview.")
st.dataframe(members, use_container_width=True, hide_index=True)
st.warning("Authentication, invitations, role changes and persistent workspace storage are not implemented yet. Do not enter real customer or employee data here.")
