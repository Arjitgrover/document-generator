from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from models.shared import DocumentType


_TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates" / "prompts"
_ENV = Environment(
    loader=FileSystemLoader(str(_TEMPLATE_DIR)),
    autoescape=False,
    trim_blocks=True,
    lstrip_blocks=True,
    undefined=StrictUndefined,
)

_TEMPLATE_MAP = {
    DocumentType.NDA: "nda.j2",
    DocumentType.FINANCIAL_SUMMARY: "financial.j2",
    DocumentType.EMPLOYMENT_CONTRACT: "employment_contract.j2",
    DocumentType.SERVICE_AGREEMENT: "service_agreement.j2",
    DocumentType.OFFER_LETTER: "offer_letter.j2",
}


def build_prompt(document_type: DocumentType, payload: dict) -> str:
    template_name = _TEMPLATE_MAP[document_type]
    template = _ENV.get_template(template_name)
    return template.render(**payload)
