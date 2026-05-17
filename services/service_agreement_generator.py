from __future__ import annotations

from models.service_agreement import ServiceAgreementRequest
from utils.pdf_helpers import build_pdf, bullet_lines, currency, key_value_table, make_styles, section_story, title_story


def build_service_agreement_pdf(
    request: ServiceAgreementRequest, sections: dict[str, str]
) -> bytes:
    styles = make_styles()
    story = title_story(
        "Service Agreement",
        "Commercial data and party details are inserted directly from the request model.",
        styles,
    )
    story.append(
        key_value_table(
            [
                ("Service Provider", request.service_provider),
                ("Client", request.client_name),
                ("Effective Date", request.effective_date.isoformat()),
                ("Services Scope", request.services_scope),
                ("Deliverables", bullet_lines(request.deliverables)),
                ("Fee", currency(request.fee_amount, request.fee_currency)),
                ("Payment Terms", request.payment_terms),
                (
                    "Term",
                    f"{request.term_months} months" if request.term_months is not None else "Open-ended",
                ),
                ("Termination Notice", f"{request.termination_notice_days} days"),
                ("Jurisdiction", request.jurisdiction),
            ],
            styles,
        )
    )
    for section_title, content in sections.items():
        story.extend(section_story(section_title.replace("_", " ").title(), content, styles))
    return build_pdf(story, "Service Agreement")
