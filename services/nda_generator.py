from __future__ import annotations

from models.nda import NDARequest
from utils.pdf_helpers import build_pdf, key_value_table, make_styles, section_story, title_story


def build_nda_pdf(request: NDARequest, sections: dict[str, str]) -> bytes:
    styles = make_styles()
    story = title_story(
        "Non-Disclosure Agreement",
        "Generated from verified request fields and AI-drafted narrative sections.",
        styles,
    )
    story.append(
        key_value_table(
            [
                ("Disclosing Party", request.disclosing_party),
                ("Receiving Party", request.receiving_party),
                ("Effective Date", request.effective_date.isoformat()),
                ("Jurisdiction", request.jurisdiction),
                ("Purpose", request.purpose),
                ("Confidentiality Period", f"{request.confidentiality_period_years} years"),
                ("Non-Compete Included", "Yes" if request.include_non_compete else "No"),
                ("Governing Law", request.governing_law or request.jurisdiction),
            ],
            styles,
        )
    )
    for section_title, content in sections.items():
        story.extend(section_story(section_title.replace("_", " ").title(), content, styles))
    return build_pdf(story, "Non-Disclosure Agreement")
