# Requirements
# Software Requirements Specification — Australian Immigration Simulator

**Document:** `docs/REQUIREMENTS.md`  
**Version:** 1.0  
**Status:** Approved Baseline  
**Last Updated:** 24 December 2026

---

## 1. Purpose

This document defines the software requirements for the Australian Immigration Simulator.

It translates the project scope into specific requirements that can be implemented, tested and verified.

Every requirement must have a unique identifier.

Developers and AI coding assistants must use these identifiers when implementing features, writing tests or modifying existing functionality.

## 2. Requirement Categories

| Prefix | Category |
|---|---|
| FR | Functional requirement |
| NFR | Non-functional requirement |
| DATA | Data requirement |
| RULE | Migration rules requirement |
| SIM | Simulation requirement |
| UI | User interface requirement |
| SEC | Security requirement |
| TEST | Testing requirement |

### Priority definitions

- **P0:** Essential for the application to function.
- **P1:** Required for the complete MVP.
- **P2:** Enhancement.
- **P3:** Future development.

### Status definitions

- `NOT_STARTED`
- `IN_PROGRESS`
- `IMPLEMENTED`
- `TESTED`
- `BLOCKED`
- `DEFERRED`

A requirement must not be marked `TESTED` until its acceptance criteria have passed.

---

# 3. Functional Requirements

## 3.1 Applicant Profile Management

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | The application shall allow users to create an applicant profile. | P0 |
| FR-002 | The application shall allow users to edit applicant information. | P0 |
| FR-003 | The application shall capture applicant age or date of birth. | P0 |
| FR-004 | The application shall capture relationship and partner information relevant to the points test. | P0 |
| FR-005 | The application shall capture English test type and results. | P0 |
| FR-006 | The application shall capture education and qualification information. | P0 |
| FR-007 | The application shall capture Australian and overseas employment history. | P0 |
| FR-008 | The application shall capture other relevant points-test factors. | P0 |
| FR-009 | The application shall identify missing applicant information. | P0 |
| FR-010 | The application shall validate applicant input before calculation. | P0 |
| FR-011 | The application should support saving multiple applicant scenarios. | P1 |
| FR-012 | The application should allow users to duplicate a profile for scenario comparison. | P1 |

### Acceptance criteria

- A user can create a profile with valid information.
- Invalid input is rejected or clearly flagged.
- Missing information is identified.
- Editing a profile updates subsequent calculations.
- Applicant-entered information remains distinguishable from system-generated results.

## 3.2 Points Calculation Engine

| ID | Requirement | Priority |
|---|---|---|
| FR-020 | The application shall calculate skilled migration points using the configured official rules. | P0 |
| FR-021 | The application shall support subclass 189 calculations. | P0 |
| FR-022 | The application shall support subclass 190 calculations. | P0 |
| FR-023 | The application shall support subclass 491 calculations. | P0 |
| FR-024 | The application shall display the total calculated points. | P0 |
| FR-025 | The application shall display a category-level points breakdown. | P0 |
| FR-026 | The application shall explain why points were awarded. | P0 |
| FR-027 | The application shall explain why potential points were not awarded. | P0 |
| FR-028 | The application shall identify incomplete or unverified inputs. | P0 |
| FR-029 | The application shall identify the rules version used for calculation. | P0 |
| FR-030 | The application shall identify the calculation date. | P0 |
| FR-031 | The application shall allow recalculation after profile changes. | P0 |
| FR-032 | The application should allow comparison of alternative applicant profiles. | P1 |
| FR-033 | The application should display a comparison of points across supported subclasses. | P1 |

### Acceptance criteria

- Identical profiles and rules versions produce identical results.
- Each awarded points category has an explanation.
- Unsupported or unverified rules cannot silently influence the result.
- A calculation can be traced to its rules version.
- Subclass-specific differences are applied correctly.
- Invalid input cannot produce an apparently valid result.

## 3.3 Visa Pathway Comparison

