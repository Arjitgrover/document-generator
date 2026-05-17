from __future__ import annotations

import asyncio
import json
from collections.abc import Mapping
from json import JSONDecodeError
import logging

from google import genai
from google.genai import types

from config import settings
from models.shared import DocumentType
from services.prompt_builder import build_prompt


logger = logging.getLogger(__name__)


class AIServiceError(RuntimeError):
    pass


class AIService:
    def __init__(self) -> None:
        self._client: genai.Client | None = None

    def _get_client(self) -> genai.Client:
        if self._client is None:
            if not settings.has_gemini_credentials:
                raise AIServiceError("GEMINI_API_KEY is not configured.")
            self._client = genai.Client(api_key=settings.gemini_api_key)
        return self._client

    async def generate_sections(self, document_type: DocumentType, payload: dict) -> dict[str, str]:
        prompt = build_prompt(document_type, payload)
        return await self._generate_json(prompt)

    async def check_connectivity(self) -> None:
        await self._generate_json(
            (
                "Return only valid JSON in the shape "
                '{"status":"ok"} with no markdown or commentary.'
            )
        )

    async def _generate_json(self, prompt: str) -> dict[str, str]:
        last_error: Exception | None = None
        for retry_index in range(2):
            retry_prompt = prompt
            if retry_index == 1:
                retry_prompt = (
                    f"{prompt}\n\n"
                    "Your previous response was invalid. Return only a valid JSON object. "
                    "Do not include markdown, code fences, or explanatory text."
                )

            try:
                response = await asyncio.to_thread(
                    self._get_client().models.generate_content,
                    model=settings.gemini_model_name,
                    contents=retry_prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=settings.gemini_temperature,
                    ),
                )
                return self._parse_json(response.parsed, response.text)
            except ValueError as exc:
                last_error = exc
                logger.warning("Gemini returned invalid JSON payload: %s", exc)
            except Exception as exc:  # pragma: no cover - depends on external API
                logger.exception("Gemini request failed")
                raise AIServiceError(self._build_error_message(exc)) from exc

        raise AIServiceError(self._build_error_message(last_error)) from last_error

    @staticmethod
    def _parse_json(parsed, raw_text: str | None) -> dict[str, str]:
        if isinstance(parsed, str):
            try:
                parsed = json.loads(parsed)
            except JSONDecodeError as exc:
                raise ValueError("Gemini response was plain text instead of a JSON object.") from exc

        if parsed is None:
            if raw_text:
                try:
                    parsed = json.loads(raw_text)
                except JSONDecodeError as exc:
                    raise ValueError("Gemini response was empty or not valid JSON.") from exc
            else:
                raise ValueError("Gemini response was empty.")
        if not isinstance(parsed, Mapping):
            raise ValueError("Gemini response was not a JSON object.")

        if not isinstance(parsed, dict):
            parsed = dict(parsed)

        normalized: dict[str, str] = {}
        for key, value in parsed.items():
            normalized[str(key)] = str(value).strip()
        if not normalized:
            raise ValueError("Gemini response was empty.")
        return normalized

    @staticmethod
    def _build_error_message(exc: Exception | None) -> str:
        base = "AI generation failed, retry."
        if exc is None:
            return base
        if settings.environment.lower() == "development":
            return f"{base} Cause: {exc}"
        return base


ai_service = AIService()
