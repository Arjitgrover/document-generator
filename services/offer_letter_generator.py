from __future__ import annotations

from models.offer_letter import OfferLetterRequest
from utils.pdf_helpers import build_pdf, bullet_lines, currency, key_value_table, make_styles, section_story, title_story


def build_offer_letter_pdf(request: OfferLetterRequest, sections: dict[str, str]) -> bytes:
    styles = make_styles()
    story = title_story(
        "Offer Letter",
        "Candidate-specific facts are taken only from the request payload.",
        styles,
    )
    story.append(
        key_value_table(
            [
                ("Employer", request.employer_name),
                ("Candidate", request.candidate_name),
                ("Position", request.position_title),
                ("Employment Type", request.employment_type),
                ("Start Date", request.start_date.isoformat()),
                ("Base Salary", currency(request.base_salary)),
                ("Bonus Details", request.bonus_details or "Not specified"),
                ("Reporting Manager", request.reporting_manager),
                ("Work Location", request.work_location),
                ("Benefits", bullet_lines(request.benefits)),
                (
                    "Offer Expiry Date",
                    request.offer_expiry_date.isoformat() if request.offer_expiry_date else "Not specified",
                ),
            ],
            styles,
        )
    )
    for section_title, content in sections.items():
        story.extend(section_story(section_title.replace("_", " ").title(), content, styles))
    return build_pdf(story, "Offer Letter")
