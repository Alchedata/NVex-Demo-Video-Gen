## Nvex Video Generation + Post-Training MVP
## Implementation Plan

### 1. Implementation Objective

Build a polished MVP that demonstrates:
- live orchestration for short-form AI video generation
- automated QA and repair
- failure clustering and targeted data generation
- visible post-training outputs through candidate mode promotion
- rerun improvement from v0 to v1

The implementation should prioritize **demo reliability**, **clear product narrative**, and **traceable learning loops** over raw model novelty.

---

## 2. Delivery Strategy

The build should follow a **demo-first architecture**:

### Keep live
- brief parsing
- storyboard generation
- shot planning
- orchestration graph transitions
- QA explanations
- approval checkpoints
- candidate mode selection/promotion
- at least one generation or regeneration step

### Stage/cache where needed
- heavy multi-shot final reels
- expensive post-training jobs
- prebuilt candidate modes
- fallback clips for known demo scenarios

This protects runtime while preserving product truth.

---

## 3. System Architecture

### 3.1 Logical Architecture

#### UI Layer
- brief input panel
- reference upload panel
- live orchestration graph
- storyboard timeline
- candidate preview pane
- QA findings panel
- approval drawer
- metrics / mode lineage panel

#### Control Plane
- graph supervisor
- brief interpreter
- storyboard planner
- shot designer
- reference manager
- generation router
- QA judge
- repair planner
- failure clusterer
- data targeter
- training trigger
- launch controller

#### Data Plane
- prompt/version store
- storyboard store
- shot plan store
- clip metadata registry
- QA trace store
- failure cluster store
- training dataset registry
- mode registry
- evaluation history

#### Execution Plane
- video generation backends
- image/keyframe generation backend
- optional audio backend later
- video understanding / critique backend
- post-training workers

---

## 4. Recommended MVP Technical Stack

### Front End
- Streamlit shell for rapid iteration **or**
- React/Next for higher polish

If Streamlit is used, animation should live in a custom component, since Streamlit supports integrating arbitrary web technologies for custom visualizations.

### Orchestration
- LangGraph for state machine and human-in-the-loop interrupt/resume flow
- LangSmith for trace observability and debugging

Interrupt-based approval flows are explicitly supported in LangGraph through persisted pause/resume semantics.

### Data / Storage
- Postgres for metadata, lineage, mode registry
- GCS or S3 for media assets (clips, references, training datasets)
- Versioned registry for modes and datasets

### Model / Training Layer
- Planner / judge / repair components: Claude or GPT-4o with structured output
- PEFT/LoRA for rapid fine-tuning adaptation
- Unsloth QLoRA for efficient fine-tuning experiments on commodity GPU

### Media Capabilities
- Veo 3.1 via Vertex AI or Google AI for Developers API (primary generation backend)
- Gemini Video Understanding API for QA critique
- Optional: image generator for keyframe scaffolding (Imagen or equivalent)

---

## 5. API Integration Details

### 5.1 Veo 3.1 — Video Generation

**Endpoint:** Vertex AI `generateVideo` or Google AI for Developers Veo API

**Supported workflows (all must be abstracted behind a routing interface):**
- `text-to-video` — primary path; requires structured prompt
- `reference-to-video` — requires 1–3 reference images; preserves subject identity
- `first-last-frame` — requires start and end frame images; controls arc
- `video-extension` — extends an existing clip

**Key parameters:**
- `aspectRatio`: `9:16` for MVP portrait format
- `durationSeconds`: target clip length per shot
- `referenceImages`: array of reference image URIs (max 3)

**Auth:** Service account key or Application Default Credentials; never expose in client

**Rate limits:** Respect per-minute generation quotas; implement retry with exponential backoff and fallback to cached clip

**Latency expectation:** 30–90 seconds per clip; all generation calls must be async with polling or webhook

### 5.2 Gemini Video Understanding — QA Critique

**Model:** `gemini-1.5-pro` or equivalent with video input support

**Inputs:** GCS URI of generated clip + structured QA prompt

