# Changelog

# Australian Immigration Simulator — Changelog

All notable changes to the Australian Immigration Simulator are documented in this file.

The format is inspired by [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), with project-specific categories.

The project follows Semantic Versioning where practical:

- **MAJOR:** Incompatible changes.
- **MINOR:** New functionality that maintains compatibility.
- **PATCH:** Backward-compatible fixes and improvements.

---

## [Unreleased]

Changes currently being planned or developed.

### Added
- Added a multipage Invitation Intelligence dashboard for 2024–2026 published
  SkillSelect rounds, annual/round invitation charts, occupation-score analytics,
  ANZSCO filtering, and applicant-to-history score gaps.
- Added a 46-row provenance-preserving invitation analytics snapshot with a
  source extraction, quality report, and official-page retrieval note.
- Added an immutable rule/data archive under `archive/data/` for source retrieval
  notes, extracted rule snapshots, and SHA-256-addressed raw source files.
- Added `tools/archive_source.py` and the documented central rules update
  workflow in `docs/RULES_UPDATE_WORKFLOW.md`.
- Added the initial Python package configuration and runnable Streamlit entry point.
- Added the first application package status test.
- Added the applicant profile domain model and Streamlit profile form.
- Added applicant profile editing and duplicate-scenario support.
- Added unit coverage for applicant profile validation and serialization.
- Added a verification-gated migration rule repository foundation.
- Added verified Schedule 6D age points with boundary tests and a dashboard result.
- Added verified Schedule 6D English points for Superior, Proficient and Competent proficiency levels.
- Added a guided profile assistant chat alongside the applicant profile form.
- Improved profile chat handling for common qualification wording, unknown answers, and follow-up questions.
- Added a full category-level assessment for current Schedule 6D rules and the scheduled 1 July 2027 reform.
- Added test-specific English proficiency calculation from overall and four component scores, including test-date and test-centre checks.
- Added detailed form inputs for employment, qualifications, partner circumstances, regional study, and subclass nomination.
- Updated guided chat to collect the English test name and an overall/module score set in a single friendly prompt.
- Added focused tests for complete/incomplete points totals, current/reformed scoring, English component thresholds, and score parsing.
- Added subclass distinction and aggregation reconciliation coverage for 189, 190 and 491.
- Added rejection of conflicting active rule conditions with the same category and rules version.
- Added assessment-level rule traceability validation so every awarded rule ID must exist in the effective central catalog.
- Added a verified, date-effective central Schedule 6D rule catalog covering age, English, employment, education, study, partner and nomination rule identifiers.
- Initial Python package configuration and editable project setup.
- Streamlit application entry point and landing page.
- Package-level application health status.
- Initial pytest health check.
- Streamlit applicant assessment form for subclasses 189, 190, and 491.
- Explainable Schedule 6D point breakdown with unknown-input handling.
- Subclass-specific nomination and sponsorship point calculations.
- Invitation outlook that distinguishes the 65-point minimum from invitation probability.
- Choice of current Schedule 6D, enacted 2027 Schedule 6D, or same-profile comparison.
- 2027 point ranges, score deltas, and explicit provisional flags for unpublished criteria.
- Same-profile comparison of subclasses 189, 190, and 491, with nomination/sponsorship points and uncertainty ranges shown separately.
- Added a pending Home Affairs invitation-round source entry, a versioned source registry, provenance-preserving CSV normalization, and persistent quality reports that flag duplicates/conflicts.
- Tests for points boundaries, employment caps, nomination points, and incomplete inputs.

### Changed
- Added ANZSCO occupation code near the start of the points assessment and
  retained it in the session profile for occupation-specific analytics.
- Routed Streamlit point calculations through the centralized, date-effective
  rules engine so UI presentation no longer owns Schedule 6D point values.
- Replaced age/English-only result displays with subclass-specific category breakdowns and an explicitly labelled known subtotal for incomplete profiles.
- Updated user-facing guidance to distinguish points estimates from visa eligibility and invitation predictions.
- Assessment form gathers current and 2027 inputs together so both systems use the same profile.

### Fixed
- Fixed reformed regional-study scoring to use the applicable Schedule 6D category.
- Fixed the chat from intercepting an English score response as a generic points question.
- Unknown future priority-skills status now retains known qualification fallback points.

