# Decisions

# Australian Immigration Simulator — Architecture and Technical Decisions

**Document:** `docs/DECISIONS.md`  
**Version:** 1.0  
**Last updated:** 24 December 2026  
**Status:** Initial decision register

---

## 1. Purpose

This document records important decisions made during the development of the Australian Immigration Simulator.

It provides a central reference for:

- Architecture decisions.
- Technology selections.
- Data storage decisions.
- Migration rules implementation.
- Simulation methodology.
- Security and privacy.
- Future technical changes.

AI coding assistants must review relevant decisions before introducing changes that affect the architecture or existing implementation.

Decisions must not be silently reversed.

If a decision needs to change, document the reason, impact and replacement approach.

## 2. Decision statuses

Use these statuses:

| Status | Meaning |
|---|---|
| PROPOSED | Suggested but not approved |
| ACCEPTED | Approved for implementation |
| IMPLEMENTED | Implemented and verified |
| SUPERSEDED | Replaced by another decision |
| REJECTED | Considered and not selected |

A decision marked `ACCEPTED` does not mean that its implementation is complete.

## 3. Decision register

| ID | Decision | Status |
|---|---|---|
| ADR-001 | Python as the primary programming language | IMPLEMENTED |
| ADR-002 | Modular layered architecture | IMPLEMENTED |
| ADR-003 | Streamlit as the initial dashboard framework | IMPLEMENTED |
| ADR-004 | Central versioned migration rules registry | ACCEPTED |
| ADR-005 | Preserve raw and processed datasets separately | ACCEPTED |
| ADR-006 | Separate historical records from simulation records | ACCEPTED |
| ADR-007 | Use pytest for automated testing | IMPLEMENTED |
| ADR-008 | Use structured applicant data models | ACCEPTED |
| ADR-009 | Start with local development and simple persistence | ACCEPTED |
| ADR-010 | Use reproducible simulation configurations | ACCEPTED |

---

## 4. Detailed architecture decisions

### ADR-001 — Python as the primary programming language

**Status:** ACCEPTED

**Context:**

The project requires data processing, migration calculations, simulation, analytics and dashboard development.

**Decision:**

Use Python as the primary programming language.

**Rationale:**

- Strong data-processing ecosystem.
- Suitable for rule-based calculations.
- Supports statistical simulation.
- Integrates with visualization libraries.
- Has a mature automated testing ecosystem.
- Supports future API and database development.

**Implementation guidance:**

Use Python for the application, domain models, rules engine, simulation engine and analytics.

**Consequences:**

- Python dependency management must be documented.
- Package versions should be controlled.
- Type hints and automated tests should be used.

---

### ADR-002 — Modular layered architecture

**Status:** ACCEPTED

**Context:**

The application includes several distinct areas of functionality that should not be tightly coupled.

**Decision:**

Use a modular layered architecture.

**Expected logical responsibilities:**

```text
Application Interface
        |
        v
Application Services
        |
        v
Domain and Business Logic
        |
        +------------------+
        |                  |
        v                  v
Rules Engine         Simulation Engine
        |                  |
        v                  v
Points Calculator    Simulation Results
        |                  |
        +--------+---------+
                 |
                 v
             Data Layer
                 |
                 v
          Storage and Sources
```

**Rationale:**

- Makes business logic reusable.
- Allows independent testing.
- Reduces dependency between components.
- Supports future replacement of the interface.
- Makes future integrations easier.

**Consequences:**

The dashboard must not contain migration calculation formulas or simulation selection logic.

The actual directory structure must be confirmed by repository inspection before implementation.

---

### ADR-003 — Streamlit as the initial dashboard framework

**Status:** ACCEPTED

**Context:**

The project needs an interactive interface for applicant profiles, points calculations, pathway comparisons and simulation results.

**Decision:**

Use Streamlit as the initial user interface framework.

**Rationale:**

- Rapid development of data applications.
- Supports interactive forms and charts.
- Integrates with Python business logic.
- Suitable for an initial local application.

**Consequences:**

- UI logic must remain separate from business logic.
- The core calculator must work without Streamlit.
- A future interface replacement must not require rewriting the rules engine.

---

### ADR-004 — Central versioned migration rules registry

**Status:** ACCEPTED

**Context:**

Australian migration rules can change over time.

A calculator that hardcodes points throughout the application would be difficult to maintain and could produce incorrect historical results.

**Decision:**

Store migration rules centrally with source references, effective dates and verification statuses.

**Required rule information:**

- Rule identifier.
- Rule category.
- Description.
- Applicable visa pathway.
- Conditions.
- Points value where applicable.
- Effective start date.
- Effective end date where applicable.
- Official source URL.
- Verification status.
- Rules version.

**Rationale:**

- Supports rule changes.
- Preserves historical assessments.
- Makes calculations auditable.
- Reduces duplicated logic.

**Consequences:**

No migration rule should be implemented as an undocumented points constant scattered throughout the application.

---

### ADR-005 — Preserve raw and processed datasets separately

**Status:** ACCEPTED

**Context:**

Historical migration data may require cleaning, normalization and transformation.

**Decision:**

Keep original source data separate from processed application datasets.

**Logical structure:**

```text
data/
├── raw/
└── processed/
```

**Rationale:**

- Preserves original evidence.
- Allows transformations to be repeated.
- Makes data errors easier to investigate.
- Supports provenance and auditability.

