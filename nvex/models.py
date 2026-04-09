from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field

WorkflowType = Literal["text-to-video", "reference-to-video", "first-last-frame", "extension"]
ApprovalType = Literal["storyboard", "repair"]
ClipStatus = Literal["queued", "running", "succeeded", "failed"]


class ReferenceAsset(BaseModel):
    name: str
    uri: str
    mime_type: str = "image/png"
    tags: list[str] = Field(default_factory=list)


class NormalizedBrief(BaseModel):
    creative_intent: str
    audience: str = "general"
    visual_style: str = "cinematic"
    aspect_ratio: str = "9:16"
    duration_seconds: int = 18
    key_moments: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)


class StoryboardShot(BaseModel):
    shot_id: str
    title: str
    description: str
    start_second: int
    duration_seconds: int
    action: str
    context: str
    camera: str
    style: str


class Storyboard(BaseModel):
    shots: list[StoryboardShot] = Field(default_factory=list)


class ShotPrompt(BaseModel):
    shot_id: str
    workflow: WorkflowType
    action: str
    context: str
    camera: str
    style: str
    negative_prompt: str = "avoid motion blur, avoid anatomy glitches, avoid text artifacts"
    reference_uris: list[str] = Field(default_factory=list)


class GeneratedClip(BaseModel):
    shot_id: str
    workflow: WorkflowType
    provider_job_id: str
    uri: str
    status: ClipStatus = "queued"
    notes: str = ""


class QAFinding(BaseModel):
    category: str
    timestamp_seconds: int
    severity: Literal["low", "medium", "high"]
    description: str


class QAResult(BaseModel):
    shot_id: str
    score: float
    summary: str
    findings: list[QAFinding] = Field(default_factory=list)


class RepairPlan(BaseModel):
    shot_id: str
    reason: str
    prompt_delta: str
    workflow_change: WorkflowType | None = None
    requires_human_approval: bool = True


class FailureCluster(BaseModel):
    label: str
    shot_ids: list[str] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)
    representative_issue: str


class TrainingExample(BaseModel):
    cluster_label: str
    prompt: str
    target_outcome: str


class ModeVersion(BaseModel):
    mode_name: str
    version: str
    status: Literal["active", "candidate", "archived"]
    source_clusters: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class IterationEvent(BaseModel):
    stage: str
    message: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ApprovalRequest(BaseModel):
    type: ApprovalType
    message: str
    payload: dict[str, Any] = Field(default_factory=dict)


class NVexState(BaseModel):
    version: str = "0.1"
    job_id: str = Field(default_factory=lambda: f"job-{uuid4().hex[:8]}")
    user_brief: str = ""
    normalized_brief: NormalizedBrief | None = None
    references: list[ReferenceAsset] = Field(default_factory=list)
    storyboard: Storyboard = Field(default_factory=Storyboard)
    shot_plan: list[ShotPrompt] = Field(default_factory=list)
    generation_strategy: dict[str, str] = Field(default_factory=dict)
    candidate_outputs: list[GeneratedClip] = Field(default_factory=list)
    qa_results: list[QAResult] = Field(default_factory=list)
    failure_clusters: list[FailureCluster] = Field(default_factory=list)
    repair_plan: list[RepairPlan] = Field(default_factory=list)
    human_feedback: list[str] = Field(default_factory=list)
    mode_active: str = "baseline-v0"
    mode_candidate: str | None = None
    training_job_status: str = "not-started"
    mode_eval_results: dict[str, float] = Field(default_factory=dict)
    final_output: list[GeneratedClip] = Field(default_factory=list)
    iteration_log: list[IterationEvent] = Field(default_factory=list)
    approvals: list[ApprovalRequest] = Field(default_factory=list)

    @classmethod
    def from_mapping(cls, payload: dict[str, Any] | None) -> "NVexState":
        if not payload:
            return cls()
        return cls.model_validate(payload)

    def log(self, stage: str, message: str) -> "NVexState":
        self.iteration_log.append(IterationEvent(stage=stage, message=message))
        return self

    def pending_approval(
        self,
        approval_type: ApprovalType,
        message: str,
        payload: dict[str, Any],
    ) -> None:
        self.approvals.append(ApprovalRequest(type=approval_type, message=message, payload=payload))

    def clear_approvals(self, approval_type: ApprovalType | None = None) -> None:
        if approval_type is None:
            self.approvals.clear()
            return
        self.approvals = [approval for approval in self.approvals if approval.type != approval_type]
