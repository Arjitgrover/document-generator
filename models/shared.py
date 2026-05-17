from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict


class DocumentType(str, Enum):
    NDA = "nda"
    FINANCIAL_SUMMARY = "financial-summary"
    EMPLOYMENT_CONTRACT = "employment-contract"
    SERVICE_AGREEMENT = "service-agreement"
    OFFER_LETTER = "offer-letter"


class AppBaseModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, use_enum_values=True)
