from __future__ import annotations

import pandas as pd


_PLAYBOOK = {
    "Champions": {
        "priority": "Protect value",
        "recommended_action": "VIP early access, loyalty recognition and service recovery",
        "channel": "Email / loyalty programme",
        "incentive_guardrail": "Avoid blanket discounts; use access and recognition first",
        "success_metric": "Repeat purchase rate and 90-day customer value",
    },
    "Loyal": {
        "priority": "Expand value",
        "recommended_action": "Relevant cross-sell and replenishment journeys",
        "channel": "Email / onsite personalisation",
        "incentive_guardrail": "Use product relevance before price incentives",
        "success_metric": "Cross-sell conversion and average order value",
    },
    "At risk": {
        "priority": "Win back",
        "recommended_action": "Personalised reminder tied to prior category or purchase cycle",
        "channel": "Email / consented messaging",
        "incentive_guardrail": "Test a small targeted incentive against a no-discount holdout",
        "success_metric": "Reactivation rate and incremental gross profit",
    },
    "Potential": {
        "priority": "Build habit",
        "recommended_action": "Second-purchase education, onboarding and complementary products",
        "channel": "Email / onsite personalisation",
        "incentive_guardrail": "Prefer useful bundles over broad percentage-off offers",
        "success_metric": "Second-purchase conversion and time to second order",
    },
}


def build_retention_playbook(rfm_data: pd.DataFrame) -> pd.DataFrame:
    """Summarise RFM segments into actionable, non-prescriptive campaign briefs."""
    columns = [
        "segment", "priority", "customers", "customer_revenue",
        "avg_risk_score", "recommended_action", "channel",
        "incentive_guardrail", "success_metric",
    ]
    if rfm_data.empty:
        return pd.DataFrame(columns=columns)

    required = {"customer_id", "segment", "monetary", "risk_score"}
    missing = required.difference(rfm_data.columns)
    if missing:
        raise ValueError(f"RFM data is missing required columns: {sorted(missing)}")

    summary = (
        rfm_data.groupby("segment", as_index=False)
        .agg(
            customers=("customer_id", "nunique"),
            customer_revenue=("monetary", "sum"),
            avg_risk_score=("risk_score", "mean"),
        )
    )
    for key, value in _PLAYBOOK.items():
        mask = summary["segment"].eq(key)
        for field, content in value.items():
            summary.loc[mask, field] = content

    summary["priority"] = summary["priority"].fillna("Review segment")
    summary["recommended_action"] = summary["recommended_action"].fillna(
        "Review customer behaviour before selecting a campaign"
    )
    summary["channel"] = summary["channel"].fillna("Use the customer's consented channel")
    summary["incentive_guardrail"] = summary["incentive_guardrail"].fillna(
        "Validate margin and test against a holdout before offering incentives"
    )
    summary["success_metric"] = summary["success_metric"].fillna(
        "Incremental gross profit and repeat purchase rate"
    )
    return summary[columns].sort_values(
        ["customers", "customer_revenue"], ascending=[False, False]
    ).reset_index(drop=True)
