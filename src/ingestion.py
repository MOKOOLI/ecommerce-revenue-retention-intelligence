from __future__ import annotations

from io import BytesIO

import pandas as pd

from src.cleaning import REQUIRED, clean_dataframe


def load_uploaded_dataset(content: bytes, filename: str) -> tuple[pd.DataFrame, dict]:
    """Parse and validate a CSV/XLSX upload without persisting it to disk."""
    suffix = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if suffix == "csv":
        raw = pd.read_csv(BytesIO(content))
    elif suffix in {"xlsx", "xls"}:
        raw = pd.read_excel(BytesIO(content))
    else:
        raise ValueError("Unsupported file type. Upload a CSV or Excel workbook.")

    if raw.empty:
        raise ValueError("The uploaded file contains no data rows.")

    missing = sorted(set(REQUIRED) - set(raw.columns))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    source_rows = len(raw)
    cleaned = clean_dataframe(raw)
    quality = cleaned.attrs.get("quality_report", {})
    report = {
        "source_rows": source_rows,
        "usable_rows": len(cleaned),
        "duplicate_rows_removed": source_rows - len(cleaned),
        "invalid_dates_repaired": quality.get("invalid_dates_repaired", 0),
        "rows_with_invalid_numeric_values": quality.get("rows_with_invalid_numeric_values", 0),
        "customers": int(cleaned["customer_id"].nunique()),
        "completed_orders": int(cleaned["is_completed"].sum()),
    }
    return cleaned, report
