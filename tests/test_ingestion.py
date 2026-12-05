from io import BytesIO

import pandas as pd
import pytest

from src.cleaning import REQUIRED
from src.ingestion import load_uploaded_dataset


def source_frame():
    return pd.DataFrame(
        [
            ["o1", "2026-01-02", "c1", "Item A", "Home", "Web", "West", 2, 20, 8, 0.1, "completed"],
            ["o1", "2026-01-02", "c1", "Item A", "Home", "Web", "West", 2, 20, 8, 0.1, "completed"],
            ["o2", "2026-01-03", "c2", "Item B", "Tech", "Store", "East", 1, 50, 25, 0, "completed"],
        ],
        columns=REQUIRED,
    )


def test_csv_upload_reports_duplicates_and_metrics():
    content = source_frame().to_csv(index=False).encode()
    cleaned, report = load_uploaded_dataset(content, "orders.csv")
    assert len(cleaned) == 2
    assert report["source_rows"] == 3
    assert report["duplicate_rows_removed"] == 1
    assert report["customers"] == 2


def test_excel_upload_is_supported():
    stream = BytesIO()
    source_frame().to_excel(stream, index=False)
    cleaned, report = load_uploaded_dataset(stream.getvalue(), "orders.xlsx")
    assert len(cleaned) == 2
    assert report["completed_orders"] == 2


def test_missing_columns_fail_with_actionable_message():
    content = pd.DataFrame({"order_id": ["o1"]}).to_csv(index=False).encode()
    with pytest.raises(ValueError, match="Missing required columns"):
        load_uploaded_dataset(content, "orders.csv")


def test_unsupported_file_type_is_rejected():
    with pytest.raises(ValueError, match="Unsupported file type"):
        load_uploaded_dataset(b"anything", "orders.json")
