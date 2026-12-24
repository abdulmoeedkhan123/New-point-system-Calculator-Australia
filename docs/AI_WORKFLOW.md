# AI Workflow

# Australian Immigration Simulator — AI Development Workflow

**Document:** `docs/AI_WORKFLOW.md`  
**Version:** 1.0  
**Last updated:** 24 December 2026  
**Status:** Active project guidance

---

## 1. Purpose

This document establishes the standard workflow for AI coding assistants contributing to the Australian Immigration Simulator.

The objective is to ensure that AI-assisted development is:

- Accurate.
- Incremental.
- Reproducible.
- Testable.
- Maintainable.
- Consistent with project architecture.
- Aligned with official Australian migration information.

AI assistants must treat this repository as an ongoing software engineering project, not as a collection of isolated code-generation tasks.

## 2. Primary instruction

Before changing any code, the AI assistant must:

1. Inspect the repository.
2. Read relevant project documentation.
3. Understand the existing implementation.
4. Identify the requested task.
5. Identify affected modules and dependencies.
6. Define how the change will be tested.
7. Implement only the requested scope.

Do not assume that files, modules or functionality exist simply because they appear in project documentation.

## 3. Documentation reading order

At the beginning of a substantial development task, review the following documents where available:

| Order | Document | Purpose |
|---|---|---|
| 1 | `README.md` | Project overview and setup |
| 2 | `docs/PROJECT_CHARTER.md` | Project objectives |
| 3 | `docs/SCOPE.md` | Included and excluded functionality |
| 4 | `docs/REQUIREMENTS.md` | Functional requirements |
| 5 | `docs/DOMAIN_MODEL.md` | Domain entities |
| 6 | `docs/RULES_ENGINE.md` | Migration rules and calculations |
| 7 | `docs/SIMULATION_ENGINE.md` | Simulation behaviour |
| 8 | `docs/DATA_SOURCES.md` | Source governance |
| 9 | `docs/DATA_MODEL.md` | Data structures |
| 10 | `docs/ARCHITECTURE.md` | Technical architecture |
| 11 | `docs/TEST_PLAN.md` | Testing requirements |
| 12 | `docs/ROADMAP.md` | Development sequence |
| 13 | `docs/AI_WORKFLOW.md` | AI development process |
| 14 | `docs/DECISIONS.md` | Recorded technical decisions |
| 15 | `docs/CHANGELOG.md` | Project change history |

For a small task, read the documents directly relevant to the requested change rather than unnecessarily loading everything.

## 4. Standard development workflow

Every development task should follow this sequence:

### Step 1 — Understand the request

Identify:

- The requested feature or correction.
- The expected outcome.
- Relevant project requirements.
- Affected components.
- Any missing information.
- Potential risks.

If the request is ambiguous in a way that affects implementation, ask one focused clarification question.

### Step 2 — Inspect the repository

Review:

- Existing files.
- Directory structure.
- Python configuration.
- Dependencies.
- Current implementation.
- Existing tests.
- Git changes, if available.

Never overwrite or delete existing work without a clear reason.

### Step 3 — Create an implementation plan

Before substantial changes, provide a concise plan containing:

1. Files to create.
2. Files to modify.
3. Main implementation steps.
4. Dependencies required.
5. Tests to add or update.

Keep the plan proportional to the task.

### Step 4 — Implement incrementally

- Make small, logically related changes.
- Follow existing naming conventions.
- Reuse existing functionality where appropriate.
- Keep business logic separate from UI code.
- Avoid unnecessary abstraction.
- Avoid unrelated refactoring.
- Keep functions and classes focused.

### Step 5 — Test the implementation

Run relevant tests after implementation.

Where applicable:

- Run unit tests.
- Run integration tests.
- Run regression tests.
- Run application startup checks.
- Validate sample inputs.
- Check error handling.

Never claim a test passed unless it was actually executed and passed.

### Step 6 — Review the changes

Check:

- Does the implementation meet the request?
- Does it follow project architecture?
- Are migration rules sourced?
- Are unknown values handled correctly?
- Are existing features preserved?
- Are dependencies justified?
- Are tests adequate?
- Is documentation current?

### Step 7 — Report the result

Provide an implementation summary with:

- Work completed.
- Files created.
- Files modified.
- Dependencies changed.
- Commands executed.
- Test results.
- Known limitations.
- Recommended next task.

## 5. Migration rules accuracy policy

This is one of the most important requirements of the project.

AI assistants must never invent or assume official Australian skilled migration rules.

For migration-related implementation:

1. Identify the relevant official source.
2. Verify the applicable rule.
3. Record its effective date.
4. Record its source URL.
5. Record its verification status.
6. Implement the rule in the central rules registry.
7. Add tests based on verified information.
8. Preserve previous versions.

### Source hierarchy

Use this priority:

1. Australian legislation and legislative instruments.
2. Department of Home Affairs official information.
3. Official Australian government publications.
4. Relevant government assessment and testing authorities.
5. Reputable secondary sources, only where necessary and clearly identified.

Secondary sources must not silently replace official sources.

### Unverified information

If an official rule cannot be confirmed:

- Mark it `UNVERIFIED` or `PENDING`.
- Record what needs verification.
- Do not present it as an official rule.
- Do not use it to produce an authoritative points result.

AI-generated estimates must never be presented as confirmed government policy.

## 6. Coding standards

### Python

- Use clear, descriptive names.
- Follow PEP 8 conventions.
- Add type hints where practical.
- Use docstrings for important public functions and classes.
- Handle exceptions explicitly.
- Avoid duplicated business logic.
- Keep functions reasonably small.
- Use structured validation rather than scattered manual checks.

