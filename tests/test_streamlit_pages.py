import ast
from pathlib import Path


def test_streamlit_page_modules_parse():
    pages_dir = Path(__file__).resolve().parents[1] / "app" / "pages"
    page_files = sorted(pages_dir.glob("*.py"))
    assert page_files, "Expected at least one Streamlit multipage module"

    for page_file in page_files:
        ast.parse(page_file.read_text(encoding="utf-8"), filename=str(page_file))
