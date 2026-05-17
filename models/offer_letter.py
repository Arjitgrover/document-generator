from __future__ import annotations

from datetime import date

from pydantic import Field

from models.shared import AppBaseModel


class OfferLetterRequest(AppBaseModel):
    employer_name: str = Field(min_length=2)
    candidate_name: str = Field(min_length=2)
    position_title: str = Field(min_length=2)
    start_date: date
    base_salary: float = Field(gt=0)
    bonus_details: str | None = None
    reporting_manager: str = Field(min_length=2)
    work_location: str = Field(min_length=2)
    benefits: list[str] = Field(default_factory=list)
    employment_type: str = Field(default="Full-time", min_length=2)
    offer_expiry_date: date | None = None
