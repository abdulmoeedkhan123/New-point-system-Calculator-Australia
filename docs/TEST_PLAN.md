# Test Plan
# Testing Strategy and Test Plan

**Project:** Australian Immigration Simulator  
**Document:** Testing Strategy and Test Plan  
**Version:** 1.0  
**Last Updated:** 24 December 2026  
**Status:** Project Standard

---

## 1. Purpose

This document defines the testing strategy for the Australian Immigration Simulator.

The application deals with migration rules, points calculations, historical invitation information and hypothetical simulations. Incorrect results could mislead users.

Testing must therefore prioritise:

- Calculation accuracy.
- Migration rule accuracy.
- Data integrity.
- Historical reproducibility.
- Simulation correctness.
- Input validation.
- Application reliability.
- User experience.

Every important feature must have appropriate tests before it is considered complete.

---

## 2. Testing Principles

### 2.1 Accuracy first

Migration points calculations must produce results consistent with verified rules and their effective dates.

### 2.2 Automated testing

Core business logic must be tested automatically wherever practical.

### 2.3 Independent testing

The points calculator, rules engine and simulation engine must be testable without launching the dashboard.

### 2.4 Reproducibility

The same inputs, rules version and calculation engine version must produce the same assessment.

The same simulation configuration, random seed and algorithm version must produce the same simulation result.

### 2.5 No invented expected results

Expected migration points must come from verified rules and documented test cases.

AI coding assistants must not invent expected points values to make tests pass.

### 2.6 Regression protection

Previously working functionality must continue to work after code changes.

---

## 3. Testing Scope

Testing must cover the following areas.

| Area | Testing objective |
|---|---|
| Applicant profiles | Validate applicant information |
| Migration rules | Verify rule evaluation |
| Points calculator | Verify points totals |
| Visa pathways | Verify subclass-specific behaviour |
| Historical data | Verify source accuracy and integrity |
| Simulation engine | Verify reproducibility and selection |
| Analytics | Verify calculations and aggregations |
| Dashboard | Verify user interactions |
| Data ingestion | Verify imported datasets |
| Security | Protect applicant information |

---

## 4. Testing Levels

### 4.1 Unit testing

Test individual functions and components independently.

Examples:

- Age calculation.
- English category evaluation.
- Employment duration calculation.
- Rule condition evaluation.
- Points aggregation.
- Occupation code validation.
- Simulation ranking.

Unit tests should be fast and isolated.

### 4.2 Integration testing

Test interactions between modules.

Examples:

- Applicant profile to points calculator.
- Points calculator to rules engine.
- Rules engine to source registry.
- Historical data ingestion to analytics.
- Simulation configuration to selection engine.

### 4.3 System testing

Test the complete application.

Examples:

- Launch dashboard.
- Create applicant profile.
- Calculate points.
- Compare visa pathways.
- View historical invitation data.
- Run a simulation.
- Display simulation results.

### 4.4 Regression testing

Run existing tests after changes to:

- Migration rules.
- Points calculations.
- Data models.
- Historical datasets.
- Simulation algorithms.
- Dashboard functionality.

### 4.5 Manual testing

Some user experience and presentation issues require manual review.

Examples:

- Dashboard layout.
- Form usability.
- Chart readability.
- Error messages.
- Mobile or smaller-screen behaviour.

Manual testing complements automated testing; it does not replace it.

---

## 5. Test Directory Structure

Use the existing repository structure:

```text
tests/
├── unit/
├── integration/
└── fixtures/
```

Proposed future organisation:

```text
tests/
├── unit/
│   ├── test_applicant.py
│   ├── test_english.py
│   ├── test_age.py
│   ├── test_employment.py
│   ├── test_rules_engine.py
│   ├── test_points_calculator.py
│   ├── test_validation.py
│   └── test_simulation.py
│
├── integration/
│   ├── test_profile_calculation.py
│   ├── test_rules_integration.py
│   ├── test_data_ingestion.py
│   ├── test_historical_analysis.py
│   └── test_simulation_workflow.py
│
└── fixtures/
    ├── applicants/
    ├── rules/
    ├── occupations/
    ├── invitations/
    └── simulations/
```

These are proposed test files. Create them when the corresponding functionality exists.

Do not create empty test modules simply to match this layout.

---

## 6. Testing Tools

Recommended initial testing tools:

| Tool | Purpose |
|---|---|
| pytest | Main testing framework |
| pytest-cov | Code coverage |
| unittest.mock | Mock external dependencies |
| Pydantic validation | Model validation, if used |
| pandas testing utilities | DataFrame validation, if applicable |

Avoid introducing additional testing dependencies without a clear requirement.

---

## 7. Applicant Profile Tests

Verify that applicant information is stored and validated correctly.

### Required test cases

- Valid applicant profile is accepted.
- Missing optional fields are supported.
- Invalid date of birth is rejected.
- Invalid date formats are rejected.
- Unique applicant identifiers are enforced.
- Applicant records can be updated.
- Historical assessment records remain preserved after profile changes.

### Acceptance criteria

