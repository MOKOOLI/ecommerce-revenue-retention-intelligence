import pandas as pd

from src.dashboard_data import filter_orders


def sample_orders():
    return pd.DataFrame(
        {
            "order_date": pd.to_datetime(["2025-01-01 09:00", "2025-01-31 23:59", "2025-02-01 00:00"]),
            "channel": ["web", "marketplace", "web"],
            "region": ["North", "South", "North"],
            "category": ["fashion", "electronics", "fashion"],
        }
    )


def test_filter_includes_entire_end_date_and_applies_dimensions():
    source = sample_orders()
    result = filter_orders(source, start_date="2025-01-01", end_date="2025-01-31", channels=["marketplace"], regions=["South"], categories=["electronics"])
    assert len(result) == 1
    assert result.iloc[0]["region"] == "South"


def test_empty_selection_returns_empty_copy():
    source = sample_orders()
    result = filter_orders(source, channels=[])
    assert result.empty
    assert result is not source


def test_filter_does_not_mutate_source():
    source = sample_orders()
    before = source.copy(deep=True)
    filter_orders(source, start_date="2025-01-02")
    pd.testing.assert_frame_equal(source, before)
