# Architecture

# System Architecture

**Project:** Australian Immigration Simulator  
**Document:** System Architecture  
**Version:** 1.0  
**Last Updated:** 24 December 2026  
**Status:** Project Standard

---

## 1. Purpose

This document defines the technical architecture of the Australian Immigration Simulator.

It establishes:

- Application structure.
- Module responsibilities.
- Component communication.
- Data flow.
- Technology choices.
- Application entry points.
- Testing boundaries.
- Future scalability.

The objective is to create a modular, maintainable and testable application that can grow from a simple points calculator into a complete skilled migration analysis and simulation platform.

---

## 2. Architecture Principles

The application must follow these principles.

### 2.1 Modular architecture

Each major capability must have a clear responsibility.

Examples:

- Points calculation.
- Migration rules.
- Applicant profiles.
- Historical invitation data.
- Simulation.
- Analytics.
- Dashboard presentation.

Avoid placing all application logic inside one large Python file.

### 2.2 Separation of concerns

The user interface must not contain migration rules or calculation logic.

The rules engine must not depend on dashboard components.

The simulation engine must not modify historical government data.

### 2.3 Reusability

Core functionality should be reusable by different interfaces.

For example, the same points calculator should be usable by:

- A dashboard.
- A command-line application.
- Automated tests.
- Future API endpoints.

### 2.4 Explainability

Every calculated result must be explainable.

The application should show:

- Total points.
- Individual points categories.
- Awarded points.
- Missing information.
- Rules version.
- Calculation date.
- Source references.

### 2.5 Testability

Core business logic must be testable independently of the user interface.

### 2.6 Incremental development

Build a working application in small stages.

Do not implement advanced infrastructure before the MVP requires it.

---

## 3. High-Level Architecture

The application should use a layered modular architecture.

```text
                 USER
                   |
                   v
          APPLICATION INTERFACE
                   |
          ---------------------
          |         |         |
          v         v         v
       Applicant  Points   Dashboard
       Profiles   Calculator Analytics
          |         |         |
          ---------------------
                   |
                   v
             APPLICATION
                SERVICES
                   |
          ---------------------
          |         |         |
          v         v         v
       Rules     Simulation  Historical
       Engine     Engine      Analysis
          |         |         |
          ---------------------
                   |
                   v
              DATA ACCESS
                   |
          ---------------------
          |         |         |
          v         v         v
       Applicant  Migration  Invitation
         Data      Rules       Data
          |         |         |
          ---------------------
                   |
                   v
              DATA STORAGE
```

This is the logical architecture. Actual modules and files must be created only after inspecting the current repository.

---

## 4. Repository Structure

The current repository has the following established structure:

```text
Australian-Immigration-Simulator/
│
├── app/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│
├── src/
│   └── immigration_sim/
│
└── tests/
    ├── unit/
    ├── integration/
    └── fixtures/
```

The following is a proposed future organisation, not a claim that these directories already exist.

```text
Australian-Immigration-Simulator/
│
├── app/
│   ├── main.py
│   └── pages/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│
├── src/
│   └── immigration_sim/
│       ├── models/
│       ├── rules/
│       ├── calculator/
│       ├── profiles/
│       ├── pathways/
│       ├── data/
│       ├── simulation/
│       ├── analytics/
│       ├── validation/
│       └── utils/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
│
├── pyproject.toml
├── README.md
└── .gitignore
```

### Important implementation rule

AI coding assistants must inspect the existing repository before adding, renaming or moving files.

Do not create empty modules simply to match the proposed structure.

Create modules when the corresponding functionality is implemented.

---

## 5. Core Architectural Components

### 5.1 User Interface Layer

Location:

`app/`

Responsibility:

Provide the application's user-facing experience.

Initial features:

- Home dashboard.
- Applicant profile form.
- Points calculator.
- Visa comparison.
- Historical invitation dashboard.
- Simulation interface.
- Results visualisation.

The interface should collect user inputs and display results.

It must not independently calculate migration points.

### 5.2 Applicant Profile Module

Logical responsibility:

`profiles/`

Responsibilities:

- Create applicant profiles.
- Update applicant information.
- Store education details.
- Store employment history.
- Store English test results.
- Store partner information.
- Validate profile inputs.

This module provides structured applicant information to the calculator.

### 5.3 Domain Models

Logical responsibility:

`models/`

Responsibilities:

