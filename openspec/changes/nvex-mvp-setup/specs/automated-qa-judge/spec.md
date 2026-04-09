## ADDED Requirements

### Requirement: Gemini-powered Critique
The system SHALL use Gemini 1.5 Pro to evaluate generated clips for faithfulness to the original shot prompt and for visual quality.

#### Scenario: QA Finding Generation
- **WHEN** a video clip URI and its corresponding shot prompt are input to the judge
- **THEN** it SHALL return a JSON object containing a numerical score (0-10) and timestamped findings

### Requirement: Defect Labeling
The judge SHALL identify specific defect categories, such as "motion blur," "instruction neglect," or "temporal inconsistency."

#### Scenario: Identify motion defect
- **WHEN** a clip exhibits significant motion artifacts
- **THEN** the judge SHALL include a finding with the category "motion-artifact"
