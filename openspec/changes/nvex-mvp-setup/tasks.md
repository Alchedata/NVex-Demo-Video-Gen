## 1. Project Scaffolding and Environment

- [x] 1.1 Initialize basic project structure and install core dependencies (LangGraph, LangChain, Streamlit)
- [x] 1.2 Configure Vertex AI / Google AI for Developers credentials and environment variables
- [x] 1.3 Setup LangSmith for tracing and observability

## 2. Orchestration State and Core Logic

- [x] 2.1 Define the `NVexState` Pydantic model for LangGraph persistence
- [x] 2.2 Implement the `Brief Interpreter` node to extract `NormalizedBrief`
- [x] 2.3 Implement the `Storyboard Planner` node to generate 2-4 shot sequences
- [x] 2.4 Implement the `Shot Designer` node for structured Veo prompt generation

## 3. Video Generation Integration (Veo 3.1)

- [x] 3.1 Implement the `Generation Router` to choose between T2V and R2V workflows
- [x] 3.2 Add the Vertex AI `generateVideo` client with async polling support
- [x] 3.3 Create a reference management layer for passing images to Veo 3.1

## 4. Automated QA and Repair Loop

- [x] 4.1 Implement the `QA Judge` using Gemini 1.5 Pro to generate finding JSONs
- [x] 4.2 Define specific QA rubrics for adherence and visual consistency
- [x] 4.3 Implement `Repair Planner` logic to generate prompt deltas for low-score shots
- [x] 4.4 Add LangGraph interrupt points for storyboard and repair approval

## 5. Post-Training Feedback Loop

- [x] 5.1 Implement the `Failure Clusterer` to group QA traces into defect classes
- [x] 5.2 Add data target generation to produce synthetic training prompts for clusters
- [x] 5.3 Develop a basic registry for tracking modes and candidate data versions

## 6. UI and Demo Presentation

- [x] 6.1 Build the Streamlit dashboard for brief input and live graph visualization
- [x] 6.2 Implement shot-level preview panes and final video assembly display
- [x] 6.3 Add approval/edit drawers for human-in-the-loop interactions
