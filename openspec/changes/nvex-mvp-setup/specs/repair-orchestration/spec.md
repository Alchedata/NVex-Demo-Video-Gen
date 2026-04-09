## ADDED Requirements

### Requirement: Repair Planning Logic
The system SHALL generate a `RepairPlan` with specific prompt deltas for shot regeneration after QA defects are detected.

#### Scenario: Generate repair plan
- **WHEN** QA findings indicate a shot has a low score (< 7)
- **THEN** the system SHALL output a `RepairPlan` modifying the original shot prompt

### Requirement: Shot Substitution
The system SHALL support replacing an existing clip with a regenerated clip in the final video assembly.

#### Scenario: Replace shot clip
- **WHEN** a repair shot is successfully regenerated and approved
- **THEN** it SHALL be substituted for the original candidate in the storyboard results
