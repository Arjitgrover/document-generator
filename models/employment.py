from __future__ import annotations

from datetime import date

from pydantic import Field

from models.shared import AppBaseModel


class EmploymentContractRequest(AppBaseModel):
    employer_name: str = Field(min_length=2)
    employee_name: str = Field(min_length=2)
    role_title: str = Field(min_length=2)
    start_date: date
    annual_salary: float = Field(gt=0)
    benefits: list[str] = Field(default_factory=list)
    notice_period_days: int = Field(default=30, ge=0, le=365)
    employment_type: str = Field(default="Full-time", min_length=2)
    manager_name: str | None = None
    work_location: str | None = None
    probation_period_months: int | None = Field(default=None, ge=0, le=24)
    governing_law: str | None = None