All valid profiles must be accepted, and invalid profile information must produce clear validation errors.

---

## 8. Migration Rules Engine Tests

The rules engine is one of the most important components.

### Required test cases

- Verified rule can be evaluated.
- Unverified rule is not silently treated as verified.
- Pending rule is handled appropriately.
- Expired rule is not applied outside its effective period.
- Superseded rule remains available for historical assessments.
- Correct rules version is selected.
- Missing applicant information produces an unknown result where appropriate.
- Unsupported rule categories are rejected.
- Rule source references are validated.

### Effective-date testing

Test assessments performed:

- Before a rule becomes effective.
- On its effective date.
- During its effective period.
- On its expiry date, where defined.
- After its expiry.

The expected behaviour must follow the documented legal commencement and expiry provisions.

Do not assume that a date boundary is inclusive or exclusive without checking the applicable rule.

---

## 9. Points Calculator Tests

The points calculator requires comprehensive testing.

### 9.1 Category testing

Test each supported category independently:

- Age.
- English language.
- Overseas skilled employment.
- Australian skilled employment.
- Educational qualifications.
- Australian study.
- Specialist education.
- Professional Year.
- Community language.
- Regional study.
- Partner points.
- State or territory nomination.

Only implement categories supported by verified rules.

### 9.2 Boundary testing

For each category, test:

- Values below a threshold.
- Values exactly at a threshold.
- Values above a threshold.
- Missing values.
- Invalid values.
- Values outside supported ranges.

### 9.3 Aggregation testing

Verify that:

- Total points equal the sum of awarded points.
- Unknown categories are not incorrectly counted.
- Not-applicable categories are handled correctly.
- Points are not counted twice.
- Subclass-specific conditions are applied correctly.
- The breakdown explains the total.

### 9.4 Reproducibility testing

Given identical:

- Applicant inputs.
- Assessment date.
- Rules version.
- Calculation engine version.

The calculator must return the same result.

---

## 10. Visa Pathway Tests

Test each supported subclass independently.

### Initial pathways

- 189 Skilled Independent.
- 190 Skilled Nominated.
- 491 Skilled Work Regional (Provisional).

### Required test cases

- Correct subclass identifier.
- Correct pathway description.
- Applicable points rules.
- Subclass-specific conditions.
- Nomination-related conditions.
- Comparison output.
- Unsupported subclass handling.

Do not assume that all subclasses have identical requirements.

---

## 11. Historical Invitation Data Tests

Historical data must remain traceable to published information.

### Required test cases

- Valid invitation round is imported.
- Invalid round date is rejected.
- Duplicate invitation records are detected.
- Missing published fields remain unknown.
- Occupation codes are preserved as strings.
- Source references are retained.
- Unverified records are clearly identified.
- Superseded source records remain traceable.
- Historical records cannot be confused with simulation results.

### Data integrity test

Verify that importing a new dataset does not silently overwrite historical records.

---

## 12. Simulation Engine Tests

Simulation results must be mathematically correct and reproducible.

### 12.1 Applicant generation

Test:

- Configured pool size.
- Valid generated points.
- Supported distribution types.
- Occupation distribution configuration.
- Invalid configuration handling.

### 12.2 Ranking

Test that applicants are ranked by the configured selection criteria.

For the initial points-based method:

- Higher points rank ahead of lower points.
- Equal scores are recognised as ties.
- Invitation capacity is respected according to the selected tie policy.

### 12.3 Tie handling

Test each supported policy:

- Include all applicants tied at the boundary.
- Apply a clearly labelled hypothetical tie-break assumption.
- Report the complete boundary tie group.

The system must not invent or claim an official government tie-breaking procedure.

### 12.4 Reproducibility

Test that identical:

- Scenario configuration.
- Random seed.
- Algorithm version.

Produce identical generated applicants and results.

### 12.5 Historical separation

Verify that:

- Simulated applicants are synthetic.
- Simulated thresholds are labelled hypothetical.
- Simulation results are not inserted into historical invitation tables.

---

## 13. Data Ingestion Tests

Test the ingestion pipeline.

### Required test cases

- Supported file format is accepted.
- Unsupported file format is rejected.
- Missing required columns are reported.
- Incorrect data types are reported.
- Duplicate records are identified.
- Invalid dates are rejected.
- Source metadata is preserved.
- Raw data remains unchanged.
- Processed data includes provenance.
- Failed imports do not corrupt existing datasets.

---

## 14. Analytics Tests

Verify that dashboard analytics are calculated correctly.

Examples:

- Historical invitation round counts.
- Minimum published points scores.
- Occupation-level comparisons.
- Subclass-level comparisons.
- Points distribution summaries.
- Simulation result summaries.

Important:

Historical and simulated datasets must remain separate in all analytical outputs.

Missing values must not be treated as zero unless the metric definition explicitly requires it.

---

## 15. Dashboard Tests

The dashboard must be tested for usability and correct output.

### Required test cases

