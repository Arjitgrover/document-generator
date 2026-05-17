from __future__ import annotations

from datetime import date

from pydantic import Field

from models.shared import AppBaseModel


class ServiceAgreementRequest(AppBaseModel):
    service_provider: str = Field(min_length=2)
    client_name: str = Field(min_length=2)
    effective_date: date
    services_scope: str = Field(min_length=10)
    deliverables: list[str] = Field(default_factory=list)
    fee_amount: float = Field(gt=0)
    fee_currency: str = Field(default="USD", min_length=3, max_length=3)
    payment_terms: str = Field(min_length=5)
    term_months: int | None = Field(default=None, ge=1, le=120)
    termination_notice_days: int = Field(default=30, ge=0, le=365)
    jurisdiction: str = Field(min_length=2)
