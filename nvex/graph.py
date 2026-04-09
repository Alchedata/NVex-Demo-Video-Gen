from __future__ import annotations

from pathlib import Path
from typing import Any

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from nvex.config import Settings, get_settings
from nvex.mode_registry import ModeRegistry
from nvex.models import NVexState, ShotPrompt
from nvex.planners import (
    build_repair_plan,
    design_shot_prompts,
    interpret_brief,
    plan_storyboard,
    substitute_repaired_clips,
)
from nvex.post_training import cluster_failures, generate_targeted_data
from nvex.providers.gemini_qa import GeminiQAClient
from nvex.providers.veo import VeoVideoClient

StatePayload = dict[str, Any]


class GraphDependencies:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        registry_path = Path(self.settings.storage_root) / "mode_registry.json"
        self.video_client = VeoVideoClient(self.settings)
        self.qa_client = GeminiQAClient(self.settings)
        self.mode_registry = ModeRegistry(registry_path)


def _state(payload: StatePayload | NVexState | None) -> NVexState:
    if isinstance(payload, NVexState):
        return payload
    return NVexState.from_mapping(payload)


def _dump(state: NVexState) -> StatePayload:
    return state.model_dump(mode="json")


def build_graph(dependencies: GraphDependencies | None = None):
    deps = dependencies or GraphDependencies()
    graph = StateGraph(dict)

    def brief_interpreter_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        state.normalized_brief = interpret_brief(state.user_brief, state.references)
        state.log("brief-interpreter", "Normalized user brief into structured schema.")
        return _dump(state)

    def storyboard_planner_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        if state.normalized_brief is None:
            raise ValueError("normalized_brief must exist before storyboard planning")
        state.storyboard = plan_storyboard(state.normalized_brief)
        state.pending_approval(
            "storyboard",
            "Approve storyboard before generation.",
            {"shots": [shot.model_dump(mode='json') for shot in state.storyboard.shots]},
        )
        state.log("storyboard-planner", "Generated storyboard shots.")
        return _dump(state)

    def storyboard_approval_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        response = interrupt(
            {
                "type": "storyboard",
                "message": "Approve the storyboard or provide edits.",
                "shots": [shot.model_dump(mode="json") for shot in state.storyboard.shots],
            }
        )
        if isinstance(response, dict):
            feedback = response.get("feedback", "Storyboard approved.")
        else:
            feedback = str(response)
        state.human_feedback.append(feedback)
        state.clear_approvals("storyboard")
        state.log("storyboard-approval", feedback)
        return _dump(state)

    def shot_designer_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        prompts, strategy = design_shot_prompts(state.storyboard, state.references)
        state.shot_plan = prompts
        state.generation_strategy = strategy
        state.log("shot-designer", "Built Veo-compatible shot prompts.")
        return _dump(state)

    def generation_executor_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        generated = [deps.video_client.generate_video(prompt) for prompt in state.shot_plan]
        state.candidate_outputs = generated
        state.log("generation-executor", f"Generated {len(generated)} candidate clips.")
        return _dump(state)

    def qa_judge_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        prompts_by_shot = {prompt.shot_id: prompt for prompt in state.shot_plan}
        state.qa_results = [
            deps.qa_client.evaluate_clip(clip, prompts_by_shot[clip.shot_id])
            for clip in state.candidate_outputs
        ]
        state.log("qa-judge", "Scored generated clips and recorded findings.")
        return _dump(state)

    def repair_planner_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        state.repair_plan = build_repair_plan(state.qa_results, state.shot_plan)
        if state.repair_plan:
            state.pending_approval(
                "repair",
                "Approve repair prompts before regeneration.",
                {"repairs": [plan.model_dump(mode='json') for plan in state.repair_plan]},
            )
        state.log("repair-planner", f"Prepared {len(state.repair_plan)} repair plans.")
        return _dump(state)

    def repair_approval_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        response = interrupt(
            {
                "type": "repair",
                "message": "Approve repairs or provide edits.",
                "repairs": [plan.model_dump(mode="json") for plan in state.repair_plan],
            }
        )
        if isinstance(response, dict):
            feedback = response.get("feedback", "Repairs approved.")
        else:
            feedback = str(response)
        state.human_feedback.append(feedback)
        state.clear_approvals("repair")
        state.log("repair-approval", feedback)
        return _dump(state)

    def repair_execution_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        prompt_map: dict[str, ShotPrompt] = {prompt.shot_id: prompt for prompt in state.shot_plan}
        repaired_prompts: list[ShotPrompt] = []
        for plan in state.repair_plan:
            prompt = prompt_map[plan.shot_id].model_copy(deep=True)
            prompt.context = f"{prompt.context}. {plan.prompt_delta}"
            if plan.workflow_change:
                prompt.workflow = plan.workflow_change
            repaired_prompts.append(prompt)

        repaired_clips = [deps.video_client.generate_video(prompt) for prompt in repaired_prompts]
        state.candidate_outputs = substitute_repaired_clips(state.candidate_outputs, repaired_clips)
        state.log("repair-executor", f"Regenerated {len(repaired_clips)} repaired clips.")
        return _dump(state)

    def post_training_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        state.failure_clusters = cluster_failures(state.qa_results)
        datasets = generate_targeted_data(state.failure_clusters)
        state.training_job_status = "prepared" if datasets else "skipped"
        if state.failure_clusters:
            candidate = deps.mode_registry.register_candidate(
                mode_name="nvex-demo-mode",
                source_clusters=[cluster.label for cluster in state.failure_clusters],
            )
            state.mode_candidate = f"{candidate.mode_name}:{candidate.version}"
        state.log(
            "post-training",
            "Prepared "
            f"{len(datasets)} synthetic training examples across "
            f"{len(state.failure_clusters)} clusters.",
        )
        return _dump(state)

    def finalizer_node(payload: StatePayload) -> StatePayload:
        state = _state(payload)
        state.final_output = state.candidate_outputs
        if state.qa_results:
            average_score = sum(result.score for result in state.qa_results) / len(state.qa_results)
            state.mode_eval_results = {"average_score": round(average_score, 2)}
        state.log("finalizer", "Prepared final reel metadata.")
        return _dump(state)

    def route_after_repairs(payload: StatePayload) -> str:
        state = _state(payload)
        return "repair-approval" if state.repair_plan else "post-training"

    graph.add_node("brief-interpreter", brief_interpreter_node)
    graph.add_node("storyboard-planner", storyboard_planner_node)
    graph.add_node("storyboard-approval", storyboard_approval_node)
    graph.add_node("shot-designer", shot_designer_node)
    graph.add_node("generation-executor", generation_executor_node)
    graph.add_node("qa-judge", qa_judge_node)
    graph.add_node("repair-planner", repair_planner_node)
    graph.add_node("repair-approval", repair_approval_node)
    graph.add_node("repair-executor", repair_execution_node)
    graph.add_node("post-training", post_training_node)
    graph.add_node("finalizer", finalizer_node)

    graph.add_edge(START, "brief-interpreter")
    graph.add_edge("brief-interpreter", "storyboard-planner")
    graph.add_edge("storyboard-planner", "storyboard-approval")
    graph.add_edge("storyboard-approval", "shot-designer")
    graph.add_edge("shot-designer", "generation-executor")
    graph.add_edge("generation-executor", "qa-judge")
    graph.add_edge("qa-judge", "repair-planner")
    graph.add_conditional_edges(
        "repair-planner",
        route_after_repairs,
        {
            "repair-approval": "repair-approval",
            "post-training": "post-training",
        },
    )
    graph.add_edge("repair-approval", "repair-executor")
    graph.add_edge("repair-executor", "post-training")
    graph.add_edge("post-training", "finalizer")
    graph.add_edge("finalizer", END)

    return graph.compile(checkpointer=MemorySaver())


def describe_graph() -> str:
    return """digraph NVex {
  rankdir=LR;
  node [shape=box, style=rounded];
  brief -> storyboard -> storyboard_approval -> shot_designer -> generate -> qa -> repair;
  repair -> repair_approval [label="issues"];
  repair -> post_training [label="clean"];
  repair_approval -> repair_execute -> post_training -> finalizer;
}
"""