- Applicant models.
- Qualification models.
- Employment models.
- Visa pathway models.
- Migration rule models.
- Assessment models.
- Invitation models.
- Simulation models.

Models should represent application data and enforce appropriate structural constraints.

### 5.4 Rules Engine

Logical responsibility:

`rules/`

Responsibilities:

- Store migration rules.
- Manage rules versions.
- Determine applicable rules.
- Evaluate rule conditions.
- Validate rule status.
- Maintain source references.

The rules engine must be the central authority for migration rule evaluation.

### 5.5 Points Calculator

Logical responsibility:

`calculator/`

Responsibilities:

- Receive applicant information.
- Request applicable rules.
- Evaluate individual points categories.
- Aggregate awarded points.
- Generate an explanation.
- Return a structured assessment.

The calculator must not contain duplicated points values that conflict with the rules repository.

The implemented Streamlit adapter in `src/immigration_sim/points.py` only maps
form inputs and display categories. It delegates all awards to
`calculate_points_assessment`, which obtains date-effective point values and
rule identifiers from the central catalog. Add future points rules to the
catalog rather than to the UI.

### 5.6 Visa Pathway Module

Logical responsibility:

`pathways/`

Responsibilities:

- Represent supported subclasses.
- Apply subclass-specific requirements.
- Compare pathways.
- Identify differences in nomination or eligibility conditions.
- Present pathway-specific assessment information.

Initial subclasses:

- 189.
- 190.
- 491.

### 5.7 Data Module

Logical responsibility:

`data/`

Responsibilities:

- Source registry.
- Raw data ingestion.
- Processed data management.
- Dataset validation.
- Historical invitation imports.
- Data provenance.
- Dataset versioning.

The module must preserve the separation between raw and processed data.

### 5.8 Simulation Engine

Logical responsibility:

`simulation/`

Responsibilities:

- Generate hypothetical applicant pools.
- Configure points distributions.
- Configure occupation distributions.
- Apply invitation capacity.
- Rank applicants.
- Handle ties.
- Calculate hypothetical thresholds.
- Generate reproducible results.

The simulation engine must remain separate from historical invitation records.

### 5.9 Analytics Module

Logical responsibility:

`analytics/`

Responsibilities:

- Historical invitation analysis.
- Points distribution analysis.
- Occupation-level reporting.
- Subclass comparisons.
- Simulation result analysis.
- Dashboard data preparation.

Analytics must clearly distinguish published historical information from hypothetical results.

The implemented `immigration_sim.historical.analytics` module loads processed,
provenance-preserving invitation records and provides BI aggregates. The
`app/pages/2_Invitation_Analytics.py` page only renders those aggregates; it does
not own data extraction or analytical formulas.

ANZSCO occupation code is captured near the beginning of the points form and
stored with the in-session applicant profile. The analytics page uses it to
filter published occupation thresholds and compare them to the known points
subtotal. This comparison is historical context, not an invitation forecast.

### 5.10 Validation Module

Logical responsibility:

`validation/`

Responsibilities:

- Validate applicant information.
- Validate imported datasets.
- Validate rules.
- Validate simulation configuration.
- Validate calculation outputs.
- Enforce data integrity.

---

## 6. Application Technology

Technology choices should prioritise ease of development, reliability and maintainability.

### 6.1 Programming language

**Python**

Reason:

- Suitable for data processing.
- Strong testing ecosystem.
- Useful for simulation.
- Supports analytics and visualisation.
- Integrates with common data formats.

Use a supported Python version and record it in the project configuration.

### 6.2 User interface

A Python-based dashboard framework is appropriate for the initial MVP.

A suitable starting option is Streamlit.

Reasons:

- Rapid dashboard development.
- Interactive forms.
- Data visualisation.
- Tables and filters.
- Minimal frontend complexity.

The UI framework can be changed later without rewriting the core calculation engine.

### 6.3 Data processing

Potential libraries:

- pandas.
- NumPy.
- Pydantic.

Use these only where they provide a clear benefit.

### 6.4 Visualisation

Potential libraries:

- Plotly.
- Matplotlib.

Use interactive charts where they improve analysis.

### 6.5 Testing

Recommended tools:

- pytest.
- pytest-cov.

Core business logic must be testable without launching the dashboard.

### 6.6 Persistence

Start with simple structured data files where suitable.

Introduce SQLite when persistent applicant profiles and assessments are required.

Consider PostgreSQL for a future multi-user production application.

Do not add a database dependency without a clear requirement.

