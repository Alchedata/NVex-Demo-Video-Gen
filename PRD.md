# Document 1 — Product Requirements Document (PRD)

## Nvex — Agent-in-the-Loop Orchestration & Post-Training Layer for Video Generation

### 1. Document Summary

Nvex is an orchestration and post-training system for AI video generation. It sits above video generation models and turns high-level creative intent into structured execution: brief interpretation, storyboard creation, shot planning, reference management, generation routing, QA, repair, human approval, and mode promotion. Its differentiator is not only that it can orchestrate video creation at runtime, but that it can **learn from failures** through a post-training flywheel that improves prompt planning, evaluation, repair, and launch policies over time. The product should visibly demonstrate both runtime orchestration and compounding improvement across iterations.

---

## 2. Product Vision

Enable teams to create better AI-generated videos by combining:
- **runtime orchestration**, which improves controllability and creative execution for each job, and
- **post-training**, which compounds system quality over time from feedback, critiques, and failure traces.

Nvex should feel like an **AI creative producer + learning system**:
- At runtime, it directs.
- Across iterations, it improves.

---

## 3. Problem Statement

AI video generation today is powerful but unreliable for production use. Users face four recurring issues:

1. **Creative briefs are underspecified.**
   Users give vague instructions, while high-quality generation often requires structured prompts with clear subject, action, camera, context, style, and temporal cues. Official Veo guidance explicitly recommends breaking prompts into these components for better control.

2. **Consistency is fragile.**
   Product appearance, character identity, pacing, tone, and style often drift across shots. Reference-guided generation helps, and Veo 3.1 explicitly supports up to three reference images to preserve a single person, character, or product across outputs.

3. **Quality assurance is mostly manual.**
   Teams spend too much time reviewing outputs, identifying defects, and deciding what to regenerate. Gemini video understanding enables automated critique over audio and visual streams at specific timestamps, making systematic QA feasible.

4. **Systems do not improve from repeated failures.**
   Even when teams learn what works, that knowledge remains buried in prompts and operator intuition. There is no flywheel that turns failures into targeted data, improved policies, and better future outputs.

Nvex solves this by making orchestration explicit and post-training systematic.

---

## 4. Competitive Differentiation

| Competitor | What they do | What Nvex adds |
|---|---|---|
| Runway, Pika, Kling | Generation-focused tools; manual iteration | Structured orchestration, automated QA, repair loop |
| Sora, Veo direct | Raw API access; prompt engineering by user | Planning layer, reference management, shot design |
| Custom LangGraph pipelines | Runtime graph only | Post-training flywheel, mode registry, compounding improvement |
| Fine-tuning services | Training only | End-to-end: generation + evaluation + targeted training |

The core moat is not generation quality — it is the **failure-to-improvement flywheel**. Competitors help users make one better video. Nvex helps systems make better videos over time.

---

## 5. Product Goals

### Primary Goal
Demonstrate that Nvex can orchestrate a video-generation workflow end-to-end and measurably improve performance through post-training.

### Secondary Goals
- Reduce time from brief to acceptable cut
- Reduce number of manual interventions required
- Improve prompt adherence and subject consistency
- Make failure diagnosis and repair legible to users
- Launch "new modes" that embody learned improvements

### Non-Goals for MVP
- Full general-purpose video editor
- Full training of proprietary frontier video models
- Long-form film production
- Multi-user collaboration suite
- Audio mastering / advanced compositing pipeline

---

## 6. Target Users

### Primary Users
- Creative technologists
- AI product teams building video workflows
- Marketing teams generating short-form ads or teasers
- Founders/investors evaluating Nvex's differentiation

### Secondary Users
- Internal ML/ops teams tuning generation quality
- Agencies producing repeatable branded creative
- Enterprise innovation teams exploring AI media pipelines

---

## 7. Core Use Case

A user provides a short creative brief such as:

> "Create a 9:16 premium launch teaser for a futuristic folding e-bike with sleek metallic finish and night-city ambiance."

Nvex should:
1. interpret the brief
2. create a storyboard and shot plan
3. determine whether references are needed
4. choose generation workflow(s)
5. generate candidate outputs
6. evaluate outputs for defects
7. ask for human approval at key points
8. repair weak shots
9. trigger post-training updates based on failure clusters
10. promote an improved mode
11. rerun the brief with better results

---

## 8. Product Principles

### 8.1 Orchestration is the visible value
Nvex should never feel like a thin wrapper over a single model call. It must show reasoning through planning, routing, QA, and repair.

### 8.2 Post-training is the compounding moat
The system should improve because it learns from failures, not just because prompts are hand-edited.

### 8.3 Human-in-the-loop is a feature, not a fallback
Users should be able to intervene in a deliberate way at critical decisions.

