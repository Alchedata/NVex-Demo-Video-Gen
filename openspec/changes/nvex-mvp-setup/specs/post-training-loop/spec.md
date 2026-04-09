## ADDED Requirements

### Requirement: Failure Clustering
The system SHALL aggregate QA traces across multiple generation jobs and cluster them into labeled failure classes.

#### Scenario: Aggregate failures
- **WHEN** multiple jobs with defects are processed for post-training
- **THEN** it SHALL output identified clusters with associated clip metadata

### Requirement: Data Target Generation
The system SHALL generate high-quality synthetic data (prompts/keyframe pairs) targeting specific failure clusters for model fine-tuning.

#### Scenario: Generate target data
- **WHEN** a cluster of "motion blur" failures is identified
- **THEN** the system SHALL produce a dataset of 5-10 high-quality motion-rich prompts