| ID | Requirement | Priority |
|---|---|---|
| FR-040 | The application shall compare subclasses 189, 190 and 491. | P1 |
| FR-041 | The application shall show points applicable to each pathway. | P1 |
| FR-042 | The application shall explain relevant nomination or sponsorship considerations. | P1 |
| FR-043 | The application shall distinguish points calculations from complete visa eligibility. | P0 |
| FR-044 | The application shall identify requirements that need external verification. | P1 |

### Acceptance criteria

- Users can view all three supported subclasses.
- Differences between the pathways are clearly explained.
- The application does not automatically treat a points score as proof of visa eligibility.

## 3.4 Historical Invitation Data

| ID | Requirement | Priority |
|---|---|---|
| FR-050 | The application shall store historical invitation round records. | P1 |
| FR-051 | The application shall record the visa subclass for each applicable invitation record. | P1 |
| FR-052 | The application shall record occupation codes where published. | P1 |
| FR-053 | The application shall record minimum invitation points where published. | P1 |
| FR-054 | The application shall record invitation counts where published. | P1 |
| FR-055 | The application shall retain the original source reference. | P1 |
| FR-056 | The application shall distinguish official and secondary-source records. | P1 |
| FR-057 | The application shall identify missing historical information. | P1 |
| FR-058 | The application shall support filtering by subclass, occupation and date. | P1 |
| FR-059 | The application should display historical invitation trends. | P1 |
| FR-060 | The application should support comparisons between invitation rounds. | P2 |

### Acceptance criteria

- Historical records can be stored and retrieved.
- Records retain their source information.
- Filters return the expected records.
- Missing information is not replaced with invented values.
- Secondary-source data is clearly identified.

## 3.5 Invitation Simulation

| ID | Requirement | Priority |
|---|---|---|
| FR-070 | The application shall allow users to configure a hypothetical invitation simulation. | P1 |
| FR-071 | The application shall support configurable applicant pool sizes. | P1 |
| FR-072 | The application shall support configurable applicant points distributions. | P1 |
| FR-073 | The application shall support occupation-based applicant groups. | P1 |
| FR-074 | The application shall support subclass-specific simulation scenarios. | P1 |
| FR-075 | The application shall calculate simulated selection outcomes. | P1 |
| FR-076 | The application shall display simulated minimum points outcomes. | P1 |
| FR-077 | The application shall display selected and non-selected applicant counts. | P1 |
| FR-078 | The application shall record simulation assumptions. | P1 |
| FR-079 | The application shall record a random seed where randomness is used. | P1 |
| FR-080 | The application shall clearly label all simulated data. | P0 |
| FR-081 | The application shall keep simulated records separate from historical records. | P0 |
| FR-082 | The application should support scenario comparisons. | P2 |

### Acceptance criteria

- A user can configure and run a simulation.
- The same configuration and random seed produce reproducible results.
- Simulation outputs are clearly identified as hypothetical.
- Historical data is not overwritten by simulation output.
- Assumptions are visible alongside results.

## 3.6 Dashboard and Reporting

| ID | Requirement | Priority |
|---|---|---|
| FR-090 | The application shall provide an applicant summary dashboard. | P1 |
| FR-091 | The application shall display points breakdowns. | P1 |
| FR-092 | The application shall display pathway comparisons. | P1 |
| FR-093 | The application shall provide historical invitation visualisations. | P1 |
| FR-094 | The application shall provide simulation result visualisations. | P1 |
| FR-095 | The application should support downloadable reports. | P2 |
| FR-096 | The application shall display relevant disclaimers. | P0 |
| FR-097 | The application shall display data sources and rules version information. | P0 |

---

# 4. Migration Rules Requirements

The rules engine is a critical part of the application.

It must be maintained separately from user interface code and calculation workflows.

