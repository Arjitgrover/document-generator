from __future__ import annotations

from pydantic import Field

from models.shared import AppBaseModel


class FinancialSummaryRequest(AppBaseModel):
    company_name: str = Field(min_length=2)
    period: str = Field(min_length=2)
    revenue: float = Field(ge=0)
    gross_profit: float
    operating_expenses: float = Field(ge=0)
    net_income: float
    cash_and_equivalents: float = Field(ge=0)
    total_assets: float = Field(ge=0)
    total_liabilities: float = Field(ge=0)
    yoy_revenue_growth: float | None = None
    analyst_notes: str | None = None
