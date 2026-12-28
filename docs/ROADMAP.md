# Roadmap
# Australian Immigration Simulator — Development Roadmap

**Document:** `docs/ROADMAP.md`  
**Version:** 1.0  
**Last updated:** 24 December 2026  
**Status:** Planned

---

## 1. Purpose

This roadmap defines the planned development sequence for the Australian Immigration Simulator.

The objective is to build a reliable, testable and progressively expandable application that supports:

- Skilled migration points calculations.
- Comparison of visa pathways.
- Historical invitation round analysis.
- Hypothetical invitation simulations.
- Interactive dashboards and reports.

Development must happen incrementally. Each phase should produce a working and testable result before the next phase begins.

This roadmap is a plan, not a statement that any implementation phase has been completed.

## 2. Roadmap principles

1. **Accuracy before features:** Migration rules and points values must be verified against authoritative sources.
2. **Working software in small increments:** Each phase should leave the application in a usable state.
3. **Modular architecture:** Keep calculation, data, simulation and presentation logic separate.
4. **Traceability:** Every rule and historical record must have a documented source.
5. **Reproducibility:** Identical simulation inputs, configuration and algorithm versions must produce identical results.
6. **Test-driven development:** Add tests alongside implementation.
7. **No invented rules:** Unverified migration rules must not be presented as official.
8. **Incremental complexity:** Begin with a local application before introducing databases, authentication or hosting.
9. **Documentation stays current:** Update relevant documentation whenever implementation decisions change.
10. **No artificial deadlines:** Progress is measured by deliverables and completion criteria, not arbitrary dates.

## 3. Current project baseline

The project has a runnable Streamlit foundation, a self-reported current
Schedule 6D assessment, and a selector for current rules, the enacted 2027
Schedule 6D, or a same-profile comparison. Unknown inputs remain visible as
score ranges; the future score is not assigned an invitation threshold or
probability.

The current known structure is:

```text
Australian-Immigration-Simulator/
│
├── app/
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
├── src/
│   └── immigration_sim/
│
└── tests/
    ├── unit/
    ├── integration/
    └── fixtures/
```

Applicant-profile persistence, a versioned rules registry, historical
invitation data, and simulation capabilities remain future work.

**Important:** AI assistants must inspect the actual repository before assuming that any Python modules, configuration files, datasets, interfaces or tests already exist.

## 4. Development phases

### Phase 0 — Documentation and repository preparation

**Objective:** Establish a clear project blueprint and understand the existing repository.

Tasks:

- Complete the core project documentation.
- Inspect the repository structure.
- Review existing files and dependencies.
- Identify missing configuration and package files.
- Confirm the Python version and local development environment.
- Establish Git and version-control conventions.
- Identify existing code that should be preserved.

Expected deliverables:

- Complete project documentation.
- Repository inspection report.
- Confirmed development environment.
- Initial implementation task list.

Completion criteria:

- Project purpose and scope are documented.
- Architecture and domain models are defined.
- Rules and data governance requirements are documented.
- Existing repository contents have been inspected.
- No existing implementation has been unnecessarily overwritten.

### Phase 1 — Runnable application foundation

**Objective:** Build the first executable version of the application.

Tasks:

- Configure the Python project.
- Establish the package structure.
- Configure dependencies.
- Create the application entry point.
- Create a basic application interface.
- Add an application health check.
- Configure basic logging.
- Establish the initial pytest setup.
- Add a basic automated test.

Expected deliverables:

- Runnable Python application.
- Basic application dashboard or landing page.
- Working package imports.
- Dependency configuration.
- Initial test suite.
- Local setup instructions.

Completion criteria:

- The application starts successfully.
- The main interface loads.
- Core package imports work.
- The health check succeeds.
- Automated tests run successfully.
- A new developer can follow the setup instructions.

**Priority:** Critical.

### Phase 2 — Applicant profile management

**Objective:** Create the applicant information model that will support points calculations.

Tasks:

- Implement the Applicant model.
- Implement partner information where applicable.
- Implement English test records.
- Implement education records.
- Implement employment records.
- Add occupation and visa pathway identifiers.
- Add input validation.
- Support unknown, not applicable and missing information.
- Create a basic applicant profile interface.
- Add profile serialization and loading.