**Consequences:**

Processed records must retain references to their original source.

Raw data must not be silently overwritten during processing.

---

### ADR-006 — Separate historical records from simulation records

**Status:** ACCEPTED

**Context:**

Historical invitation records describe observed events, while simulation records represent hypothetical scenarios.

Combining them could produce misleading reports.

**Decision:**

Maintain separate data structures and processing workflows for historical and simulated records.

**Rationale:**

- Prevents hypothetical results being mistaken for real events.
- Improves analytical integrity.
- Allows independent validation.
- Supports transparent reporting.

**Consequences:**

All simulated outputs must be labelled hypothetical.

Historical invitation data must not be modified by simulation operations.

---

### ADR-007 — pytest for automated testing

**Status:** ACCEPTED

**Context:**

The application requires reliable testing of migration calculations, validation, data processing and simulation.

**Decision:**

Use pytest as the primary automated testing framework.

**Rationale:**

- Supports unit and integration testing.
- Allows parameterized tests.
- Supports fixtures.
- Integrates with coverage tools.

**Consequences:**

New business logic should include automated tests.

Critical migration calculations should have regression tests based on verified rules.

---

### ADR-008 — Structured applicant data models

**Status:** ACCEPTED

**Context:**

Applicant information will be used across multiple calculations and pathways.

Unstructured inputs can produce inconsistent calculations.

**Decision:**

Use structured, validated applicant data models.

**Rationale:**

- Improves data consistency.
- Supports validation.
- Makes missing information explicit.
- Allows reusable applicant profiles.

**Consequences:**

Applicant data must distinguish:

- Known values.
- Unknown values.
- Not applicable values.
- Missing values.

Sensitive personal information must be handled carefully.

---

### ADR-009 — Local-first development and simple persistence

**Status:** ACCEPTED

**Context:**

The first objective is to produce a functioning application without introducing unnecessary infrastructure.

**Decision:**

Start with local development and a simple storage approach.

Consider structured files or SQLite before introducing PostgreSQL or cloud infrastructure.

**Rationale:**

- Reduces setup complexity.
- Makes the first version easier to run.
- Keeps development focused on core functionality.
- Avoids premature infrastructure decisions.

**Consequences:**

Database selection can be revisited when actual persistence requirements justify it.

---

### ADR-010 — Reproducible simulation configurations

**Status:** ACCEPTED

**Context:**

The simulation engine must support repeatable experiments.

**Decision:**

Every simulation should record:

- Random seed.
- Scenario configuration.
- Selection algorithm version.
- Relevant rules version, where applicable.
- Creation timestamp.
- Simulation parameters.
- Results.

**Rationale:**

- Allows experiments to be repeated.
- Makes results auditable.
- Supports comparison between scenarios.
- Helps identify algorithm changes.

**Consequences:**

The same seed, configuration and algorithm version should produce the same simulation result.

Simulation outputs must remain distinct from historical invitation records.

---

## 5. Technology selection summary

The following technologies are the initial preferred choices.

| Area | Technology | Status |
|---|---|---|
| Programming language | Python | ACCEPTED |
| User interface | Streamlit | ACCEPTED |
| Data processing | pandas | PROPOSED |
| Numerical computing | NumPy | PROPOSED |
| Data validation | Pydantic | PROPOSED |
| Visualization | Plotly | PROPOSED |
| Automated testing | pytest | ACCEPTED |
| Coverage reporting | pytest-cov | PROPOSED |
| Initial persistence | JSON / CSV / SQLite as appropriate | ACCEPTED |
| Future database | PostgreSQL | PROPOSED |

Technology choices should be reviewed against actual implementation requirements.

Do not install every proposed package automatically.

---

## 6. How to introduce a new decision

Every major technical decision should be documented using this template:

```text
### ADR-XXX — Decision title

Status: PROPOSED / ACCEPTED / IMPLEMENTED / SUPERSEDED / REJECTED

Date:
[Decision date]

Context:
[What problem or requirement led to the decision?]

Decision:
[What approach was selected?]

Alternatives considered:
[Other approaches considered]

Rationale:
[Why was this approach selected?]

Consequences:
[Benefits, limitations and trade-offs]

Related documents:
[Relevant documentation]
```

Use the next available ADR number.

## 7. Changing an existing decision

When an existing decision needs to change:

1. Identify the original ADR.
2. Explain why it is no longer suitable.
3. Document the alternative.
4. Assess compatibility with existing code.
5. Identify affected modules and data.
6. Add a new ADR.
7. Mark the original ADR as `SUPERSEDED` if appropriate.
8. Update related documentation.
9. Add migration tests if data structures or interfaces change.

Never silently rewrite architectural history.

## 8. AI assistant instructions

AI assistants working on this repository must:

- Read relevant decisions before making architectural changes.
- Follow accepted decisions unless there is a documented reason not to.
- Avoid unnecessary changes to the technology stack.
- Record major new decisions.
- Explain trade-offs.
- Preserve compatibility where practical.
- Ask for approval before making major architectural changes that materially affect the project.

Minor implementation choices do not require a new ADR.

## 9. Review schedule

Review the decision register:

- When a new major component is introduced.
- When the application architecture changes.
- When a dependency is replaced.
- When the persistence approach changes.
- When new migration pathways are introduced.
- Before a major release.

Decisions should reflect the actual project state, not an outdated implementation plan.

---

**End of document**