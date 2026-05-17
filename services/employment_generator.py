from __future__ import annotations

from models.employment import EmploymentContractRequest
from utils.pdf_helpers import build_pdf, bullet_lines, currency, key_value_table, make_styles, section_story, title_story


def build_employment_contract_pdf(
    request: EmploymentContractRequest, sections: dict[str, str]
) -> bytes:
    styles = make_styles()
    story = title_story(
        "Employment Contract",
        "Core employment terms below are sourced directly from the validated request payload.",
        styles,
    )
    story.append(
        key_value_table(
            [
                ("Employer", request.employer_name),
                ("Employee", request.employee_name),
                ("Role", request.role_title),
                ("Employment Type", request.employment_type),
                ("Start Date", request.start_date.isoformat()),
                ("Annual Salary", currency(request.annual_salary)),
                ("Benefits", bullet_lines(request.benefits)),
                ("Notice Period", f"{request.notice_period_days} days"),
                ("Manager", request.manager_name or "Not specified"),
                ("Work Location", request.work_location or "Not specified"),
                (
                    "Probation Period",
                    f"{request.probation_period_months} months"
                    if request.probation_period_months is not None
                    else "Not specified",
                ),
                ("Governing Law", request.governing_law or "Not specified"),
            ],
            styles,
        )
    )
    for section_title, content in sections.items():
        story.extend(section_story(section_title.replace("_", " ").title(), content, styles))
    return build_pdf(story, "Employment Contract")