### Data models

- Use explicit field types.
- Use stable identifiers.
- Use ISO-formatted dates.
- Use timezone-aware timestamps.
- Use integers for points.
- Use appropriate decimal representations for hours and other fractional quantities.
- Distinguish missing, unknown and not-applicable values.
- Preserve source and version information.

### Application interface

- Keep presentation logic separate from calculations.
- Do not put migration points formulas directly into dashboard components.
- Show explanations alongside calculated results.
- Make uncertainty and missing information visible.
- Avoid misleading visual representations.

### Dependencies

Before adding a dependency:

1. Check whether the functionality already exists.
2. Check whether an existing dependency can handle it.
3. Confirm that the new package is necessary.
4. Consider maintenance and security.
5. Document the reason for adding it.

Do not install large frameworks for minor tasks.

## 7. Testing workflow

Every meaningful feature must have appropriate tests.

### Unit tests

Test individual functions and classes.

Examples:

- Applicant validation.
- Rule evaluation.
- Points aggregation.
- Date-based rule selection.
- Data normalization.
- Simulation ranking.

### Integration tests

Test interactions between components.

Examples:

- Applicant profile to points calculator.
- Rules registry to calculator.
- Historical data ingestion to analytics.
- Simulation engine to results processor.

### Regression tests

Protect previously verified behaviour.

Examples:

- Previously tested points calculations.
- Historical assessment results.
- Existing simulation scenarios.
- Data validation rules.

### Test failure policy

If tests fail:

- Identify the actual failure.
- Determine whether the issue is in the code, test or environment.
- Correct the underlying problem.
- Rerun relevant tests.

Never delete a failing test simply to make the test suite pass.

Never modify expected migration points without verifying the underlying official rule.

## 8. Data governance workflow

All migration and historical data must follow the documented data governance process.

```text
Source discovery
      |
      v
Source verification
      |
      v
Raw data preservation
      |
      v
Extraction and normalization
      |
      v
Data validation
      |
      v
Quality review
      |
      v
Processed dataset
      |
      v
Application use
```

AI assistants must:

- Preserve original raw data.
- Avoid silently modifying source records.
- Maintain data provenance.
- Record collection dates.
- Record data quality issues.
- Flag conflicting sources.
- Keep historical and simulated data separate.

## 9. Security and privacy

Applicant information may contain sensitive personal data.

AI assistants must:

- Avoid placing personal applicant data in public repositories.
- Never commit passwords, API keys or access tokens.
- Use environment variables for secrets.
- Avoid logging unnecessary personal information.
- Validate uploaded files.
- Apply appropriate access controls when authentication is introduced.
- Avoid transmitting personal data to external services without an explicitly approved requirement.

Use fictional test applicants in automated tests and example datasets.

## 10. Git and change management

Use small, understandable changes.

Recommended commit message format:

```text
type: short description
```

Suggested types:

- `feat` — new functionality.
- `fix` — bug correction.
- `test` — test additions or changes.
- `docs` — documentation changes.
- `refactor` — code restructuring.
- `chore` — maintenance.

Examples:

```text
feat: add applicant profile validation
fix: correct effective-date rule selection
test: add points calculator regression tests
docs: update migration source requirements
```

AI assistants must not:

- Force-push without explicit authorization.
- Delete branches without authorization.
- Reset user changes without authorization.
- Overwrite unrelated files.
- Commit secrets or private applicant information.

## 11. Working with incomplete information

When required information is unavailable:

1. Identify the missing information.
2. Determine whether a safe implementation can proceed.
3. Use explicit placeholders where appropriate.
4. Mark assumptions clearly.
5. Avoid presenting assumptions as verified facts.
6. Ask for clarification when the missing information materially affects correctness.

For migration calculations, an unknown applicant answer must not automatically become a negative answer.

For simulation, assumptions must be visible and configurable.

## 12. AI task boundaries

AI assistants should work on one clearly defined task at a time.

Examples of suitable tasks:

- Create the initial application entry point.
- Implement the Applicant data model.
- Add English test validation.
- Implement one verified migration rule.
- Add a points breakdown.
- Create a historical data validation function.
- Implement simulation ranking.
- Add one dashboard view.

Avoid asking an AI assistant to build the entire platform in a single change.

A large feature should be divided into smaller implementation tasks with independent tests.

## 13. Definition of successful AI work

A task is successful only when:

- The requested functionality exists.
- The code follows the project architecture.
- Relevant tests have been executed.
- Existing functionality remains intact.
- Migration-related facts are properly sourced.
- Assumptions and limitations are documented.
- The actual changes are clearly reported.

If the implementation is incomplete, report it honestly.

## 14. Standard completion report

Use this template after every substantial development task:

```text
TASK:
[Task name]

STATUS:
[Completed / Partially completed / Blocked]

SUMMARY:
[What was implemented]

FILES CREATED:
[List exact paths]

FILES MODIFIED:
[List exact paths]

DEPENDENCIES:
[Added, removed or changed]

COMMANDS EXECUTED:
[Actual commands]

TEST RESULTS:
[Passed, failed, skipped or not run]

KNOWN ISSUES:
[Outstanding problems]

NEXT RECOMMENDED TASK:
[One specific next task]
```

## 15. Final instruction

The Australian Immigration Simulator must be developed as a reliable software product.

Accuracy, transparent assumptions, traceability and reproducibility take priority over development speed.

Every AI assistant must respect the project documentation, inspect the existing codebase, make controlled changes, run tests and report actual results.

**Do not sacrifice migration accuracy or software reliability to make the application appear more complete than it is.**

---

**End of document**