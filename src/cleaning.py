from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED = [
    "order_id", "order_date", "customer_id", "product", "category",
    "channel", "region", "quantity", "unit_price", "unit_cost",
    "discount_pct", "status",
]


def clean_dataframe(raw: pd.DataFrame) -> pd.DataFrame:
    missing = sorted(set(REQUIRED) - set(raw.columns))
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    if raw.empty:
        raise ValueError("The uploaded dataset contains no records.")

    df = raw.copy()
    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce", utc=True
    ).dt.tz_convert(None)
    for column in ["quantity", "unit_price", "unit_cost", "discount_pct"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    invalid_dates = int(df["order_date"].isna().sum())
    if df["order_date"].notna().sum() == 0:
        raise ValueError("No valid order dates were found in the uploaded dataset.")
    df["order_date"] = df["order_date"].fillna(df["order_date"].median())

    df["category"] = (
        df["category"].astype("string").str.strip().str.lower()
        .replace({"home & garden": "home", "home and garden": "home", "elec.": "electronics"})
    )
    df["channel"] = df["channel"].astype("string").str.strip().str.lower()
    df["region"] = df["region"].astype("string").str.strip().str.title()
    df["status"] = df["status"].astype("string").str.strip().str.lower()

    invalid_numeric = int(df[["quantity", "unit_price", "unit_cost", "discount_pct"]].isna().any(axis=1).sum())
    for column in ["quantity", "unit_price", "unit_cost", "discount_pct"]:
        df[column] = df[column].fillna(0)
    df["discount_pct"] = df["discount_pct"].clip(0, 0.95)
    df["quantity"] = df["quantity"].clip(lower=1)
    df["customer_id"] = df["customer_id"].fillna("UNKNOWN")

    df["is_completed"] = df["status"].eq("completed")
    df["is_refund"] = df["status"].eq("refunded")
    df["is_cancelled"] = df["status"].eq("cancelled")
    sign = np.where(df["is_refund"], -1, 1)
    df["gross_sales"] = df["quantity"] * df["unit_price"] * sign
    df["discount_value"] = df["gross_sales"].abs() * df["discount_pct"]
    df["net_revenue"] = df["gross_sales"] * (1 - df["discount_pct"])
    df["cost"] = df["quantity"] * df["unit_cost"] * sign
    df["gross_profit"] = df["net_revenue"] - df["cost"]
    df["margin_pct"] = np.where(
        df["net_revenue"] != 0, df["gross_profit"] / df["net_revenue"], 0
    )
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    df.attrs["quality_report"] = {
        "invalid_dates_repaired": invalid_dates,
        "rows_with_invalid_numeric_values": invalid_numeric,
    }
    return df


def load_and_clean(path: str | Path) -> pd.DataFrame:
    return clean_dataframe(pd.read_csv(path))


def completed(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["is_completed"] & (df["customer_id"] != "UNKNOWN")].copy()
