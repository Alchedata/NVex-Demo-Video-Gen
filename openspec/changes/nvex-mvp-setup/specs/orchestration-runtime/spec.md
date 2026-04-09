## ADDED Requirements

### Requirement: State Management via LangGraph
The system SHALL maintain a single, versioned state object (`NVexState`) that persists across all graph transitions, allowing for pause/resume cycles.

#### Scenario: Resume after approval
- **WHEN** the system is interrupted for human approval at a specific node
- **THEN** it SHALL resume execution from that exact node with the previous state preserved upon user command

### Requirement: Brief Interpretation
The system SHALL extract a structured `NormalizedBrief` from a raw user prompt, including target style and duration.

#### Scenario: Successful brief extraction
- **WHEN** user provides a natural language brief
- **THEN** the system SHALL output a JSON object matching the `NormalizedBrief` schema

### Requirement: Storyboard Planning
The system SHALL generate a `Storyboard` consisting of 2–4 discrete shots based on the normalized brief.

#### Scenario: Generate storyboard
- **WHEN** a normalized brief is provided
- **THEN** the system SHALL create a sequence of shot objects with descriptions and timing
