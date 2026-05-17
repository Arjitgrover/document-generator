from __future__ import annotations

from models.financial import FinancialSummaryRequest
from utils.pdf_helpers import build_pdf, currency, key_value_table, make_styles, section_story, title_story


def build_financial_summary_pdf(
    request: FinancialSummaryRequest, sections: dict[str, str]
) -> bytes:
    styles = make_styles()
    story = title_story(
        "Financial Summary Report",
        "Narrative commentary is AI-generated. Financial facts are injected directly from the validated request.",
        styles,
    )
    story.append(
        key_value_table(
            [
                ("Company", request.company_name),
                ("Reporting Period", request.period),
                ("Revenue", currency(request.revenue)),
                ("Gross Profit", currency(request.gross_profit)),
                ("Operating Expenses", currency(request.operating_expenses)),
                ("Net Income", currency(request.net_income)),
                ("Cash and Equivalents", currency(request.cash_and_equivalents)),
                ("Total Assets", currency(request.total_assets)),
                ("Total Liabilities", currency(request.total_liabilities)),
                (
                    "YoY Revenue Growth",
                    f"{request.yoy_revenue_growth:.2f}%" if request.yoy_revenue_growth is not None else "Not provided",
                ),
            ],
            styles,
        )
    )
    for section_title, content in sections.items():
        story.extend(section_story(section_title.replace("_", " ").title(), content, styles))
    return build_pdf(story, "Financial Summary Report")