### Data and Migration Rules
- Added the verified current age points bands and scheduled 1 July 2027 age table.
- Added the verified current English points bands of 20 for Superior and 10 for Proficient, and scheduled reformed bands of 40 and 20.
- Added the enacted 2027 points schedule effective 1 July 2027; the future test is not yet effective and has no pass-mark or invitation-probability calculation.
- Official instrument: [F2026L01742](https://www.legislation.gov.au/F2026L01742/asmade/text).
- Priority-skills criteria and State/Territory group assignments remain unpublished and are not guessed.

### Documentation
- Initial documentation blueprint established.

### Tests
- Central and BI suites pass: 193 tests.
- Central rules adapter, incomplete-range handling, and archive provenance suite:
  186 tests pass.
- Full pytest suite passes: 91 tests.
- Streamlit AppTest renders the expanded form without exceptions.
- Initial pytest suite passes: 1 test.
- All 34 unit and integration tests pass.
- Streamlit AppTest verified incomplete inputs and a completed subclass 190 assessment.
- Streamlit health endpoint verified with HTTP 200.
- All 64 unit and integration tests pass, including current/future rules, score ranges, and Streamlit mode selection.
- Python compilation and `git diff --check` pass.

---

## [1.0.0] — 2026-12-24

### Added
- Initial project documentation blueprint.
- Project README and overview.
- Project charter.
- Project scope definition.
- Functional and non-functional requirements.
- Domain model documentation.
- Migration rules engine specification.
- Simulation engine specification.
- Data source governance documentation.
- Data model documentation.
- Application architecture documentation.
- Testing strategy.
- Development roadmap.
- AI development workflow.
- Architecture and technical decision register.
- Changelog structure.

### Changed
- Initial project structure and development conventions documented.

### Fixed
- No implementation bug fixes recorded.

### Data and Migration Rules
- No migration rules have been recorded as implemented or verified in the application.
- No historical invitation datasets have been recorded as integrated.

### Tests
- No application implementation tests have been recorded.
- Documentation preparation is not considered evidence of application functionality.

---

## 1. Changelog categories

Use these categories when recording project changes.

### Added

For new functionality, modules, interfaces, datasets or documentation.

Examples:

- Added applicant profile validation.
- Added points calculation engine.
- Added historical invitation dashboard.
- Added simulation configuration interface.

### Changed

For modifications to existing functionality or architecture.

Examples:

- Changed applicant profile structure.
- Updated dashboard navigation.
- Improved simulation configuration.
- Changed data storage implementation.

### Fixed

For bug fixes and corrections.

Examples:

- Fixed incorrect date validation.
- Fixed missing applicant information handling.
- Fixed simulation ranking issue.
- Fixed dashboard filtering.

### Data and Migration Rules

For changes involving migration legislation, official points rules, historical invitation information or processed datasets.

Examples:

- Added a verified migration rule.
- Updated a rule effective date.
- Corrected historical invitation data.
- Replaced an outdated source reference.

Always include the relevant source and effective date.

### Security

For security and privacy-related changes.

Examples:

- Improved handling of applicant information.
- Removed exposed credentials.
- Added input validation for uploaded files.
- Improved access control.

### Tests

For important testing changes and verified outcomes.

Examples:

- Added calculator regression tests.
- Added simulation reproducibility tests.
- Improved test coverage.
- Fixed failing integration tests.

---

## 2. Entry requirements

Every meaningful project change should be recorded.

Entries should be:

- Clear and concise.
- Written in past tense.
- Grouped under the appropriate category.
- Focused on user-visible or technically significant changes.
- Supported by actual implementation evidence.

Do not record planned features as completed changes.

Do not claim that migration rules are verified unless verification has actually occurred.

Do not claim tests passed unless they were executed successfully.

## 3. Migration rule change records

Migration rule changes require additional detail.

Use this format:

```text
Rule ID:
[Unique rule identifier]

Change:
[What changed]

Previous value:
[Previous verified value]

New value:
[New verified value]

Effective date:
[Official effective date]

Official source:
[Source URL]

Verification date:
[Date verified]

Rules version:
[Applicable version]

Tests:
[Relevant test results]
```

Preserve previous rule versions.

A new migration rule must not silently alter historical applicant assessments.

## 4. Historical data change records

For historical dataset changes, record:

- Dataset name.
- Source organization.
- Source URL.
- Collection date.
- Data period.
- Records added or modified.
- Validation results.
- Known limitations.

Never present estimated or simulated historical values as official records.

## 5. Release history

Maintain a release history table.

| Version | Date | Description | Status |
|---|---|---|---|
| 1.0.0 | 24 December 2026 | Initial documentation blueprint | Documentation baseline |
| 1.1.0 | To be assigned | Runnable application foundation | Implemented |
| 1.2.0 | To be assigned | Applicant profile management | Implemented |
| 1.3.0 | To be assigned | Rules registry and points calculator | Planned |
| 1.4.0 | To be assigned | Visa pathway comparison | Planned |
| 1.5.0 | To be assigned | Historical invitation data | Planned |
| 1.6.0 | To be assigned | Historical analysis and dashboards | Planned |
| 1.7.0 | To be assigned | Hypothetical invitation simulation | Planned |
| 1.8.0 | To be assigned | Reporting, quality and usability | Planned |

The planned version numbers are indicative, not commitments. Assign actual release versions based on delivered functionality.

## 6. AI assistant instructions

AI assistants must:

1. Check the existing changelog before recording a change.
2. Add entries only for work actually completed.
3. Use the correct category.
4. Include relevant migration sources when applicable.
5. Record important test results accurately.
6. Avoid duplicating entries.
7. Preserve previous release history.
8. Never claim an incomplete feature is finished.

For small documentation-only changes, add a concise entry under `Documentation`.

For substantial releases, group changes under the appropriate version.

## 7. Changelog entry template

Use this template when adding a new release or development entry:

```markdown
## [Version] — YYYY-MM-DD

### Added
- 

### Changed
- 

### Fixed
- 

### Data and Migration Rules
- 

### Security
- 

### Tests
- 

### Documentation
- 
```

Remove empty categories where appropriate.

---

**End of document**