- Application launches successfully.
- Navigation works.
- Applicant form accepts valid information.
- Invalid form information displays an error.
- Points calculator displays the correct total.
- Points breakdown is visible.
- Missing information is explained.
- Visa comparison displays correct pathway labels.
- Historical invitation charts use historical data.
- Simulation charts are labelled hypothetical.
- Empty datasets display helpful messages.

### Manual checks

Review:

- Layout.
- Text readability.
- Chart labels.
- Table formatting.
- Input controls.
- Error messages.
- Smaller-screen behaviour.

---

## 16. Security and Privacy Tests

Test that:

- Applicant data is not accidentally exposed.
- Secrets are not stored in source code.
- Invalid inputs are handled safely.
- Sensitive data is excluded from logs.
- Public datasets do not contain private applicant information.
- Test fixtures use synthetic data.
- Unauthorised access is restricted if authentication is introduced.

---

## 17. Test Data and Fixtures

All test datasets must be controlled and reproducible.

Use synthetic applicant records wherever possible.

Suggested fixture categories:

### Applicant fixtures

- Minimal applicant profile.
- Complete applicant profile.
- Applicant with partner details.
- Applicant with missing English results.
- Applicant with multiple employment records.
- Applicant with overlapping employment periods.

### Rules fixtures

- Verified rules.
- Pending rules.
- Expired rules.
- Superseded rules.
- Multiple effective-date versions.

### Invitation fixtures

- Complete historical record.
- Missing published values.
- Duplicate record.
- Invalid occupation reference.
- Unverified source.

### Simulation fixtures

- Small applicant pool.
- Equal-score tie group.
- Invitation capacity larger than pool.
- Invitation capacity smaller than pool.
- Reproducible random seed.

Fixtures must not contain fabricated information presented as actual government data.

---

## 18. Test Coverage Targets

Coverage is a quality indicator, not proof of correctness.

Recommended targets:

| Component | Target |
|---|---:|
| Points calculator | 95% |
| Rules engine | 95% |
| Validation | 90% |
| Simulation engine | 90% |
| Data ingestion | 85% |
| Analytics | 85% |
| Dashboard logic | 75% |

Coverage should be measured as the project grows.

Critical calculation and rule paths require additional boundary and regression tests even when line coverage is high.

---

## 19. Continuous Testing Workflow

Every meaningful code change should follow this workflow:

1. Inspect the existing implementation.
2. Identify affected components.
3. Update or create tests.
4. Implement the smallest required change.
5. Run relevant unit tests.
6. Run integration tests.
7. Run the full test suite where practical.
8. Review failures.
9. Fix the underlying issue.
10. Update documentation when necessary.

A change must not be considered complete simply because the application launches.

---

## 20. Test Execution

When pytest is configured, the expected commands are:

Run all tests:

```bash
pytest
```

Run unit tests:

```bash
pytest tests/unit/
```

Run integration tests:

```bash
pytest tests/integration/
```

Measure coverage:

```bash
pytest --cov=immigration_sim --cov-report=term-missing
```

These commands assume the package and pytest configuration are correctly installed.

If the repository uses a different package layout or test configuration, adapt the commands accordingly.

---

## 21. Defect Classification

Use the following severity levels.

| Severity | Meaning | Example |
|---|---|---|
| Critical | Incorrect migration result or serious data exposure | Wrong points total |
| High | Major feature failure | Calculator unavailable |
| Medium | Partial functionality issue | Incorrect chart filter |
| Low | Minor usability issue | Formatting problem |

### Defect workflow

Each defect should record:

- Defect identifier.
- Description.
- Severity.
- Steps to reproduce.
- Expected result.
- Actual result.
- Affected module.
- Resolution.
- Regression test.

Critical and high-severity issues must be resolved before the affected functionality is released.

---

## 22. Release Readiness

Before a version is considered ready:

- [ ] Application starts successfully.
- [ ] Core unit tests pass.
- [ ] Integration tests pass.
- [ ] Points calculation tests pass.
- [ ] Migration rule sources are verified.
- [ ] Historical data is traceable.
- [ ] Simulation reproducibility is confirmed.
- [ ] No critical defects remain.
- [ ] No high-severity unresolved defects affect release functionality.
- [ ] Documentation is updated.
- [ ] Known limitations are disclosed.

---

## 23. AI Assistant Testing Rules

AI coding assistants must:

- Read this document before changing core calculation logic.
- Add tests for new functionality.
- Update tests when requirements change.
- Never remove a failing test simply to make the suite pass.
- Never change expected migration points without verified evidence.
- Never fabricate historical invitation data.
- Test boundary conditions.
- Test missing information.
- Test effective dates.
- Preserve regression coverage.
- Report tests that were not executed.
- Distinguish between passing tests and unverified behaviour.

If a test cannot be run, clearly explain why.

---

## 24. Final Testing Rule

The Australian Immigration Simulator must be tested as a rules-driven application, not merely as a dashboard.

A visually correct result is not necessarily a correct migration result.

**No migration calculation or simulation feature should be considered complete until its logic, assumptions, data and outputs have been tested and can be explained.**

**End of Document**