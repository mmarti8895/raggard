# nexus-cw-models Specification

## Purpose

Let users test an approved local model offline with synthetic input and keep search available if the model disconnects or fails.

## Requirements

### Requirement: Prove offline generation
The local workspace SHALL verify a selected local generative model with synthetic data and no external network.

#### Scenario: Prove offline generation
- **WHEN** a user selects and tests an approved local generator with external network access disabled
- **THEN** the UI shows the destination, model identity, capabilities and a genuine generated response to synthetic input without any source content

### Requirement: Recover without transfer
The local workspace SHALL limit connection attempts to an approved endpoint and provide actionable offline recovery.

#### Scenario: Recover without transfer
- **WHEN** the endpoint times out, returns an unavailable model or attempts a redirect
- **THEN** the request stops, no secondary destination is contacted and Search only remains usable

### Requirement: Disconnect during a call
The local workspace SHALL cancel pending authorization to deliver a response on a switch or disconnect.

#### Scenario: Disconnect during a call
- **WHEN** a user changes the model or disconnects before completion
- **THEN** the late result is discarded, future calls require a current selection and no stale usage is shown
