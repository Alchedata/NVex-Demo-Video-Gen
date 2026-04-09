## Why

Standardize the initial MVP implementation of the NVex video generation system to ensure demo reliability, clear product narrative, and traceable learning loops. This change establishes the core orchestration logic, QA feedback cycles, and post-training data loops required for a high-quality short-form AI video generation demo.

## What Changes

- **Core Orchestration**: Implement a LangGraph-based state machine for video generation workflows.
- **Veo 3.1 Integration**: Add structured prompt generation and async execution for Vertex AI/Google AI Veo 3.1.
- **Gemini QA Judge**: Integrate Gemini 1.5 Pro for automated video critique and scoring.
- **Repair Feedback Loop**: Implement automated repair planning based on QA findings.
- **Post-Training Loop**: Set up failure clustering and training data targeting for model improvement.
- **Human-in-the-Loop**: Add interrupt points for storyboard and repair approvals.
- **State Persistence**: Enable checkpointing for all graph transitions via LangGraph persistence.

## Capabilities

### New Capabilities
- `orchestration-runtime`: LangGraph-based state machine for processing briefs into final video reels, including storyboard planning and shot design.
- `video-generation-veo`: Integration with Veo 3.1 for text-to-video, reference-to-video, and frame-based generation.
- `automated-qa-judge`: Gemini-powered video understanding system for critiquing generated clips against the brief and shot plan.
- `repair-orchestration`: Logic for generating repair plans (prompt deltas/workflow changes) based on QA defects.
- `post-training-loop`: Components for clustering failures, targeting data generation, and triggering training jobs.

### Modified Capabilities
- (None)

## Impact

- **New Backend Services**: LangGraph state management, Veo 3.1 API clients, Gemini QA clients.
- **Infrastructure**: Vertex AI / Google AI for Developers, LangSmith for observability.
- **Data Model**: Schema for briefs, storyboards, shot plans, and QA traces.