### 8.4 Mode promotion should be productized
A new learned mode is not a hidden artifact. It is a visible event: candidate → evaluated → approved → active.

### 8.5 Model-agnostic execution
Nvex should be able to orchestrate multiple generation backends over time.

---

## 9. Product Scope

### 9.1 MVP Domain
Short-form commercial video:
- product teaser
- launch promo
- app/product reveal
- social ad asset

### Preferred initial format
**9:16 short-form product teaser**

Why:
- simple runtime constraint
- highly legible visual outcomes
- directly relevant to marketing use cases
- compatible with portrait workflows supported by frontier video systems

---

## 10. User Experience Overview

### Step 1 — Intake
User enters:
- brief
- target aspect ratio
- optional reference images
- optional brand/style constraints

### Step 2 — Plan
Nvex returns:
- objective summary
- storyboard
- shot list
- prompt structure
- recommended workflow type per shot

### Step 3 — Generate
Nvex generates or stages candidate clips.

### Step 4 — Evaluate
Nvex analyzes:
- prompt adherence
- subject consistency
- style match
- pacing and continuity
- key timestamp defects

### Step 5 — Approve or Repair
User can:
- approve storyboard
- approve repair
- reject candidate
- edit target tone or pacing

### Step 6 — Learn
Nvex logs failure clusters, creates corrective data, triggers post-training, and proposes a new candidate mode.

### Step 7 — Promote
Nvex evaluates and promotes improved mode if thresholds are met.

---

## 11. Functional Requirements

### 11.1 Brief Interpretation
The system must:
- parse creative intent
- infer domain and format
- extract subject, style, pacing, audience, aspect ratio, and CTA intent
- normalize vague inputs into structured production goals

### 11.2 Storyboard Generation
The system must:
- convert brief into 2–4 shots for MVP
- describe narrative beat of each shot
- assign duration ranges
- produce human-readable rationale

### 11.3 Shot Planning
The system must:
- generate structured prompts per shot
- include camera direction, subject, action, context, style, and optional negative constraints
- support timestamped sequencing for multi-shot output where appropriate

Prompt structure follows Veo guidance: subject, action, scene/context, camera angles, camera movement, lens effects, style, temporal elements, audio, and negative prompts.

### 11.4 Reference Management
The system must:
- ingest optional reference images
- map reference assets to relevant shots
- enforce subject-consistency policy
- recommend reference usage when object/character consistency matters

### 11.5 Generation Routing
The system must choose among workflows such as:
- text-to-video
- reference-to-video
- first/last-frame generation
- video extension
- keyframe-assisted generation

### 11.6 Video QA / Evaluation
The system must evaluate generated outputs on:
- prompt adherence
- subject consistency
- continuity across shots
- visual quality
- motion coherence
- timestamp-specific issues
- optional audio/visual alignment

Automated critique grounds evaluation in video-understanding capabilities that can describe, extract information from, and answer questions about video content at specific timestamps.

### 11.7 Repair Recommendation
The system must:
- detect likely failure cluster
- recommend regeneration strategy
- specify prompt changes
- specify whether references or different workflows are required

### 11.8 Human Approval
The system must support two approval checkpoints in MVP:
- storyboard/repair approval
- candidate mode promotion approval

### 11.9 Post-Training Flywheel
The system must:
- log failures
- cluster failures
- create targeted corrective data
- track annotations/preferences
- launch training/evaluation jobs for planner, judge, or repair policies
- store candidate modes and promote approved ones

### 11.10 Mode Registry
The system must:
- version active mode and candidate modes
- store lineage and evaluation results
- support rollback to prior active mode

---

## 12. API & Vendor Dependencies

Nvex depends on the following external systems. Any change in vendor availability or pricing directly affects product viability.

### Video Generation
- **Veo 3.1** via Vertex AI or Google AI for Developers API
  - Supports: text-to-video, reference-image guidance (up to 3 images), first/last-frame, video extension, 9:16 aspect ratio
  - Dependency risk: availability, rate limits, generation latency

### Video Understanding / Critique
- **Gemini Video Understanding API** (Gemini 1.5 Pro or equivalent)
  - Supports: timestamp-level Q&A, audio+visual analysis, defect description
  - Used for: QA judge, repair recommendation

### Planner / Judge / Repair LLM
- Primary candidate: Claude (Anthropic) or GPT-4o
- Used for: brief interpretation, storyboard generation, shot planning, repair instruction generation
- Must support structured output (JSON schema or tool calls)

### Storage
- Object storage (GCS, S3, or equivalent) for media assets
- Relational DB (Postgres) for metadata, lineage, mode registry

