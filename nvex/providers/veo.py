from __future__ import annotations

from dataclasses import dataclass
from hashlib import md5
from time import sleep
from uuid import uuid4

from nvex.config import Settings
from nvex.models import GeneratedClip, ShotPrompt


@dataclass
class VeoVideoClient:
    settings: Settings

    def submit_generation(self, prompt: ShotPrompt) -> str:
        return f"veo-{uuid4().hex[:10]}"

    def poll_generation(self, provider_job_id: str, shot_id: str, workflow: str) -> GeneratedClip:
        sleep(0.05)
        digest = md5(f"{provider_job_id}:{shot_id}".encode("utf-8")).hexdigest()[:10]
        uri = f"mock://generated/{shot_id}/{digest}.mp4"
        notes = "mock generation" if self.settings.use_mocks else "provider adapter scaffolded"
        return GeneratedClip(
            shot_id=shot_id,
            workflow=workflow,
            provider_job_id=provider_job_id,
            uri=uri,
            status="succeeded",
            notes=notes,
        )

    def generate_video(self, prompt: ShotPrompt) -> GeneratedClip:
        provider_job_id = self.submit_generation(prompt)
        return self.poll_generation(provider_job_id, prompt.shot_id, prompt.workflow)