| ID | Requirement | Priority |
|---|---|---|
| RULE-001 | Migration points values shall be stored centrally. | P0 |
| RULE-002 | Eligibility conditions shall be stored with their corresponding rules. | P0 |
| RULE-003 | Rules shall have effective start dates where applicable. | P0 |
| RULE-004 | Rules shall have effective end dates where applicable. | P0 |
| RULE-005 | Rules shall include official source references. | P0 |
| RULE-006 | Rules shall include verification status. | P0 |
| RULE-007 | Calculations shall use an explicitly selected rules version or calculation date. | P0 |
| RULE-008 | Historical rules versions shall be preserved. | P1 |
| RULE-009 | Updating a rule shall not silently alter previously stored calculation records. | P0 |
| RULE-010 | Unverified rules shall be clearly identified. | P0 |
| RULE-011 | Rules shall be testable independently of the user interface. | P0 |
| RULE-012 | The application shall prevent duplicate or conflicting active rule records where prohibited by the rule model. | P1 |

### Rules governance

Every migration rule must be traceable to a source.

The rules engine must not assume that information from an old article or unofficial website is current.

A rule update must include:

- Rule identifier.
- Previous value or condition.
- New value or condition.
- Effective date.
- Official source.
- Verification date.
- Reason for change.

---

# 5. Data Requirements

| ID | Requirement | Priority |
|---|---|---|
| DATA-001 | Raw source files shall be preserved. | P0 |
| DATA-002 | Processed data shall be stored separately from raw data. | P0 |
| DATA-003 | Each historical record shall have a unique identifier. | P1 |
| DATA-004 | Historical records shall retain source provenance. | P0 |
| DATA-005 | Data validation shall occur before records enter the analytical dataset. | P0 |
| DATA-006 | Missing values shall be represented explicitly. | P0 |
| DATA-007 | Data processing steps shall be documented. | P1 |
| DATA-008 | Official and simulated records shall remain separate. | P0 |
| DATA-009 | Data schemas shall be documented. | P1 |
| DATA-010 | Dataset changes shall be testable. | P1 |

---

# 6. Simulation Requirements

The simulation engine must be independent from the points calculator.

The points calculator evaluates an applicant profile against migration rules.

The simulation engine models hypothetical selection from an applicant pool.

These are separate operations and must not be mixed.

| ID | Requirement | Priority |
|---|---|---|
| SIM-001 | The engine shall accept a defined applicant pool. | P1 |
| SIM-002 | The engine shall validate simulation inputs. | P1 |
| SIM-003 | The engine shall apply the configured selection assumptions. | P1 |
| SIM-004 | The engine shall produce a structured simulation result. | P1 |
| SIM-005 | The engine shall support reproducible random sampling. | P1 |
| SIM-006 | The engine shall record the simulation configuration. | P1 |
| SIM-007 | The engine shall distinguish simulated results from official invitation outcomes. | P0 |
| SIM-008 | The engine shall not claim real-world invitation probabilities without a validated statistical model. | P0 |

---

# 7. User Interface Requirements

| ID | Requirement | Priority |
|---|---|---|
| UI-001 | The interface shall be understandable to users without programming knowledge. | P1 |
| UI-002 | Input fields shall have clear labels. | P0 |
| UI-003 | Validation errors shall explain what needs correction. | P0 |
| UI-004 | Points results shall be easy to interpret. | P0 |
| UI-005 | Historical and simulated information shall be visually distinguishable. | P0 |
| UI-006 | Important assumptions shall be visible. | P0 |
| UI-007 | Charts shall have meaningful labels and units. | P1 |
| UI-008 | The interface should support desktop and mobile layouts. | P2 |

---

# 8. Non-Functional Requirements

## 8.1 Accuracy

| ID | Requirement |
|---|---|
| NFR-001 | The points engine must produce results consistent with the configured verified rules. |
| NFR-002 | All calculation outputs must be traceable to their inputs and rules version. |
| NFR-003 | The application must not present unverified information as official. |
| NFR-004 | Simulation results must be clearly labelled as hypothetical. |

## 8.2 Performance

| ID | Requirement |
|---|---|
| NFR-010 | Normal applicant points calculations should complete within one second on a typical development computer. |
| NFR-011 | Historical filters should return results without unnecessary full-dataset processing. |
| NFR-012 | The application should support larger datasets through efficient data processing. |

Performance targets are initial engineering targets and may be revised after benchmarking.

## 8.3 Reliability

