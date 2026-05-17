from __future__ import annotations

from datetime import date

from pydantic import Field

from models.shared import AppBaseModel


class NDARequest(AppBaseModel):
    disclosing_party: str = Field(min_length=2)
    receiving_party: str = Field(min_length=2)
    effective_date: date
    jurisdiction: str = Field(min_length=2)
    confidentiality_period_years: int = Field(default=2, ge=1, le=10)
    purpose: str = Field(min_length=10)
    include_non_compete: bool = False
    governing_law: str | None = None
