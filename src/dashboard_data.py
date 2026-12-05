from __future__ import annotations

from collections.abc import Iterable
from datetime import date

import pandas as pd


def filter_orders(
    df: pd.DataFrame,
    *,
    start_date: date | str | None = None,
    end_date: date | str | None = None,
    channels: Iterable[str] | None = None,
    regions: Iterable[str] | None = None,
    categories: Iterable[str] | None = None,
) -> pd.DataFrame:
    """Return a filtered copy without mutating the source dataframe."""
    mask = pd.Series(True, index=df.index)

    if start_date is not None:
        mask &= df["order_date"].ge(pd.Timestamp(start_date))
    if end_date is not None:
        mask &= df["order_date"].lt(pd.Timestamp(end_date) + pd.Timedelta(days=1))

    for column, selected in (
        ("channel", channels),
        ("region", regions),
        ("category", categories),
    ):
        if selected is not None:
            values = list(selected)
            if not values:
                return df.iloc[0:0].copy()
            mask &= df[column].isin(values)

    return df.loc[mask].copy()