**Outputs:** JSON with per-criterion scores, timestamped defect descriptions, overall assessment

**Prompt design:** Include the original brief, shot-level intent, and a rubric schema. Request output in structured JSON format using function calling or response schema.

**Latency expectation:** 10–30 seconds per clip depending on duration; run asynchronously after generation completes

### 5.3 LLM — Planning, Repair, Clustering

**Model options:** Claude (claude-3-7-sonnet or claude-opus-4) or GPT-4o

**Uses:**
- Brief interpretation: structured extraction to `NormalizedBrief` schema
- Storyboard generation: produces `Storyboard` with 2–4 shot objects
- Shot prompt design: outputs `ShotPrompt` with all Veo-compatible fields
- Repair planning: produces `RepairPlan` with prompt deltas and workflow change
- Failure clustering: groups QA traces into labeled failure classes

**Pattern:** All planning calls should use tool use / function calling to produce typed JSON; never parse free-form text for structured state updates

---

## 6. State Model

The system should maintain a single orchestration state object containing:

### Core state fields
- `job_id`
- `user_brief`
- `normalized_brief`
- `references`
- `storyboard`
- `shot_plan`
- `generation_strategy`
- `candidate_outputs`
- `qa_results`
- `failure_clusters`
- `repair_plan`
- `human_feedback`
- `mode_active`
- `mode_candidate`
- `training_job_status`
- `mode_eval_results`
- `final_output`
- `iteration_log`

This state should be checkpointed at every node transition so the system can pause for approval and resume without loss. LangGraph's built-in persistence layer (SQLite for dev, Postgres for prod) should handle checkpointing.

---

## 7. Node-Level Graph Design

### 7.1 Runtime Graph

#### Node 1 — Brief Interpreter
Input:
- raw user brief
- optional references

Output:
- normalized brief schema

#### Node 2 — Storyboard Planner
Input:
- normalized brief

Output:
- storyboard with 2–4 shots

#### Node 3 — Shot Designer
Input:
- storyboard

Output:
- structured shot prompts
- recommended workflow per shot

Prompt generation incorporates the structured elements from Veo guidance: subject, action, context, camera, style, temporal elements, and negative prompting.

#### Node 4 — Reference Manager
Input:
- references
- shot plan

Output:
- reference assignments
- consistency policy recommendations

#### Node 5 — Generation Router
Input:
- shot plan
- reference assignments

Output:
- backend/workflow choice per shot:
  - text-to-video
  - reference-to-video
  - first/last-frame
  - extension

#### Node 6 — Generation Executor
Input:
- shot prompt + workflow

Output:
- candidate clip(s)

#### Node 7 — QA Judge
Input:
- clip(s)
- original brief
- shot prompt

Output:
- adherence/consistency/continuity findings
- scores
- timestamped issues

#### Node 8 — Repair Planner
Input:
- QA findings

Output:
- regeneration plan
- prompt deltas
- workflow changes
- recommendation for human approval

#### Node 9 — Human Approval Interrupt
Possible actions:
- approve storyboard
- approve repair
- reject shot
- edit tone/pacing
- continue without change

#### Node 10 — Finalizer
Input:
- approved clips

Output:
- final cut / assembled result
- job report

---

### 7.2 Post-Training Graph

#### Node A — Failure Clusterer
Input:
- QA traces across jobs

Output:
- grouped failure classes such as:
  - subject drift
  - pacing mismatch
  - style mismatch
  - weak premium aesthetic
  - continuity break

#### Node B — Data Targeter
Input:
- failure cluster

Output:
- targeted examples to generate or mine
- annotation tasks
- preference collection plan

#### Node C — Data Builder
Input:
- target spec

Output:
- planner training pairs
- critique pairs
- repair instruction pairs
- preference sets

#### Node D — Trainer
Input:
- dataset slice
- selected component target

Output:
- candidate planner/judge/repair mode

#### Node E — Evaluator
Input:
- candidate mode vs active mode

Output:
- win/loss metrics
- failure-cluster recurrence delta
- first-pass accept delta

#### Node F — Launch Controller
Input:
- mode eval results
- approval

