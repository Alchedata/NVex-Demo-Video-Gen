from __future__ import annotations

from pathlib import Path

import streamlit as st

from nvex.config import get_settings
from nvex.graph import describe_graph
from nvex.mode_registry import ModeRegistry
from nvex.models import NVexState, ReferenceAsset
from nvex.planners import build_repair_plan, design_shot_prompts, interpret_brief, plan_storyboard
from nvex.post_training import cluster_failures, generate_targeted_data
from nvex.providers.gemini_qa import GeminiQAClient
from nvex.providers.veo import VeoVideoClient

st.set_page_config(page_title="NVex Demo Video Gen", layout="wide")

settings = get_settings()
mode_registry = ModeRegistry(Path(settings.storage_root) / "mode_registry.json")
video_client = VeoVideoClient(settings)
qa_client = GeminiQAClient(settings)

if "state" not in st.session_state:
    st.session_state.state = NVexState()

state: NVexState = st.session_state.state


def parse_reference_uris(raw_value: str) -> list[ReferenceAsset]:
    assets: list[ReferenceAsset] = []
    for index, line in enumerate(raw_value.splitlines(), start=1):
        uri = line.strip()
        if not uri:
            continue
        assets.append(ReferenceAsset(name=f"reference-{index}", uri=uri, tags=["uploaded"]))
    return assets


def run_pipeline() -> None:
    state.normalized_brief = interpret_brief(state.user_brief, state.references)
    state.storyboard = plan_storyboard(state.normalized_brief)
    state.shot_plan, state.generation_strategy = design_shot_prompts(
        state.storyboard,
        state.references,
    )
    state.candidate_outputs = [video_client.generate_video(prompt) for prompt in state.shot_plan]
    prompts_by_shot = {prompt.shot_id: prompt for prompt in state.shot_plan}
    state.qa_results = [
        qa_client.evaluate_clip(clip, prompts_by_shot[clip.shot_id])
        for clip in state.candidate_outputs
    ]
    state.repair_plan = build_repair_plan(state.qa_results, state.shot_plan)
    state.failure_clusters = cluster_failures(state.qa_results)
    state.training_job_status = "prepared" if state.failure_clusters else "skipped"
    if state.failure_clusters:
        candidate = mode_registry.register_candidate(
            mode_name="nvex-demo-mode",
            source_clusters=[cluster.label for cluster in state.failure_clusters],
        )
        state.mode_candidate = f"{candidate.mode_name}:{candidate.version}"
    state.final_output = state.candidate_outputs
    if state.qa_results:
        average_score = sum(item.score for item in state.qa_results) / len(state.qa_results)
        state.mode_eval_results = {"average_score": round(average_score, 2)}
    state.iteration_log = []
    state.log("ui", "Ran mock orchestration pipeline from brief to post-training artifacts.")


with st.sidebar:
    st.title("NVex Control")
    use_mocks_label = "enabled" if settings.use_mocks else "disabled"
    st.caption(f"Mock providers: {use_mocks_label}")
    st.caption(f"Storage root: {settings.storage_root}")

st.title("NVex Demo Video Generation MVP")
st.caption(
    "Demo-first orchestration for short-form AI video generation, QA, and post-training loops."
)

left, right = st.columns([1.1, 0.9], gap="large")

with left:
    state.user_brief = st.text_area(
        "Brief input",
        value=(
            state.user_brief
            or "Create a 15 second luxury skincare launch reel with glossy lighting, "
            "tactile closeups, and a confident final hero frame."
        ),
        height=180,
    )
    raw_reference_uris = st.text_area(
        "Reference upload panel",
        value="\n".join(asset.uri for asset in state.references),
        placeholder="Paste one image URI per line",
        height=100,
    )
    state.references = parse_reference_uris(raw_reference_uris)

    button_col_a, button_col_b = st.columns(2)
    with button_col_a:
        if st.button("Run orchestration", use_container_width=True):
            run_pipeline()
    with button_col_b:
        if st.button("Reset job", use_container_width=True):
            st.session_state.state = NVexState()
            st.rerun()

    st.subheader("Live orchestration graph")
    st.graphviz_chart(describe_graph())

    st.subheader("Storyboard timeline")
    if state.storyboard.shots:
        for shot in state.storyboard.shots:
            st.markdown(
                f"**{shot.shot_id} · {shot.title}**  \n"
                f"{shot.description}  \n"
                f"{shot.start_second}s to {shot.start_second + shot.duration_seconds}s"
            )
    else:
        st.info("Run the orchestration to generate storyboard shots.")

with right:
    st.subheader("Candidate preview pane")
    if state.candidate_outputs:
        tabs = st.tabs([clip.shot_id for clip in state.candidate_outputs])
        for tab, clip in zip(tabs, state.candidate_outputs, strict=False):
            with tab:
                st.write(f"Workflow: {clip.workflow}")
                st.write(f"URI: {clip.uri}")
                st.write(f"Notes: {clip.notes}")
                matching_result = next(
                    (result for result in state.qa_results if result.shot_id == clip.shot_id), None
                )
                if matching_result:
                    st.metric("QA score", matching_result.score)
    else:
        st.info("Candidate clips will appear here.")

    st.subheader("QA findings panel")
    if state.qa_results:
        for result in state.qa_results:
            with st.expander(f"{result.shot_id} · score {result.score}"):
                st.write(result.summary)
                for finding in result.findings:
                    st.write(
                        f"{finding.category} at {finding.timestamp_seconds}s "
                        f"[{finding.severity}] - {finding.description}"
                    )
    else:
        st.info("QA findings will appear after generation.")

st.subheader("Approval drawer")
approval_col_a, approval_col_b = st.columns(2)
with approval_col_a:
    with st.expander("Storyboard approval", expanded=True):
        storyboard_feedback = st.text_input("Storyboard edits", key="storyboard_feedback")
        if st.button("Approve storyboard"):
            if storyboard_feedback:
                state.human_feedback.append(f"Storyboard: {storyboard_feedback}")
            st.success("Storyboard approval captured.")
with approval_col_b:
    with st.expander("Repair approval", expanded=True):
        repair_feedback = st.text_input("Repair edits", key="repair_feedback")
        if st.button("Approve repairs"):
            if repair_feedback:
                state.human_feedback.append(f"Repair: {repair_feedback}")
            st.success("Repair approval captured.")

metrics_left, metrics_mid, metrics_right = st.columns(3)
metrics_left.metric("Shots planned", len(state.storyboard.shots))
metrics_mid.metric("Failure clusters", len(state.failure_clusters))
metrics_right.metric(
    "Average QA score",
    state.mode_eval_results.get("average_score", 0.0),
)

st.subheader("Metrics / mode lineage panel")
if state.mode_candidate:
    st.write(f"Candidate mode: {state.mode_candidate}")
existing_modes = mode_registry.list_modes()
if existing_modes:
    for mode in existing_modes[-5:]:
        source_clusters = ", ".join(mode.source_clusters) or "baseline"
        st.write(f"{mode.mode_name}:{mode.version} [{mode.status}] from {source_clusters}")

st.subheader("Synthetic data targets")
for example in generate_targeted_data(state.failure_clusters)[:5]:
    st.write(f"{example.cluster_label}: {example.prompt}")

st.subheader("Final output")
if state.final_output:
    for clip in state.final_output:
        st.write(f"{clip.shot_id} -> {clip.uri}")
else:
    st.info("The final assembled result will appear here after orchestration.")
