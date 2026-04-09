from __future__ import annotations

import re
from math import floor

from nvex.models import (
    GeneratedClip,
    NormalizedBrief,
    QAResult,
    ReferenceAsset,
    RepairPlan,
    ShotPrompt,
    Storyboard,
    StoryboardShot,
)
from nvex.reference_manager import assign_references

STYLE_KEYWORDS = {
    "noir": "neo-noir",
    "anime": "anime",
    "luxury": "luxury commercial",
    "cinematic": "cinematic",
    "documentary": "documentary realism",
}

CAMERA_PATTERNS = [
    "slow push-in",
    "handheld follow",
    "overhead drift",
    "locked hero frame",
]


def interpret_brief(
    raw_brief: str,
    references: list[ReferenceAsset] | None = None,
) -> NormalizedBrief:
    lowered = raw_brief.lower()
    style = next((value for key, value in STYLE_KEYWORDS.items() if key in lowered), "cinematic")
    duration_match = re.search(r"(\d{1,2})\s*(second|sec|s)\b", lowered)
    duration_seconds = int(duration_match.group(1)) if duration_match else 18

    moments = [
        segment.strip().capitalize()
        for segment in re.split(r"[\.;]", raw_brief)
        if segment.strip()
    ]
    if not moments:
        moments = [
            "Introduce the hero moment",
            "Show product transformation",
            "Land the closing beat",
        ]

    constraints = ["Portrait-first composition", "Keep subject identity consistent"]
    if references:
        constraints.append("Honor provided references")

    return NormalizedBrief(
        creative_intent=raw_brief.strip(),
        visual_style=style,
        duration_seconds=duration_seconds,
        key_moments=moments[:4],
        constraints=constraints,
    )


def plan_storyboard(brief: NormalizedBrief) -> Storyboard:
    shot_count = min(4, max(2, len(brief.key_moments)))
    duration = max(brief.duration_seconds, shot_count * 3)
    base_duration = max(3, floor(duration / shot_count))

    shots: list[StoryboardShot] = []
    cursor = 0
    for index in range(shot_count):
        moment = brief.key_moments[index % len(brief.key_moments)]
        shot_duration = base_duration if index < shot_count - 1 else max(3, duration - cursor)
        shots.append(
            StoryboardShot(
                shot_id=f"shot-{index + 1}",
                title=f"Beat {index + 1}",
                description=moment,
                start_second=cursor,
                duration_seconds=shot_duration,
                action=f"Highlight {moment.lower()}",
                context=f"Portrait 9:16 scene for {brief.audience} audience",
                camera=CAMERA_PATTERNS[index % len(CAMERA_PATTERNS)],
                style=brief.visual_style,
            )
        )
        cursor += shot_duration
    return Storyboard(shots=shots)


def choose_workflow(shot: StoryboardShot, reference_uris: list[str]) -> str:
    if len(reference_uris) >= 2:
        return "first-last-frame"
    if reference_uris:
        return "reference-to-video"
    if "continue" in shot.description.lower() or "extension" in shot.description.lower():
        return "extension"
    return "text-to-video"


def design_shot_prompts(
    storyboard: Storyboard,
    references: list[ReferenceAsset],
) -> tuple[list[ShotPrompt], dict[str, str]]:
    assignments = assign_references(storyboard, references)
    prompts: list[ShotPrompt] = []
    strategies: dict[str, str] = {}

    for shot in storyboard.shots:
        reference_uris = assignments.get(shot.shot_id, [])
        workflow = choose_workflow(shot, reference_uris)
        strategies[shot.shot_id] = workflow
        prompts.append(
            ShotPrompt(
                shot_id=shot.shot_id,
                workflow=workflow,
                action=shot.action,
                context=shot.context,
                camera=shot.camera,
                style=shot.style,
                reference_uris=reference_uris,
            )
        )
    return prompts, strategies


def build_repair_plan(
    qa_results: list[QAResult],
    shot_prompts: list[ShotPrompt],
) -> list[RepairPlan]:
    prompts_by_shot = {prompt.shot_id: prompt for prompt in shot_prompts}
    plans: list[RepairPlan] = []

    for result in qa_results:
        if result.score >= 7:
            continue
        prompt = prompts_by_shot[result.shot_id]
        categories = ", ".join(finding.category for finding in result.findings) or "low quality"
        workflow_change = "reference-to-video" if not prompt.reference_uris else None
        plans.append(
            RepairPlan(
                shot_id=result.shot_id,
                reason=result.summary,
                prompt_delta=f"Increase fidelity and correct defects: {categories}",
                workflow_change=workflow_change,
            )
        )
    return plans


def substitute_repaired_clips(
    existing_clips: list[GeneratedClip], repaired_clips: list[GeneratedClip]
) -> list[GeneratedClip]:
    replacements = {clip.shot_id: clip for clip in repaired_clips}
    return [replacements.get(clip.shot_id, clip) for clip in existing_clips]