Expected deliverables:

- Applicant data models.
- Validation functions.
- Profile input interface.
- Example applicant records.
- Unit tests.

Completion criteria:

- Applicant information can be entered and validated.
- Invalid data produces understandable errors.
- Unknown values are not automatically treated as negative answers.
- Applicant records can be saved and loaded using the selected storage approach.
- Models are independent of the user interface.

### Phase 3 — Migration rules registry and points calculator

**Objective:** Implement the central rules engine and accurate skilled migration points calculator.

Initial subclasses:

- 189 — Skilled Independent.
- 190 — Skilled Nominated.
- 491 — Skilled Work Regional (Provisional).

Tasks:

- Create the versioned migration rules registry.
- Define structured rule records.
- Record official source URLs.
- Record effective dates.
- Record verification status.
- Implement rule validation.
- Implement the points calculation engine.
- Implement category-level breakdowns.
- Implement explanations for awarded and unawarded points.
- Handle missing and unknown information.
- Add regression tests using verified examples.

Expected deliverables:

- Versioned rules registry.
- Rules validation module.
- Points calculation engine.
- Detailed points breakdown.
- Rules source documentation.
- Unit and integration tests.

Completion criteria:

- Only verified rules are used for official calculation results.
- Each assessment records its rules version.
- Each assessment records its calculation date.
- Every awarded points category has an explanation.
- Historical assessments are not silently changed when rules are updated.
- Results are supported by tests and authoritative sources.

**Critical rule:** Do not invent migration points values, eligibility conditions or effective dates. If a rule cannot be verified, identify it as unverified and exclude it from authoritative calculations.

### Phase 4 — Visa pathway comparison

**Objective:** Compare the supported visa subclasses using the same applicant profile.

Tasks:

- Implement pathway-specific rule handling.
- Compare 189, 190 and 491.
- Display relevant nomination-related points separately.
- Identify differences between pathways.
- Display missing information and unresolved conditions.
- Explain limitations of each comparison.
- Build a pathway comparison interface.

Expected deliverables:

- Visa pathway comparison module.
- Comparison table.
- Applicant-specific pathway summaries.
- Automated tests.

Completion criteria:

- All pathways use the same validated applicant information.
- Pathway-specific differences are clearly displayed.
- Points are calculated using the appropriate rules version.
- Missing information is visible.
- The application does not imply that points alone establish visa eligibility or guarantee an invitation.

### Phase 5 — Historical invitation data

**Objective:** Build a structured dataset of historical skilled migration invitation rounds.

Tasks:

- Identify authoritative historical data sources.
- Create a source registry.
- Preserve original source files.
- Develop data ingestion procedures.
- Normalize invitation records.
- Store subclass, occupation, date and invitation-related fields where available.
- Record missing values.
- Validate data quality.
- Preserve source references and collection dates.
- Distinguish official data from secondary or estimated information.

Expected deliverables:

- Raw historical datasets.
- Processed datasets.
- Data ingestion scripts.
- Data validation reports.
- Source provenance records.
- Historical invitation data module.

Completion criteria:

- Every published historical record has traceable provenance.
- Original source data remains preserved.
- Missing information is not fabricated.
- Conflicting information is flagged.
- Historical records remain separate from simulated records.

### Phase 6 — Historical analysis and dashboards

**Objective:** Turn historical invitation data into useful visual insights.

Tasks:

- Develop historical invitation analysis.
- Display invitation rounds over time.
- Analyze available occupation-level information.
- Analyze points distributions where data supports it.
- Compare invitation rounds.
- Add filters for subclass, occupation and date.
- Build interactive charts and tables.
- Display source and data quality information.

Expected deliverables:

- Historical analysis module.
- Interactive dashboard.
- Invitation trend charts.
- Occupation analysis.
- Data quality indicators.

Completion criteria:

- Dashboard figures match the underlying processed data.
- Filters work correctly.
- Missing data is clearly represented.
- Historical observations are not presented as predictions.
- Charts identify their source and relevant limitations.

