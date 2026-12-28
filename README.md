# NVex Demo Video Gen

Demo-first NVex MVP for short-form AI video generation orchestration, automated QA, repair loops, and post-training mode lineage.

## What This Includes

- LangGraph runtime with storyboard and repair approval interrupts
- Typed orchestration state via `NVexState`
- Mock Veo and Gemini provider adapters for local development
- Streamlit demo UI for brief intake, graph visualization, QA findings, and mode lineage
- Failure clustering and synthetic data target generation for post-training workflows

## Workflow Figures

### Figure 1. End-to-End Demo Flow

This is the user-visible journey from brief submission to candidate mode creation.

```mermaid
flowchart LR
	A[User Brief] --> B[Brief Interpreter]
	B --> C[Storyboard Planner]
	C --> D[Storyboard Approval]
	D --> E[Shot Designer]
	E --> F[Generation Router]
	F --> G[Veo Generation]
	G --> H[Gemini QA Judge]
	H --> I{Score >= 7?}
	I -- Yes --> J[Final Output]
	I -- No --> K[Repair Planner]
	K --> L[Repair Approval]
	L --> M[Regenerate Clip]
	M --> N[Failure Clustering]
	J --> N
	N --> O[Synthetic Data Targets]
	O --> P[Candidate Mode Registry]
```

### Figure 2. Runtime Orchestration Graph

This mirrors the LangGraph runtime in the codebase, including both approval interrupts.

```mermaid
flowchart LR
	START([START]) --> BI[brief-interpreter]
	BI --> SP[storyboard-planner]
	SP --> SA{{storyboard-approval interrupt}}
	SA --> SD[shot-designer]
	SD --> GE[generation-executor]
	GE --> QA[qa-judge]
	QA --> RP[repair-planner]
	RP -->|repairs needed| RA{{repair-approval interrupt}}
	RP -->|clean pass| PT[post-training]
	RA --> RE[repair-executor]
	RE --> PT
	PT --> FZ[finalizer]
	FZ --> END([END])
```

### Figure 3. Post-Training Flywheel

This is the compounding loop that turns runtime failures into the next candidate mode.

```mermaid
flowchart LR
	A[QA Findings] --> B[Failure Clusters]
	B --> C[Targeted Prompt Generation]
	C --> D[Training Examples]
	D --> E[Candidate Mode]
	E --> F[Mode Evaluation]
	F --> G{Promote?}
	G -- Yes --> H[Active Mode]
	G -- No --> I[Keep as Candidate]
	H --> J[Next Job Run]
	I --> J
	J --> A
```

## Project Layout

- `app.py`: Streamlit application entrypoint
- `nvex/models.py`: Pydantic state and domain models
- `nvex/graph.py`: LangGraph workflow and interrupt nodes
- `nvex/planners.py`: Brief interpretation, storyboard planning, shot prompt design, and repair planning
- `nvex/providers/`: Mock Veo and Gemini clients
- `nvex/post_training.py`: Failure clustering and targeted data generation
- `openspec/changes/nvex-mvp-setup/`: Change proposal, design, specs, and task list

## Environment

Copy `.env.example` to `.env.local` and fill in credentials if you want to switch off mock mode.

Important variables:

- `NVEX_USE_MOCKS=true`: keeps the app fully local and deterministic
- `GOOGLE_CLOUD_PROJECT`: enables provider-backed mode when combined with `NVEX_USE_MOCKS=false`
- `GOOGLE_APPLICATION_CREDENTIALS`: path to Google credentials for Vertex AI / Gemini access
- `LANGSMITH_TRACING=true`: enables LangSmith tracing when keys are provided
- `LANGSMITH_API_KEY`: LangSmith API key

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Run

```bash
streamlit run app.py
```

The default experience runs entirely in mock mode. Enter a brief, optionally add one reference URI per line, then run orchestration to produce:

- storyboard shots
- workflow-selected candidate clips
- QA findings and repair plans
- failure clusters and synthetic data targets
- candidate mode registry entries

## Validation

```bash
ruff check .
python -c "from nvex.graph import build_graph; build_graph()"
```

## License

Licensed under the [Apache License 2.0](LICENSE). The OpenSpec skill files in `.codex/skills/` come from the OpenSpec project and are marked MIT in their own headers.