Output:
- promote candidate
- keep as inactive
- rollback if needed

---

## 8. Component Post-Training Priorities

The implementation should not attempt to train everything at once.

### Priority 1 — Repair policy
Why:
- easiest to demonstrate
- directly linked to visible improvement
- can learn from critique → fix pairs quickly

### Priority 2 — Shot planner
Why:
- controls prompt quality upstream
- improves multiple outputs at once
- strongly aligned with structured prompting guidance

### Priority 3 — QA judge
Why:
- critical for automation quality
- requires careful rubric design
- can be improved with preference/annotation data

### Priority 4 — Routing policy
Why:
- useful once enough trace data exists
- chooses when references, extension, or first/last-frame control are needed

---

## 9. Evaluation Design

### 9.1 Runtime QA Rubric
Each clip should be scored on:
- brief adherence
- shot-level adherence
- subject consistency
- style fidelity
- motion/pacing quality
- continuity
- acceptability for intended use

### 9.2 Offline Evaluation Set
Create a held-out set of fixed briefs:
- 20–50 for internal benchmark
- 3–5 for demo goldens

Each brief should have:
- intended tone
- expected structural qualities
- known failure modes
- reference/no-reference variant

### 9.3 Mode Evaluation Criteria
A candidate mode can be promoted if it improves:
- first-pass accept rate
- acceptable cut rate within one repair
- preference win rate against current mode
- recurrence of targeted failure cluster

---

## 10. Testing Strategy

### 10.1 Unit Tests
- Brief interpreter: given known brief strings, assert normalized schema fields match expectations
- Shot prompt builder: assert all required Veo fields are present and non-empty
- QA rubric parser: assert score extraction from LLM output handles edge cases (missing fields, malformed JSON)
- Failure clusterer: assert known failure patterns are classified into the correct labeled cluster

### 10.2 Integration Tests
- End-to-end graph run with a fixed golden brief against real LLM calls (use small, cheap models in CI)
- Interrupt/resume: pause graph at approval node, simulate approval, assert graph continues from correct state
- Fallback clip path: assert cached clip is served when generation backend returns error

### 10.3 Evaluation Fixtures
- Maintain a set of 3–5 golden briefs with known expected storyboard structure; run comparison on every code change to planning nodes
- Store QA judge outputs for known clips to detect regression in critique logic

### 10.4 Demo Reliability Tests
- Smoke test the full demo flow on golden brief before any release
- Assert all UI events (storyboard approved, defect detected, mode promoted) fire and render correctly

---

## 11. Error Handling & Resilience

### 11.1 Video Generation Failures
- Implement retry with exponential backoff (max 3 attempts, 2× delay starting at 5s)
- On final failure: serve cached fallback clip for the affected shot; log failure as a QA finding
- Do not surface raw API errors to the user; translate to human-readable generation status

### 11.2 QA Judge Failures
- If Gemini API call fails, degrade gracefully: return a partial QA result with a `critique_unavailable` flag
- Allow the human approval node to proceed with a warning; do not block the entire job

### 11.3 LLM Planning Failures
- If brief interpreter or shot designer returns malformed JSON: retry once with an explicit correction prompt
- On second failure: surface the raw output to the user with an "unable to parse plan" message and allow manual override

### 11.4 State Persistence Failures
- Checkpoint state before every node transition
- On checkpoint write failure: log error and continue in-memory; alert operator
- On graph resume failure: provide a job recovery endpoint that re-hydrates state from last checkpoint

### 11.5 Training Job Failures
- Training jobs should run outside the critical path (async, queued)
- Failed training jobs should be logged with full stderr; candidate mode should not be promoted from a failed job
- Rollback should always be available from any candidate state to prior active mode

---

## 12. Observability & Monitoring

### 12.1 LangSmith Tracing
- Enable LangSmith tracing on all LangGraph runs in development and staging
- Tag each trace with `job_id`, `mode_active`, and `node_name` for filtering
- Use LangSmith to debug prompt regressions between mode versions