---

## 7. Component Communication

Components should communicate through defined interfaces.

Example points calculation flow:

```text
Applicant Profile
       |
       v
Profile Validation
       |
       v
Points Calculator
       |
       v
Rules Engine
       |
       v
Applicable Rules
       |
       v
Rule Evaluation
       |
       v
Points Aggregation
       |
       v
Points Assessment
       |
       v
Dashboard
```

The calculator should receive a structured applicant profile and return a structured assessment.

The dashboard should only display the result.

### Communication requirements

- Avoid circular imports.
- Avoid direct access to unrelated internal module state.
- Prefer clear function interfaces.
- Keep UI dependencies out of core business logic.
- Pass rules versions explicitly when required.
- Return structured results rather than unformatted text.

---

## 8. Points Calculation Architecture

The points calculator must operate independently from the dashboard.

Suggested interface:

```python
def calculate_points(
    applicant,
    rules_version,
    assessment_date
):
    """
    Calculate migration points using
    the applicable verified migration rules.
    """
    pass
```

This is an interface example, not a completed implementation.

### Expected process

1. Receive applicant information.
2. Validate required inputs.
3. Identify applicable rules.
4. Confirm rule verification status.
5. Evaluate individual categories.
6. Aggregate awarded points.
7. Record unknown and incomplete categories.
8. Generate points breakdown.
9. Return structured assessment.

### Expected output

The calculator should return:

- Applicant identifier.
- Visa subclass.
- Assessment date.
- Rules version.
- Total points.
- Individual category results.
- Missing information.
- Explanations.
- Source references.
- Calculation engine version.

The total must be derived from the individual breakdown.

---

## 9. Simulation Architecture

The simulation engine should be an independent service.

```text
Simulation Configuration
          |
          v
Scenario Validation
          |
          v
Applicant Pool Generator
          |
          v
Synthetic Points Generator
          |
          v
Selection Engine
          |
          v
Tie Handling
          |
          v
Results Processor
          |
          v
Simulation Dashboard
```

### Requirements

- Use configurable assumptions.
- Record random seeds.
- Record algorithm versions.
- Keep synthetic applicants separate from real profiles.
- Keep simulation results separate from historical data.
- Clearly label hypothetical thresholds.
- Make identical configurations reproducible.

The simulation must not claim to reproduce the actual SkillSelect applicant pool unless reliable evidence supports that claim.

---

## 10. Historical Data Architecture

Historical invitation information should be managed independently.

```text
Official Source
      |
      v
Raw Data Storage
      |
      v
Data Extraction
      |
      v
Data Validation
      |
      v
Source Verification
      |
      v
Processed Historical Dataset
      |
      v
Analytics Module
      |
      v
Dashboard
```

The analytics module must use verified historical records where available.

Missing published values must remain missing.

Do not generate fictional historical invitation rounds.

---

## 11. Dashboard Architecture

The dashboard should provide a clear user experience.

Proposed navigation:

```text
Australian Immigration Simulator
│
├── Home
│
├── Applicant Profile
│
├── Points Calculator
│
├── Visa Comparison
│
├── Invitation History
│
├── Simulation Lab
│
└── Reports
```

### Home

Display:

- Project introduction.
- Applicant summary, when available.
- Latest points assessment.
- Supported visa pathways.
- Historical invitation overview.
- Recent simulation results.

### Applicant Profile

Allow users to manage:

- Personal information.
- English test results.
- Qualifications.
- Employment history.
- Partner details.

### Points Calculator

Display:

- Total points.
- Points by category.
- Awarded points.
- Missing information.
- Calculation explanations.
- Rules version.

### Visa Comparison

Compare:

- Subclass 189.
- Subclass 190.
- Subclass 491.

Show relevant differences and clearly identify nomination-related conditions.

### Invitation History

Display available historical information.

Possible visualisations:

- Invitation rounds over time.
- Published minimum scores.
- Occupation comparisons.
- Subclass comparisons.

### Simulation Lab

Allow users to configure hypothetical scenarios.

Display:

- Simulated applicant pool.
- Points distribution.
- Invitation capacity.
- Simulated selections.
- Simulated threshold.
- Assumptions and limitations.

### Reports

Provide summaries of:

- Applicant assessments.
- Historical trends.
- Simulation outputs.
- Pathway comparisons.

---

## 12. Error Handling

The application must handle errors consistently.

Examples:

