import pandas as pd
import pytest

from src.retention_playbook import build_retention_playbook


def sample_rfm():
    return pd.DataFrame(
        {
            "customer_id": ["c1", "c2", "c3", "c4"],
            "segment": ["At risk", "At risk", "Champions", "New segment"],
            "monetary": [120.0, 80.0, 500.0, 25.0],
            "risk_score": [3.0, 4.0, 0.5, 1.0],
        }
    )


def test_playbook_aggregates_segments_and_includes_guardrails():
    result = build_retention_playbook(sample_rfm())
    at_risk = result.set_index("segment").loc["At risk"]
    assert at_risk.customers == 2
    assert at_risk.customer_revenue == 200.0
    assert "holdout" in at_risk.incentive_guardrail
    assert result.iloc[0].segment == "At risk"


def test_empty_rfm_returns_stable_schema():
    result = build_retention_playbook(pd.DataFrame())
    assert result.empty
    assert "recommended_action" in result.columns


def test_missing_required_column_fails_clearly():
    with pytest.raises(ValueError, match="missing required columns"):
        build_retention_playbook(pd.DataFrame({"customer_id": ["c1"]}))