### 12.2 Application Metrics
Emit the following metrics (use OpenTelemetry or equivalent):
- `job.duration_seconds` — total time from brief submission to final output
- `generation.latency_seconds` — per-shot generation latency by backend
- `qa.score` — per-criterion QA score per clip
- `repair.cycles_per_job` — number of repair loops before approval
- `mode.promotion_count` — candidate modes promoted per day

### 12.3 Structured Logging
- All node transitions should emit a structured log event with: `job_id`, `node`, `status`, `duration_ms`, `mode_active`
- QA judge outputs should be logged in full for audit and training data collection
- Human approval decisions should be logged with timestamp and action taken

### 12.4 Alerting
- Alert if generation backend error rate exceeds 10% over a 5-minute window
- Alert if average job duration exceeds 3× baseline (likely indicates API slowdown)
- Alert if LangGraph checkpoint writes fail

---

## 13. Cost Model

Video generation and LLM inference costs are significant. Estimate before scaling.

### Veo 3.1
- Generation cost is billed per second of generated video
- MVP shots: assume 4 shots × 5 seconds = 20 seconds generated per job
- With repair: assume 1.5× regeneration rate → ~30 seconds billed per job
- Target: keep generation cost under $1–2 per demo job; validate against current Vertex AI pricing

### Gemini Video Understanding
- Billed per input token; video frames are tokenized
- Per-shot QA call: estimate 500–1000 tokens of video context + 500 token prompt → ~$0.01–0.05 per clip

### LLM Planning Calls
- Brief interpreter, storyboard planner, shot designer, repair planner: ~5 LLM calls per job
- Average ~2K tokens per call (input + output) → minimal cost at current Claude/GPT-4o pricing

### Training
- Fine-tuning is the most variable cost; runs should be short (1–2 hours on A100) for MVP experiments
- Estimate 1 training run per failure cluster resolved; budget per sprint accordingly

### Cost Controls
- Cache all generation outputs in object storage; never regenerate what is already stored
- Enforce a per-job generation budget; fail early with user notification if budget would be exceeded
- Use cached golden clips for all non-critical demo paths

---

## 14. Data Schema

### Tables / Entities

#### `jobs`
- id
- user_brief
- domain
- aspect_ratio
- created_at
- active_mode_id

#### `storyboards`
- id
- job_id
- version
- structured_json
- approved_by_user

#### `shots`
- id
- storyboard_id
- order_index
- prompt_text
- workflow_type
- reference_assets

#### `clips`
- id
- shot_id
- file_uri
- generation_backend
- candidate_rank
- qa_score
- approved

#### `qa_results`
- id
- clip_id
- adherence_score
- consistency_score
- continuity_score
- defects_json
- timestamps_json

#### `failure_clusters`
- id
- label
- description
- occurrence_count
- training_priority

#### `training_examples`
- id
- type
- source_job_id
- input_json
- target_json
- cluster_id

#### `modes`
- id
- name
- component_type
- status
- parent_mode_id
- eval_summary
- promoted_at

---

## 15. UI Plan

### 15.1 Main Demo Screen
Top:
- product title
- active mode badge
- candidate mode badge

Left:
- orchestration map
- lit-up nodes for current state

Center:
- storyboard timeline
- current shot prompt
- reference assets
- candidate preview

Right:
- QA findings
- repair proposal
- approval controls
- mode metrics

Bottom:
- iteration history
- active vs candidate comparison
- exported final cut

### 15.2 Key UI Events
- Start demo
- Storyboard approved
- Shot generated
- Defect detected at timestamp
- Repair proposed
- Candidate mode created
- Candidate mode promoted
- Final rerun complete

---

## 16. Demo Narrative Build

The implementation should optimize for one golden narrative:

### Demo Flow
1. User submits brief
2. Nvex plans the video
3. First output contains visible flaw
4. Nvex explains flaw
5. Nvex proposes repair and targeted learning
6. Candidate mode appears
7. Candidate mode reruns brief
8. Output visibly improves

This is the shortest path to making both orchestration and post-training legible.

---

## 17. Delivery Phases