### Phase 7 — Hypothetical invitation simulation

**Objective:** Build a simulation environment for testing hypothetical skilled migration invitation scenarios.

Tasks:

- Implement scenario configuration.
- Generate hypothetical applicant pools.
- Configure applicant points distributions.
- Configure occupation distributions.
- Configure invitation capacity.
- Implement applicant ranking.
- Implement tie-handling options.
- Calculate hypothetical invitation thresholds.
- Compare multiple scenarios.
- Record random seeds and algorithm versions.
- Display simulation assumptions and limitations.

Expected deliverables:

- Simulation engine.
- Scenario configuration interface.
- Hypothetical applicant pool generator.
- Selection engine.
- Simulation results dashboard.
- Reproducibility tests.

Completion criteria:

- Simulations are separate from historical records.
- Identical seed and configuration produce reproducible results.
- Tie-handling assumptions are documented.
- Invitation thresholds are labelled hypothetical.
- Results do not claim to predict actual government invitation decisions.
- Historical data is not automatically treated as a complete representation of the applicant pool.

### Phase 8 — Reporting, quality and usability

**Objective:** Improve the application for regular use and reporting.

Tasks:

- Improve dashboard navigation.
- Add applicant assessment summaries.
- Add downloadable reports.
- Improve validation messages.
- Improve error handling.
- Review accessibility and usability.
- Improve logging.
- Review data privacy.
- Conduct regression testing.
- Review performance.

Expected deliverables:

- Improved application interface.
- Applicant assessment reports.
- Export functionality.
- Quality assurance report.
- Updated user documentation.

Completion criteria:

- Users can understand assessment results.
- Reports identify the rules version and calculation date.
- Errors are handled clearly.
- Sensitive applicant information is appropriately protected.
- Critical tests pass.
- No known critical defects remain unresolved.

## 5. Future expansion

These items are outside the initial MVP and should be considered only after the core application is stable.

| Future feature | Description | Priority |
|---|---|---|
| Database persistence | Introduce SQLite or PostgreSQL | Medium |
| User accounts | Secure multi-user access | Medium |
| Cloud hosting | Deploy the application online | Medium |
| Additional visa pathways | Expand beyond 189, 190 and 491 | High |
| State nomination rules | Model individual state and territory requirements | High |
| Employer-sponsored pathways | Add relevant employer-sponsored visa modelling | Medium |
| Automated data ingestion | Collect supported government data automatically | Medium |
| Advanced analytics | Statistical analysis of historical trends | Medium |
| Predictive modelling | Explore validated statistical models | Low |
| API integration | Provide controlled access to calculation results | Low |

Future features must not compromise the accuracy, traceability or reproducibility of the existing system.

## 6. Milestone tracking

### Canonical phase and version sequence

Each development phase is a separate implementation milestone. Release
versions are assigned only after the milestone acceptance criteria pass.

| Phase | Planned version | Deliverable | Status |
|---|---|---|---|
| 0 | 1.0.0 | Documentation and repository preparation | COMPLETED |
| 1 | 1.1.0 | Runnable application foundation | COMPLETED |
| 2 | 1.2.0 | Applicant profile management | COMPLETED |
| 3 | 1.3.0 | Migration rules registry and points calculator | IN_PROGRESS |
| 4 | 1.4.0 | Visa pathway comparison | NOT_STARTED |
| 5 | 1.5.0 | Historical invitation data | NOT_STARTED |
| 6 | 1.6.0 | Historical analysis and dashboards | NOT_STARTED |
| 7 | 1.7.0 | Hypothetical invitation simulation | NOT_STARTED |
| 8 | 1.8.0 | Reporting, quality and usability | NOT_STARTED |

Use the following table to track project progress.

| Milestone | Description | Status |
|---|---|---|
| M0 | Documentation and repository preparation | COMPLETED |
| M1 | Runnable application foundation | COMPLETED |
| M2 | Applicant profile management | COMPLETED |
| M3 | Rules registry and points calculator | IN_PROGRESS |
| M4 | Visa pathway comparison | NOT_STARTED |
| M5 | Historical invitation data | NOT_STARTED |
| M6 | Historical analysis dashboard | NOT_STARTED |
| M7 | Simulation engine | NOT_STARTED |
| M8 | Reporting and quality improvements | NOT_STARTED |

