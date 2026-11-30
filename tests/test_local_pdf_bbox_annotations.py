from __future__ import annotations

try:
    import pymupdf as fitz  # type: ignore[import-not-found]
except ImportError:
    import fitz  # type: ignore[import-not-found,no-redef]

from deepreview.adapters.markdown_parser import parse_pdf_locally
from deepreview.report.source_annotations import build_source_annotations_for_export
from deepreview.types import AnnotationItem


def test_parse_pdf_locally_extracts_bboxes_and_page_geometry() -> None:
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    page.insert_text((72, 100), "First manuscript claim on short page.")
    page.insert_text((72, 130), "Second supporting method sentence.")
    pdf_bytes = doc.tobytes()
    doc.close()

    parsed = parse_pdf_locally(pdf_bytes)
    assert parsed.provider == "local_pymupdf"
    assert parsed.content_list is not None
    assert len(parsed.content_list) >= 2
    first = parsed.content_list[0]
    assert "bbox" in first
    assert first["page_width"] == 595.0
    assert first["page_height"] == 842.0

    exported = build_source_annotations_for_export(
        annotations=[
            AnnotationItem(
                id="ann-1",
                page=1,
                start_line=1,
                end_line=1,
                object_type="issue",
                severity="major",
                comment="Anchor should preserve full A4 page height.",
                text="First manuscript claim on short page.",
            )
        ],
        content_list=parsed.content_list,
    )
    assert len(exported) == 1
    rect = exported[0]["bounding_rect"]
    assert rect["width"] == 595.0
    assert rect["height"] == 842.0
    assert 65.0 <= rect["x1"] <= 80.0
    assert 85.0 <= rect["y1"] <= 105.0
