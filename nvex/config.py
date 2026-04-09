from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(".env.local"), override=False)
load_dotenv(dotenv_path=Path(".env"), override=False)


@dataclass(frozen=True)
class Settings:
    env: str = os.getenv("NVEX_ENV", "development")
    use_mocks: bool = os.getenv("NVEX_USE_MOCKS", "true").lower() == "true"
    storage_root: Path = Path(os.getenv("NVEX_STORAGE_ROOT", "./data"))
    google_cloud_project: str = os.getenv("GOOGLE_CLOUD_PROJECT", "")
    google_cloud_location: str = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
    google_application_credentials: str = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")
    veo_model: str = os.getenv("VEO_MODEL", "veo-3.1-generate-preview")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
    langsmith_tracing: bool = os.getenv("LANGSMITH_TRACING", "true").lower() == "true"
    langsmith_endpoint: str = os.getenv(
        "LANGSMITH_ENDPOINT", "https://api.smith.langchain.com"
    )
    langsmith_api_key: str = os.getenv("LANGSMITH_API_KEY", "")
    langsmith_project: str = os.getenv("LANGSMITH_PROJECT", "nvex-demo-video-gen")

    @property
    def veo_enabled(self) -> bool:
        return bool(self.google_cloud_project and not self.use_mocks)

    @property
    def gemini_enabled(self) -> bool:
        return bool(self.google_cloud_project and not self.use_mocks)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.storage_root.mkdir(parents=True, exist_ok=True)
    return settings