Allowed status values:

- `NOT_STARTED`
- `IN_PROGRESS`
- `BLOCKED`
- `COMPLETED`
- `DEFERRED`

Update these statuses only when supported by actual implementation and test results.

## 7. Definition of done

A development task is considered complete only when:

1. The requested functionality has been implemented.
2. The implementation follows the documented architecture.
3. Input validation is included where required.
4. Relevant automated tests have been added.
5. Existing tests continue to pass.
6. No unrelated functionality has been broken.
7. Relevant documentation has been updated.
8. Migration rules and data sources are traceable where applicable.
9. Limitations and assumptions are documented.
10. The actual files changed and test results are reported.

A feature is not complete merely because code has been written.

## 8. Release gates

Before progressing to a major milestone, verify the following:

**Application foundation gate**
- Application starts.
- Package imports work.
- Initial tests pass.

**Calculation gate**
- Rules have authoritative sources.
- Effective dates are implemented.
- Points calculations are tested.
- Calculation breakdowns are traceable.

**Historical data gate**
- Sources are documented.
- Data quality checks pass.
- Provenance is preserved.

**Simulation gate**
- Simulation assumptions are documented.
- Reproducibility tests pass.
- Historical and simulated data remain separate.

**Release gate**
- Regression tests pass.
- Critical defects are resolved.
- Security and privacy have been reviewed.
- User-facing limitations are documented.

## 9. Dependencies and risks

| Risk | Potential impact | Mitigation |
|---|---|---|
| Incorrect migration rules | Incorrect points calculations | Verify against authoritative sources |
| Outdated rules | Incorrect historical or current results | Use effective dates and versioning |
| Incomplete historical data | Misleading analysis | Record limitations and missing fields |
| Incorrect simulation assumptions | Misleading simulated thresholds | Document assumptions and sensitivity |
| Poor data validation | Unreliable calculations | Use structured models and automated tests |
| Excessive complexity | Delayed working application | Build incrementally |
| Dependency changes | Application instability | Pin and review dependencies |
| Privacy exposure | Disclosure of applicant information | Minimize and protect personal data |

## 10. Prioritisation rules

Development tasks should be prioritised in this order:

1. Correctness of migration rules.
2. Reliability of the points calculator.
3. Applicant data validation.
4. Historical data integrity.
5. Reproducible simulation.
6. Clear user experience.
7. Advanced analytics.
8. Optional integrations and automation.

Do not prioritise attractive dashboards or advanced AI features over the correctness of the underlying data and calculations.

## 11. AI assistant development instructions

Any AI coding assistant working on this repository must follow these rules:

- Read this roadmap and the relevant project documentation before implementation.
- Inspect the actual repository before making changes.
- Work on one phase or clearly defined task at a time.
- Do not attempt to implement the entire project in one large change.
- Preserve existing working functionality.
- Avoid unnecessary dependencies.
- Do not invent migration rules, points values or historical records.
- Do not silently change existing data models or interfaces.
- Add or update tests with every relevant implementation change.
- Run the relevant tests and report the actual results.
- Update documentation when implementation decisions change.
- Do not mark a milestone completed without evidence.

At the end of each task, provide:

1. Summary of completed work.
2. Exact files created.
3. Exact files modified.
4. Dependencies added or changed.
5. Commands executed.
6. Tests passed and failed.
7. Outstanding issues.
8. Recommended next task.

If a task cannot be completed, explain the blocker instead of pretending it succeeded.

## 12. Immediate next development objective

The runnable application, current points assessment, and provisional 2027
comparison are implemented. The next rules-related work should wait for and
verify the delegated 2027 priority-skills criteria and State/Territory group
assignments against their official instruments. Do not guess those details.

Other roadmap work remains separate: strengthen profile validation and
privacy, integrate traceable official invitation-round data, and only then
consider any invitation simulation. Historical invitation data must not be
presented as an individual probability without a validated representative
applicant-pool model.

---

**End of document**