### Training Infrastructure
- Hugging Face PEFT / LoRA for planner, judge, repair fine-tuning
- Unsloth QLoRA for efficient experiments on commodity hardware
- Compute: GPU instances (A100 or equivalent) for fine-tuning jobs

---

## 13. Data Requirements

### 13.1 Data Types
- brief → storyboard pairs
- storyboard → shot plan pairs
- shot prompt → output clip metadata
- output clip → critique pairs
- critique → repair instruction pairs
- human preference pairs
- approval/rejection records
- timestamped defect annotations
- mode evaluation records

### 13.2 Training Targets
- planner policy
- judge/rubric model
- repair policy
- routing policy
- optional LoRA adapters for open components

LoRA reduces the number of trainable parameters, making iterative adaptation practical. Unsloth QLoRA is an accessible and efficient starting point for fine-tuning supporting components.

---

## 14. Security & Data Handling

### 14.1 User Content
- Creative briefs may contain confidential product strategy; store only what is needed for the active job
- Reference images may contain brand-sensitive assets or identifiable individuals; do not persist beyond the job lifecycle without explicit retention policy

### 14.2 API Key Management
- Video generation and LLM API keys must not be stored in user-accessible config or logged in traces
- Use environment secrets management (e.g., GCP Secret Manager, AWS Secrets Manager)

### 14.3 Generated Clip Ownership
- Clarify with legal: who owns the generated output? User, Nvex, or vendor?
- Apply appropriate access control on clip storage

### 14.4 Data Retention
- Define retention windows for: briefs, storyboards, clips, QA traces, training datasets
- Allow user-initiated deletion for any job and its associated artifacts

### 14.5 Training Data Consent
- Do not use a user's job artifacts as training data without consent
- Preference and annotation data collected for the flywheel must have clear provenance and attribution

---

## 15. Success Metrics

### Product Metrics
- Time to first acceptable cut
- Acceptable Cut Rate
- Human edits per job
- Repair cycles per approved output
- Prompt adherence score
- Subject consistency score

### Post-Training Metrics
- First-pass accept rate uplift
- Failure-cluster recurrence reduction
- Preference win rate of new mode vs old mode
- Time from failure discovery to candidate mode launch

### Demo Metrics
- Visible improvement between mode v0 and v1
- Number of live orchestration steps completed successfully
- Human approval flow successfully demonstrated
- Candidate mode promoted during demo or through staged artifact

### Suggested North-Star Metric
**Acceptable Cut Rate within One Repair Cycle**

---

## 16. MVP Success Criteria

The MVP succeeds if it can show:
1. a user brief turning into a storyboard and shot plan
2. at least one generated or surfaced candidate video clip
3. automated QA identifying concrete defects
4. a repair recommendation
5. a human approval checkpoint
6. a visible post-training/mode-promotion story
7. an improved rerun using a promoted mode

---

## 17. Risks

### Risk: Video quality variance
Mitigation: use constrained domains, reference images, cached fallback outputs, and visible QA.

### Risk: Post-training feels fake
Mitigation: show explicit lineage from failure cluster to targeted data to candidate mode to promotion.

### Risk: Orchestration is hard to understand
Mitigation: visualize state transitions and present concise rationale at each step.

### Risk: Runtime is too slow
Mitigation: keep orchestration live while staging heavier generation/training artifacts.

### Risk: Vendor API unavailability
Mitigation: maintain cached golden outputs for all demo scenarios; design generation layer as a swappable backend.

### Risk: Product looks like a workflow shell
Mitigation: emphasize learning loops, evaluation logic, and mode promotion.

---

## 18. Open Questions

- What evaluation rubric best predicts human approval? (Rubric structure is defined in the implementation plan; calibration against human judgments is still needed.)
- How many shots should the MVP support without harming reliability? (Current assumption: 2–4 shots; to be validated in Phase 1.)
- Should "mode" be customer-facing language or internal language in the demo? (Recommendation: use it externally; it is the most legible framing for the post-training story.)
- How much of the final reel should be truly live vs staged? (Decision: keep planning and QA live; stage heavy multi-shot generation as needed.)

---

## Appendix A — Reference Visuals

Official source assets for deck and UI inspiration:

- **Veo prompt-structure visual** — illustrates the recommended structured prompt components
- **Veo depth-of-field / cinematic example** — shows cinematic output achievable with Veo 3.1
- **Veo reference-image example** — demonstrates multi-reference subject consistency
- **Veo interpolation / first-last-frame GIF** — shows first/last-frame workflow output

Sources: [Google Cloud Blog — Veo 3.1 Prompting Guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1) · [Google AI for Developers — Video Generation](https://ai.google.dev/gemini-api/docs/video) · [Google AI for Developers — Video Understanding](https://ai.google.dev/gemini-api/docs/video-understanding)
