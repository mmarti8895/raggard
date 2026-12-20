# nexus-cw-chat Specification

## Purpose

Let users ask questions and follow up using verifiable source citations while respecting access changes, turn budgets and cancellation.

## Requirements

### Requirement: Answer and follow up
The local workspace SHALL ground each supported answer in the selected sources and enforce the final model budget.

#### Scenario: Answer and follow up
- **WHEN** a user asks and follows up about a permitted README with a local generator
- **THEN** a supported answer opens its actual line and version, the outbound context matches the preview and reported usage reconciles without double counting

### Requirement: Withdraw mid-turn
The local workspace SHALL isolate conversation history by workspace and continuously enforce access through delivery.

#### Scenario: Withdraw mid-turn
- **WHEN** a source is withdrawn or policy tightens during a call
- **THEN** pending delivery stops, old links deny access and the next turn contains no withdrawn history or excerpts

### Requirement: Stop and recover
The local workspace SHALL honor cancellation and support explicit bounded retries with honest usage and fallback labels.

#### Scenario: Stop and recover
- **WHEN** the user stops a turn, retries once and then the local model becomes unavailable
- **THEN** each explicit attempt is bounded, late output is hidden, the question survives and a labelled search result remains available