| ID | Requirement |
|---|---|
| NFR-020 | Invalid data must not silently produce incorrect results. |
| NFR-021 | Calculation errors must be reported clearly. |
| NFR-022 | Core calculation logic must be independent of the user interface. |
| NFR-023 | Important operations must have automated tests. |

## 8.4 Maintainability

| ID | Requirement |
|---|---|
| NFR-030 | Application code must use a modular architecture. |
| NFR-031 | Business rules must not be duplicated across modules. |
| NFR-032 | Public functions and important data structures must be documented. |
| NFR-033 | Dependencies must be recorded. |
| NFR-034 | Changes to requirements must be reflected in project documentation. |

## 8.5 Security and Privacy

| ID | Requirement |
|---|---|
| SEC-001 | The application shall avoid collecting unnecessary personal information. |
| SEC-002 | Sensitive applicant data shall not be exposed in application logs. |
| SEC-003 | Secrets and credentials shall not be committed to Git. |
| SEC-004 | User data shall be protected according to the deployment environment. |
| SEC-005 | Any future account-based deployment shall implement appropriate authentication and access controls. |

## 8.6 Usability

| ID | Requirement |
|---|---|
| NFR-040 | Users should be able to complete a basic points calculation without technical knowledge. |
| NFR-041 | Important warnings and assumptions must be understandable. |
| NFR-042 | The application should use consistent terminology. |
| NFR-043 | The application should provide helpful guidance for incomplete profiles. |

---

# 9. Testing Requirements

| ID | Requirement | Priority |
|---|---|---|
| TEST-001 | Every points category shall have unit tests. | P0 |
| TEST-002 | Every supported subclass shall have calculation tests. | P0 |
| TEST-003 | Boundary conditions shall be tested. | P0 |
| TEST-004 | Invalid applicant inputs shall be tested. | P0 |
| TEST-005 | Rules effective dates shall be tested. | P0 |
| TEST-006 | Historical data validation shall be tested. | P1 |
| TEST-007 | Simulation reproducibility shall be tested. | P1 |
| TEST-008 | Historical and simulated data separation shall be tested. | P0 |
| TEST-009 | Important user workflows shall have integration tests. | P1 |
| TEST-010 | Regression tests shall run after changes to calculation logic. | P0 |

### Required testing principles

- Do not rely only on manual testing.
- Test each points category independently.
- Test minimum and maximum relevant values.
- Test date boundaries.
- Test missing information.
- Test contradictory information.
- Test subclass-specific behaviour.
- Use independently verified reference cases.

Do not use invented expected results as official migration rules.

10. Acceptance and Release Requirements

The MVP may be considered ready for release when:

All P0 requirements are implemented and tested.

All critical points calculation tests pass.

Supported subclasses produce correct results against verified reference cases.

Rules are versioned and traceable.

Historical records retain their source information.

Simulation outputs are clearly identified.

Core user workflows operate successfully.

Important limitations and disclaimers are displayed.

Project documentation is updated.

No unresolved critical defects remain.

P1 requirements must be completed according to the agreed MVP delivery stages.

11. Requirement Traceability

Every major requirement should be connected to:

A project module.

One or more implementation tasks.

One or more tests.

Relevant documentation.

Example:

Requirement

Module

Test

FR-020

Rules Engine

Unit test

FR-024

Points Calculator

Unit test

FR-043

Pathway Comparison

Integration test

FR-050

Historical Data

Data validation test

FR-075

Simulation Engine

Simulation test

UI-005

Dashboard

UI test

A requirement is not complete until its implementation and verification can be demonstrated.

12. Instructions for AI Coding Assistants

When working on this repository:

Read README.md.

Read docs/PROJECT_CHARTER.md.

Read docs/SCOPE.md.

Read this requirements document.

Identify the relevant requirement IDs before changing code.

Inspect the existing implementation before creating new files.

Follow the existing architecture.

Avoid duplicating business logic.

Write or update automated tests.

Update requirement status when work is completed.

Document assumptions and unresolved questions.

Never invent official migration rules or data.

If an implementation request conflicts with this document, explain the conflict before proceeding.

13. Requirement Change History

Version

Date

Change

1.0

24 December 2026

Initial requirements baseline

End of document.