### Phase 0 — Spec Lock
**Duration:** Days 1–4 (before Phase 1 begins)
**Deliverables:**
- final demo narrative
- brief schema
- storyboard schema
- QA rubric
- failure taxonomy
- held-out brief set (3–5 golden briefs)
- API integration prototype (confirm Veo + Gemini calls work end-to-end)

### Phase 1 — Runtime Orchestration Backbone
**Duration:** Week 1–2
**Deliverables:**
- orchestration graph skeleton
- brief parser
- storyboard planner
- shot planner
- state persistence
- basic UI shell

### Phase 2 — Generation + QA
**Duration:** Week 3–4
**Deliverables:**
- generation routing layer
- one live generation path (Veo text-to-video)
- QA judge baseline (Gemini Video Understanding)
- clip registry
- candidate comparison UI

### Phase 3 — Repair Loop
**Duration:** Week 5
**Deliverables:**
- repair planner
- user approval interrupt flow
- regeneration path
- timestamp defect visualization

### Phase 4 — Post-Training Loop
**Duration:** Week 6–7
**Deliverables:**
- failure clustering
- targeted data builder
- trainer pipeline for one component (repair policy first)
- candidate mode registry
- mode evaluation dashboard

### Phase 5 — Promotion + Final Demo UX
**Duration:** Week 8
**Deliverables:**
- active/candidate promotion flow
- polished visualization
- golden demo assets
- fallback replay path
- deployment package

---

## 18. Teaming Assumptions

### Minimum team
- 1 full-stack/product engineer
- 1 ML/orchestration engineer

### Ideal team
- full-stack frontend engineer
- backend/orchestration engineer
- ML engineer
- design support part-time

---

## 19. Reliability / Hardening Checklist

Before demo-readiness:
- deterministic golden briefs locked
- fallback outputs prepared for all demo scenarios
- all approval states tested (approve, reject, edit)
- rollback from candidate to active tested
- clip registry stable
- orchestration graph recoverable from interrupts
- error handling verified for all external API failure modes
- demo can run in under target time even if live generation slows
- cost per demo job confirmed within budget

---

## 20. Key Technical Decisions

### Decision 1 — Do not rely on fully live post-training
Heavy training should be staged; promotion and lineage should be live.

### Decision 2 — Train the intelligence layer first
Planner, judge, and repair models are the fastest path to visible improvement.

### Decision 3 — Treat mode promotion as a first-class UX event
This is how post-training becomes a product feature.

### Decision 4 — Use structured prompts as an internal canonical format
Official guidance for modern video generation strongly favors structured prompt composition; this also makes fine-tuning data more consistent.

### Decision 5 — Expose generation as a swappable backend
Abstract Veo behind a `GenerationBackend` interface so other video models can be integrated without rewiring the orchestration graph.

### Decision 6 — Run all generation and QA calls asynchronously
Synchronous blocking calls would make the UI appear frozen; all long-running API calls must be async with polling or streaming status updates to the UI.

---

## 21. Exit Criteria for MVP

MVP is complete when:
- a user can enter a brief and get a planned storyboard
- at least one clip can be generated or surfaced in the runtime loop
- Nvex can critique and repair a bad output
- failures are logged and clustered
- targeted data can be built for one training target
- one candidate mode can be evaluated and promoted
- the rerun shows a meaningful improvement narrative

---

## Appendix — Media References

Official source assets for internal deck and UI inspiration:

- **Prompt structure graphic:** Recommended structured prompt components from Veo 3.1 guide
- **Cinematic visual example:** Depth-of-field / cinematic output achievable with Veo 3.1
- **Reference-image example:** Multi-reference subject consistency demonstration
- **Interpolation GIF:** First/last-frame workflow output

Sources: [Google Cloud Blog — Veo 3.1 Prompting Guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1) · [Google AI for Developers — Video Generation](https://ai.google.dev/gemini-api/docs/video) · [Google AI for Developers — Video Understanding](https://ai.google.dev/gemini-api/docs/video-understanding) · [Google Cloud Documentation — Video Prompt Guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide)