| Error | Expected behaviour |
|---|---|
| Missing applicant data | Show missing fields |
| Invalid date | Reject invalid input |
| Missing rules version | Prevent calculation |
| Unverified rule | Flag or block affected calculation |
| Missing source data | Report unavailable information |
| Invalid simulation configuration | Show validation error |
| Dataset import failure | Preserve original file and report failure |
| Calculation exception | Log error and avoid presenting a misleading result |

Errors should be informative without exposing sensitive applicant information.

---

## 13. Logging and Monitoring

The application should record important technical events.

Examples:

- Application startup.
- Dataset imports.
- Data validation failures.
- Points calculation execution.
- Simulation execution.
- Rules version changes.
- Unexpected exceptions.

Logs must not expose passwords, credentials or unnecessary personal information.

For reproducibility, record calculation and simulation versions.

---

## 14. Configuration Management

Application configuration should be separated from business logic.

Configuration may include:

- Application environment.
- Data directory paths.
- Logging level.
- Database connection settings.
- Default rules version.
- Simulation defaults.

Do not hardcode environment-specific paths throughout the application.

Secrets must be stored outside source code.

Use environment variables or an appropriate secrets-management mechanism when required.

---

## 15. Performance Requirements

The MVP should prioritise correctness and simplicity.

Performance expectations:

- Applicant profile operations should feel responsive.
- Points calculations should execute quickly for individual applicants.
- Historical charts should avoid unnecessary repeated processing.
- Simulation performance should be measured using configurable pool sizes.
- Large datasets should be processed efficiently.

Do not introduce distributed computing or complex infrastructure until actual performance measurements justify it.

---

## 16. Security Requirements

The architecture must support:

- Separation of public and private data.
- Safe handling of applicant records.
- Input validation.
- Secure configuration.
- No committed secrets.
- Restricted access to private records if multi-user functionality is introduced.

The initial application may run locally, but its architecture should not make future security improvements unnecessarily difficult.

---

## 17. Deployment Strategy

### Stage 1 — Local development

Run the application locally.

Focus on:

- Working points calculator.
- Applicant profile.
- Rules data.
- Basic dashboard.
- Unit tests.

### Stage 2 — Local persistent application

Introduce persistent storage and historical data management.

### Stage 3 — Hosted application

Consider deployment to a suitable cloud platform.

Before public deployment, implement appropriate:

- Authentication.
- Data protection.
- Configuration management.
- Logging.
- Backup procedures.
- Error monitoring.

### Stage 4 — Multi-user platform

Add user accounts, access controls and production database infrastructure if required.

---

## 18. Architecture Decision Rules

Before adding a new dependency or architectural component, ask:

1. Does the MVP require it?
2. Can existing modules provide the functionality?
3. Does it increase complexity?
4. Can it be tested?
5. Does it compromise reproducibility?
6. Does it introduce unnecessary security or maintenance risks?

Prefer the simplest design that satisfies the requirement.

---

## 19. AI Assistant Implementation Rules

AI coding assistants must:

- Read this architecture document before major structural changes.
- Inspect the current repository before creating files.
- Preserve existing working functionality.
- Keep migration logic outside UI components.
- Keep simulation logic separate from historical analysis.
- Avoid circular dependencies.
- Use clear interfaces.
- Add tests for new business logic.
- Avoid unnecessary dependencies.
- Update documentation when architecture changes.

Do not rewrite the complete application when a small targeted change is sufficient.

---

## 20. Acceptance Criteria

The architecture is considered implemented correctly when:

- [ ] UI and business logic are separated.
- [ ] Applicant profile management is modular.
- [ ] Rules are centrally managed.
- [ ] Points calculation works independently of the UI.
- [ ] Visa pathway logic is separated from presentation.
- [ ] Historical data ingestion is independent.
- [ ] Simulation logic is independent.
- [ ] Analytics uses structured data.
- [ ] Core functionality can be unit tested.
- [ ] Data provenance is preserved.
- [ ] Errors are handled consistently.
- [ ] The application can run locally.
- [ ] Future expansion does not require unnecessary redesign.

---

## 21. Final Architecture Rule

The application must be built as a modular system rather than a collection of disconnected scripts.

The user interface presents information, the rules engine evaluates migration requirements, the calculator produces explainable assessments, the data layer maintains trustworthy information, and the simulation engine explores hypothetical scenarios.

**Correctness, transparency, maintainability and reproducibility must take priority over unnecessary technical complexity.**

**End of Document**