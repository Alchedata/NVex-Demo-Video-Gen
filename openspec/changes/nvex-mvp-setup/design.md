## Context

The NVex system is designed for high-quality, short-form AI video generation with a focus on demo reliability and post-training feedback loops. Currently, the project is in the initial setup phase. This design establishes the core architectural patterns for the MVP.

## Goals / Non-Goals

**Goals:**
- Reliable, state-managed orchestration using LangGraph.
- Structured integration with Veo 3.1 and Gemini 1.5 Pro.
- Automated QA and repair planning.
- Failure clustering and post-training data loops.
- Observable execution traces via LangSmith.

**Non-Goals:**
- Production-scale media hosting (using GCS/S3 for MVP scale).
- Full automated model fine-tuning (triggering/dataset prep only).
- Multi-user authentication/session management.
- Real-time video preview during generation (async polling only).

## Decisions

- **Framework: LangGraph**: Chosen for its robust support for state machines, cycles (repair loops), and human-in-the-loop interrupts. LangSmith provides the necessary observability for the "demo-first" narrative.
  - *Alternatives:* Linear DAGs (LangChain Index/Chains) were considered but rejected because they lack easy support for repair loops and complex state transitions.
- **Backend: Vertex AI (Veo 3.1)**: Primary video generation model for high-quality, reference-aware portrait video.
  - *Alternatives:* Runway Gen-3 Alpha was considered, but Veo 3.1's integration with the Google Cloud ecosystem (Vertex AI) simplifies authentication and scaling for this project.
- **QA: Gemini 1.5 Pro**: Used for video understanding due to its native multimodal capabilities and structured output support.
  - *Alternatives:* Frame extraction + Claude 3.5 Sonnet was considered, but Gemini's native video support is more efficient and handles temporal consistency better.
- **Persistence: SQLite/Postgres (Checkpointer)**: LangGraph's checkpointer will be used to ensure that the system can be paused for human approval and resumed without loss of state.
- **Frontend: Streamlit**: Selected for rapid UI development of the orchestration graph and preview panes. Custom components will be used for any complex animations.

## Risks / Trade-offs

- **[Risk] High Generation Latency (30-90s)** → **[Mitigation]** Use async polling and background tasks with clear UI progress indicators. Cache clips for common demo scenarios.
- **[Risk] QA Judge Noise** → **[Mitigation]** Define strict rubrics and use multi-shot prompting or Gemini's structured response schema to ensure consistent JSON outputs.
- **[Risk] State Complexity** → **[Mitigation]** Maintain a single, versioned state object (`NVexState`) and use LangSmith for deep trace debugging.
- **[Risk] GPU Availability for Post-Training** → **[Mitigation]** Offload training to dedicated workers or Cloud GPU instances (Vertex AI Training) rather than running on the orchestration server.
