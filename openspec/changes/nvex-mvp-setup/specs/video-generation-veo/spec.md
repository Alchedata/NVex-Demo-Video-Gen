## ADDED Requirements

### Requirement: Transition Workflow Support
The system SHALL support multiple Veo 3.1 workflows, including `text-to-video`, `reference-to-video`, and `first-last-frame`.

#### Scenario: Reference-based generation
- **WHEN** user provides at least one reference image for a shot
- **THEN** the system SHALL use the `reference-to-video` API with the provided URI

### Requirement: Structured Shot Prompting
The system SHALL generate Veo-compatible prompts that explicitly include fields for ACTION, CONTEXT, CAMERA, and STYLE.

#### Scenario: Generate shot prompt
- **WHEN** a storyboard shot is selected for processing
- **THEN** it SHALL be transformed into a structured prompt object
