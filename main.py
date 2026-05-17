from __future__ import annotations

import asyncio
import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Callable
from uuid import uuid4

import aiofiles
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import FileResponse

from config import settings
from models.employment import EmploymentContractRequest
from models.financial import FinancialSummaryRequest
from models.nda import NDARequest
from models.offer_letter import OfferLetterRequest
from models.service_agreement import ServiceAgreementRequest
from models.shared import DocumentType
from services.ai_service import AIServiceError, ai_service
from services.employment_generator import build_employment_contract_pdf
from services.financial_generator import build_financial_summary_pdf
from services.nda_generator import build_nda_pdf
from services.offer_letter_generator import build_offer_letter_pdf
from services.service_agreement_generator import build_service_agreement_pdf


logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

GeneratorFn = Callable[[object, dict[str, str]], bytes]

GENERATOR_MAP: dict[DocumentType, GeneratorFn] = {
    DocumentType.NDA: build_nda_pdf,
    DocumentType.FINANCIAL_SUMMARY: build_financial_summary_pdf,
    DocumentType.EMPLOYMENT_CONTRACT: build_employment_contract_pdf,
    DocumentType.SERVICE_AGREEMENT: build_service_agreement_pdf,
    DocumentType.OFFER_LETTER: build_offer_letter_pdf,
}


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    await asyncio.to_thread(_cleanup_stale_files)
    yield


app = FastAPI(title="AI Document Generator", version="1.0.0", lifespan=lifespan)


@app.get("/health")
async def health() -> dict[str, str]:
    try:
        await ai_service.check_connectivity()
    except AIServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"status": "ok", "model": settings.gemini_model_name, "output_format": "pdf"}


@app.post("/generate/nda")
async def generate_nda(request: NDARequest, background_tasks: BackgroundTasks):
    return await _generate_document(DocumentType.NDA, request, background_tasks)


@app.post("/generate/financial-summary")
async def generate_financial_summary(
    request: FinancialSummaryRequest, background_tasks: BackgroundTasks
):
    return await _generate_document(DocumentType.FINANCIAL_SUMMARY, request, background_tasks)


@app.post("/generate/employment-contract")
async def generate_employment_contract(
    request: EmploymentContractRequest, background_tasks: BackgroundTasks
):
    return await _generate_document(DocumentType.EMPLOYMENT_CONTRACT, request, background_tasks)


@app.post("/generate/service-agreement")
async def generate_service_agreement(
    request: ServiceAgreementRequest, background_tasks: BackgroundTasks
):
    return await _generate_document(DocumentType.SERVICE_AGREEMENT, request, background_tasks)


@app.post("/generate/offer-letter")
async def generate_offer_letter(
    request: OfferLetterRequest, background_tasks: BackgroundTasks
):
    return await _generate_document(DocumentType.OFFER_LETTER, request, background_tasks)


async def _generate_document(
    document_type: DocumentType, request_model, background_tasks: BackgroundTasks
) -> FileResponse:
    try:
        payload = request_model.model_dump(mode="json")
        sections = await ai_service.generate_sections(document_type, payload)
        generator = GENERATOR_MAP[document_type]
        pdf_bytes = await asyncio.to_thread(generator, request_model, sections)
        file_path = settings.output_dir / _build_filename(document_type, payload)
        await _write_file(file_path, pdf_bytes)
        background_tasks.add_task(_safe_delete_file, file_path)
        return FileResponse(
            path=file_path,
            media_type="application/pdf",
            filename=file_path.name,
            background=background_tasks,
        )
    except AIServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Document generation failed for %s", document_type)
        raise HTTPException(status_code=500, detail="PDF generation failed.") from exc


async def _write_file(path: Path, payload: bytes) -> None:
    async with aiofiles.open(path, "wb") as file_handle:
        await file_handle.write(payload)


def _build_filename(document_type: DocumentType, payload: dict) -> str:
    principal_name = (
        payload.get("company_name")
        or payload.get("candidate_name")
        or payload.get("employee_name")
        or payload.get("client_name")
        or payload.get("receiving_party")
        or "document"
    )
    slug = "".join(char.lower() if char.isalnum() else "-" for char in str(principal_name))
    slug = "-".join(part for part in slug.split("-") if part)[:40] or "document"
    return f"{document_type.value}-{slug}-{uuid4().hex[:8]}.pdf"


def _safe_delete_file(path: Path) -> None:
    try:
        path.unlink(missing_ok=True)
    except Exception:
        logger.warning("Failed to delete temporary file: %s", path, exc_info=True)


def _cleanup_stale_files() -> None:
    cutoff = time.time() - settings.max_file_age_seconds
    for candidate in settings.output_dir.glob("*.pdf"):
        try:
            if candidate.stat().st_mtime < cutoff:
                candidate.unlink(missing_ok=True)
        except Exception:
            logger.warning("Failed to cleanup stale output file: %s", candidate, exc_info=True)
