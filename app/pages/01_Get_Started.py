from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="Get started | Commerce Intelligence", page_icon="◈", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root{--line:rgba(148,170,194,.14);--teal:#55e0ce}
    html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
    .stApp{background:radial-gradient(ellipse at 12% -8%,rgba(31,111,125,.22),transparent 36%),#07111d;color:#edf4fb}
    [data-testid="stMain"] .block-container{max-width:1180px;padding-top:2rem}
    [data-testid="stSidebar"]{background:linear-gradient(180deg,#0b1928,#091522);border-right:1px solid var(--line)}
    h1,h2,h3{font-family:'Manrope',sans-serif!important;letter-spacing:-.04em}
    .topline{display:flex;justify-content:space-between;align-items:center;padding-bottom:17px;border-bottom:1px solid var(--line);margin-bottom:24px}
    .brand{font-family:'Manrope',sans-serif;font-weight:800;letter-spacing:-.04em;color:#edf7fb}
    .brand small{display:block;color:#7895aa;font:600 .65rem 'DM Sans';letter-spacing:.13em;margin-top:3px}
    .pill{border:1px solid rgba(85,224,206,.25);border-radius:999px;padding:7px 12px;color:#8ce8dc;background:rgba(47,183,165,.08);font-size:.68rem;font-weight:700}
    .hero{border:1px solid rgba(85,224,206,.22);background:radial-gradient(ellipse at 90% 0%,rgba(53,172,174,.17),transparent 38%),linear-gradient(115deg,#10313c,#0d1d2d 68%,#13283a);border-radius:20px;padding:27px 30px;margin-bottom:22px}
    .eyebrow{color:#73e5d5;font-size:.66rem;font-weight:800;letter-spacing:.16em}
    .hero h1{font-size:2rem!important;margin:.55rem 0!important}
    .hero p{color:#aabed0;max-width:720px;line-height:1.7;margin-bottom:0}
    .step{border:1px solid var(--line);border-radius:14px;padding:15px 16px;background:rgba(15,31,47,.82);min-height:84px}
    .step.active{border-color:rgba(85,224,206,.48);background:rgba(39,126,122,.14)}
    .step-no{color:#70e1d2;font-size:.68rem;font-weight:800;letter-spacing:.12em}
    .step-title{font-family:'Manrope';font-weight:700;color:#eaf3fa;margin-top:5px}
    [data-testid="stForm"]{border:1px solid var(--line);border-radius:16px;background:rgba(13,28,43,.7);padding:22px}
    .stButton>button,button[kind="primary"]{border-radius:10px;border:1px solid rgba(85,224,206,.35);background:rgba(55,180,164,.16);color:#d8fff8;font-weight:700}
    </style>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("## ◈ Commerce Intelligence")
st.sidebar.caption("PRODUCT SETUP")
st.sidebar.info("Preview wizard · session only")

if "setup_step" not in st.session_state:
    st.session_state.setup_step = 1
if "setup_values" not in st.session_state:
    st.session_state.setup_values = {
        "organization": "", "industry": "General retail", "team_size": "2–10",
        "currency": "USD", "timezone": "Europe/Berlin", "source": "CSV / Excel",
        "goal": "Improve repeat purchases",
    }

values = st.session_state.setup_values
step = st.session_state.setup_step

st.markdown(
    """
    <div class="topline">
      <div class="brand">COMMERCE INTELLIGENCE<small>PRODUCT ONBOARDING</small></div>
      <span class="pill">● INTERACTIVE PREVIEW</span>
    </div>
    <div class="hero">
      <div class="eyebrow">A BETTER VIEW OF YOUR BUSINESS</div>
      <h1>Build your commerce workspace.</h1>
      <p>A short setup flow to shape your reporting environment. Your choices remain in this Streamlit session; no account is created and no data is sent to a service.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

step_cols = st.columns(3, gap="small")
for i, (number, title) in enumerate([(1, "Organization"), (2, "Data source"), (3, "Growth goals")]):
    with step_cols[i]:
        active = "active" if step == number else ""
        st.markdown(f'<div class="step {active}"><div class="step-no">STEP 0{number}</div><div class="step-title">{title}</div></div>', unsafe_allow_html=True)

st.write("")
if step == 1:
    st.subheader("Tell us about your business")
    st.caption("Set the reporting context used throughout your workspace.")
    with st.form("setup_organization"):
        organization = st.text_input("Organization name", value=values["organization"], placeholder="e.g. Northstar Commerce")
        c1, c2 = st.columns(2)
        with c1:
            industry = st.selectbox("Industry", ["General retail", "Fashion & apparel", "Beauty & wellness", "Consumer electronics", "Food & beverage", "Home & lifestyle", "Other"], index=["General retail", "Fashion & apparel", "Beauty & wellness", "Consumer electronics", "Food & beverage", "Home & lifestyle", "Other"].index(values["industry"]))
            team_size = st.selectbox("Team size", ["Just me", "2–10", "11–50", "51–200", "201+"], index=["Just me", "2–10", "11–50", "51–200", "201+"].index(values["team_size"]))
        with c2:
            currency = st.selectbox("Reporting currency", ["USD", "EUR", "GBP", "AED", "IRR"], index=["USD", "EUR", "GBP", "AED", "IRR"].index(values["currency"]))
            timezone = st.selectbox("Reporting timezone", ["Europe/Berlin", "UTC", "America/New_York", "Asia/Dubai", "Asia/Tehran"], index=["Europe/Berlin", "UTC", "America/New_York", "Asia/Dubai", "Asia/Tehran"].index(values["timezone"]))
        submitted = st.form_submit_button("Continue to data source →", type="primary")
    if submitted:
        if not organization.strip():
            st.error("Enter an organization name to continue.")
        else:
            values.update(organization=organization.strip(), industry=industry, team_size=team_size, currency=currency, timezone=timezone)
            st.session_state.setup_values = values
            st.session_state.setup_step = 2
            st.rerun()

elif step == 2:
    st.subheader("Where does your commerce data live?")
    st.caption("Choose the first source you would connect. This selection does not authorize or initiate a connection.")
    options = {
        "CSV / Excel": "Start with a prepared order export. Available in the current analytics dashboard.",
        "Shopify": "Planned read-only integration for orders, products and customers.",
        "WooCommerce": "Planned integration for store orders, catalog and customer records.",
        "REST API / Custom": "For a proprietary storefront or internal commerce platform.",
        "Data warehouse": "For teams with governed analytics datasets already in a warehouse.",
    }
    source = st.radio("Preferred data source", list(options), index=list(options).index(values["source"]), format_func=lambda item: f"{item} — {options[item]}", label_visibility="collapsed")
    st.info("Connector availability is not implied by selecting a source. Shopify, WooCommerce, REST API and warehouse integrations are not active.")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("← Back", use_container_width=True):
            st.session_state.setup_step = 1
            st.rerun()
    with c2:
        if st.button("Continue to growth goals →", type="primary", use_container_width=True):
            values["source"] = source
            st.session_state.setup_values = values
            st.session_state.setup_step = 3
            st.rerun()

else:
    st.subheader("What would you like to improve first?")
    st.caption("Choose the main outcome to prioritize in your executive dashboard.")
    goals = ["Improve repeat purchases", "Increase gross margin", "Grow revenue efficiently", "Reduce discount dependency", "Understand customer lifetime value"]
    goal = st.radio("Primary business goal", goals, index=goals.index(values["goal"]), label_visibility="collapsed")
    st.write("")
    st.markdown("#### Your workspace brief")
    summary = st.session_state.setup_values
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**Organization**  \n{summary['organization']}  \n\n**Industry**  \n{summary['industry']}  \n\n**Team size**  \n{summary['team_size']}")
    with c2:
        st.markdown(f"**Reporting**  \n{summary['currency']} · {summary['timezone']}  \n\n**Initial data source**  \n{summary['source']}  \n\n**Primary goal**  \n{goal}")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("← Back", use_container_width=True):
            st.session_state.setup_step = 2
            st.rerun()
    with c2:
        if st.button("Complete preview setup", type="primary", use_container_width=True):
            values["goal"] = goal
            st.session_state.setup_values = values
            st.session_state.setup_complete = True
            st.success("Your preview workspace brief is ready.")
            st.json(values)
            st.caption("Preview only: this does not create an account, provision a workspace or persist settings.")
            if st.button("Start a new setup"):
                for key in ["setup_step", "setup_values", "setup_complete"]:
                    st.session_state.pop(key, None)
                st.rerun()

if st.session_state.get("setup_complete"):
    st.success("Setup brief completed in this session.")
