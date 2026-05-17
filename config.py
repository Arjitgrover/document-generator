from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    gemini_model_name: str
    output_dir: Path
    max_file_age_seconds: int
    environment: str
    gemini_temperature: float = 0.3

    @property
    def has_gemini_credentials(self) -> bool:
        return bool(self.gemini_api_key.strip())


def get_settings() -> Settings:
    base_dir = Path(__file__).resolve().parent
    output_dir = Path(os.getenv("OUTPUT_DIR", "./output"))
    if not output_dir.is_absolute():
        output_dir = (base_dir / output_dir).resolve()

    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model_name=os.getenv("GEMINI_MODEL_NAME", "gemini-2.5-flash").strip() or "gemini-2.5-flash",
        output_dir=output_dir,
        max_file_age_seconds=int(os.getenv("MAX_FILE_AGE_SECONDS", "300")),
        environment=os.getenv("ENVIRONMENT", "development").strip() or "development",
    )


settings = get_settings()
