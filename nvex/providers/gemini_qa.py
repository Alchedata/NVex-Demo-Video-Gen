from __future__ import annotations

from dataclasses import dataclass

from nvex.config import Settings
from nvex.models import GeneratedClip, QAFinding, QAResult, ShotPrompt
from nvex.rubrics import RUBRIC_TEXT


@dataclass
class GeminiQAClient:
    settings: Settings

    def evaluate_clip(self, clip: GeneratedClip, prompt: ShotPrompt) -> QAResult:
        findings: list[QAFinding] = []
        score = 8.6

        if clip.workflow == "text-to-video":
            findings.append(
                QAFinding(
                    category="instruction-neglect",
                    timestamp_seconds=1,
                    severity="medium",
                    description="Add stronger subject identity cues for text-only generation.",
                )
            )
            score -= 1.2

        if "handheld" in prompt.camera:
            findings.append(
                QAFinding(
                    category="motion-artifact",
                    timestamp_seconds=2,
                    severity="low",
                    description="Handheld motion could introduce minor jitter.",
                )
            )
            score -= 0.4

        if prompt.reference_uris:
            score += 0.5

        summary = (
            f"Evaluated against rubric:\n{RUBRIC_TEXT}\n"
            f"Mock {'enabled' if self.settings.use_mocks else 'disabled'} for provider execution."
        )
        return QAResult(
            shot_id=clip.shot_id,
            score=max(0.0, min(10.0, round(score, 1))),
            summary=summary,
            findings=findings,
        )
