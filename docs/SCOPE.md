# Scope
# Project Scope — Australian Immigration Simulator

**Document:** `docs/SCOPE.md`  
**Version:** 1.0  
**Status:** Approved Baseline  
**Last Updated:** 24 December 2026

---

## 1. Purpose

This document defines the functional and technical boundaries of the Australian Immigration Simulator.

It establishes:

- What the application must deliver.
- Which skilled migration pathways are supported.
- Which applicant details are required.
- What the points calculator must calculate.
- How historical invitation rounds will be analysed.
- How hypothetical invitation simulations will operate.
- What is excluded from the initial release.
- How future scope changes will be managed.

All development tasks and AI-assisted code changes must follow this document unless an approved scope change is recorded.

---

## 2. Product Scope

The Australian Immigration Simulator will be a Python-based application that helps users understand and explore Australia's skilled migration points system.

The application will combine:

1. Applicant profile management.
2. Skilled migration points calculation.
3. Visa pathway comparison.
4. Historical invitation round analysis.
5. Hypothetical invitation pool simulation.
6. Interactive dashboards and reporting.

The product is intended to support all eligible users who want to explore Australia's points-tested skilled migration pathways.

### Initial supported visa subclasses

| Visa subclass | Pathway |
|---|---|
| Subclass 189 | Skilled Independent |
| Subclass 190 | Skilled Nominated |
| Subclass 491 | Skilled Work Regional (Provisional) |

Other migration pathways may be added in future versions.

---

## 3. Delivery Strategy

The project will be developed incrementally.

The complete MVP will contain the capabilities described in this document, but they do not all need to be implemented in the first development iteration.

| Stage | Deliverable | Priority |
|---|---|---|
| Stage 1 | Applicant profile and points calculator | Critical |
| Stage 2 | Visa subclass comparison | Critical |
| Stage 3 | Historical invitation data management | High |
| Stage 4 | Invitation analysis and dashboard | High |
| Stage 5 | Hypothetical invitation simulation | High |
| Stage 6 | Advanced reporting and scenario comparison | Medium |

Each stage must produce a runnable and testable application.

---

## 4. Applicant Profile Management

### 4.1 Objective

Users must be able to enter and maintain a skilled migration applicant profile.

The profile will be used by the points calculator and simulation engine.

### 4.2 Applicant information

The application should support the following categories.

**Personal details**
- Age or date of birth.
- Marital or relationship status.
- Partner-related eligibility information where relevant.

**English language**
- English test type.
- Test date.
- Individual component scores.
- Recognised English proficiency category.
- Relevant test validity information.

**Education**
- Highest qualification.
- Qualification level.
- Country of qualification.
- Australian or overseas qualification.
- Australian study information.
- Specialist education information where applicable.

**Employment**
- Australian skilled employment.
- Overseas skilled employment.
- Employment duration.
- Employment occupation.
- Relevant employment dates.
- Whether employment meets the applicable skilled employment requirements.

**Other potential points factors**
- Professional Year.
- Credentialled community language.
- Regional study.
- Partner skills and qualifications.
- Other recognised points factors.

### 4.3 Profile requirements

The application must:

- Validate required fields.
- Allow incomplete profiles to be saved where practical.
- Identify missing information.
- Distinguish user-entered facts from calculated results.
- Allow profiles to be edited.
- Support multiple applicant scenarios.
- Display assumptions used in calculations.

Sensitive personal information should not be collected unless it is necessary for a defined application feature.

---

## 5. Points Calculator

### 5.1 Objective

Calculate an applicant's points score using the applicable official points test for supported visa pathways.

### 5.2 Initial requirements

The calculator must:

- Calculate points from applicant information.
- Apply the relevant rules to each supported pathway.
- Show the total score.
- Show a breakdown by points category.
- Explain why points were awarded or not awarded.
- Identify missing or invalid information.
- Display assumptions and eligibility limitations.
- Allow applicants to change details and recalculate.
- Support comparison between different applicant scenarios.

### 5.3 Rules accuracy

Points must not be hardcoded throughout the application.

All points values, eligibility conditions and relevant dates must be maintained in a centralised, version-controlled rules engine.

Each rule must include, where applicable:

- Rule identifier.
- Description.
- Points value.
- Eligibility conditions.
- Effective start date.
- Effective end date.
- Official source.
- Verification status.
- Last reviewed date.

The application must use the correct rules version for the relevant calculation date.

Unverified rules must not be presented as confirmed official rules.

### 5.4 Important distinction

The points calculator estimates points under the applicable points test.

It does not independently establish that an applicant:

- Meets every visa eligibility requirement.
- Has a valid skills assessment.
- Has an eligible occupation.
- Meets state or territory nomination requirements.
- Will receive an invitation.
- Will receive a visa grant.

These matters must be clearly distinguished in the interface.

---

## 6. Visa Pathway Comparison

### 6.1 Objective

Allow users to compare their profile across subclasses 189, 190 and 491.

### 6.2 Required functionality

The application should display:

- Points applicable to each pathway.
- Relevant nomination or sponsorship considerations.
- Differences in pathway requirements.
- Additional assumptions used in each calculation.
- Areas requiring further verification.

The application must not assume that a person automatically qualifies for nomination simply because they have sufficient points.

### 6.3 Scope limitation

Comprehensive state and territory nomination eligibility is not included in the initial MVP.

Detailed state nomination rules may be introduced as a separate future module.

---

## 7. Historical Invitation Data

### 7.1 Objective

Create a structured database of historical skilled migration invitation rounds.

The system should allow users to explore historical invitation activity and compare invitation outcomes over time.

### 7.2 Data fields

Where officially published, historical records should include:

- Invitation round date.
- Visa subclass.
- Occupation code.
- Occupation name.
- Minimum points score.
- Number of invitations.
- Relevant invitation categories.
- Official source URL.
- Source publication date.
- Data collection date.
- Data verification status.

Fields not published by an official source must remain unknown rather than being invented or inferred as confirmed facts.

### 7.3 Historical analysis

Users should be able to:

- Filter by visa subclass.
- Filter by occupation.
- Filter by invitation date.
- Compare minimum invitation scores.
- View invitation trends.
- Compare different invitation rounds.
- Identify gaps in available historical data.
- View the source of each record.

### 7.4 Data integrity

Historical records must retain their source references.

The system must distinguish between:

1. Officially published data.
2. Data transcribed from official publications.
3. Data obtained from secondary sources.
4. Estimated or simulated data.

These categories must never be mixed without clear labelling.

---

## 8. Hypothetical Invitation Simulation

### 8.1 Objective

Create a simulation engine that allows users to explore how hypothetical invitation rounds might operate under different assumptions.

This is a modelling feature, not an official prediction service.

### 8.2 Simulation inputs

The simulation engine should support:

- Applicant pool size.
- Applicant points distribution.
- Visa subclass.
- Occupation distribution.
- Invitation allocation.
- Minimum points assumptions.
- Invitation selection assumptions.
- Scenario-specific parameters.

### 8.3 Simulation outputs

The application should display:

- Simulated invitation outcomes.
- Simulated minimum points score.
- Number of applicants selected.
- Number of applicants not selected.
- Results grouped by occupation where applicable.
- Comparison between simulation scenarios.
- Differences between simulated and historical results.

### 8.4 Simulation rules

The engine must:

- Clearly identify simulated data.
- Keep simulated records separate from historical records.
- Allow users to modify assumptions.
- Record simulation parameters.
- Support reproducible runs using a recorded random seed.
- Avoid presenting simulated outcomes as actual Department of Home Affairs decisions.

### 8.5 Probability and prediction limitations

The MVP must not claim to calculate an applicant's real invitation probability unless a statistically validated methodology and suitable data are developed and documented.

A simulated outcome is not a guarantee of receiving an invitation.

Historical minimum scores must not automatically be treated as future invitation thresholds.

---

## 9. Dashboard and Reporting

### 9.1 Objective

Provide a clear visual interface for understanding applicant points and migration invitation trends.

### 9.2 Initial dashboard components

**Applicant dashboard**
- Applicant profile summary.
- Total points.
- Points breakdown.
- Supported pathway comparison.
- Missing information warnings.

**Historical invitation dashboard**
- Invitation rounds over time.
- Minimum points trends.
- Occupation comparisons.
- Invitation counts where available.
- Filters by subclass and occupation.

**Simulation dashboard**
- Simulation configuration.
- Applicant pool overview.
- Simulated selection outcomes.
- Scenario comparison.
- Assumptions and limitations.

### 9.3 Reporting

The application should eventually support downloadable reports containing:

- Applicant profile summary.
- Points calculation.
- Calculation date and rules version.
- Historical comparison.
- Simulation assumptions and outcomes.
- Important disclaimers.

---

## 10. Data Management Scope

### 10.1 Data categories

The project will maintain separate data categories:

| Data category | Purpose |
|---|---|
| Raw data | Original downloaded or collected source data |
| Processed data | Cleaned and standardised records |
| Rules data | Versioned official points and eligibility rules |
| Historical data | Published invitation round records |
| Applicant data | User-entered profile information |
| Simulation data | Generated hypothetical applicant pools and results |

### 10.2 Data management requirements

- Preserve original source data.
- Avoid modifying raw records directly.
- Document processing operations.
- Validate data before using it in calculations.
- Record data provenance.
- Separate official and simulated records.
- Maintain reproducible data processing.
- Handle missing information explicitly.

### 10.3 Data sources

Official Australian Government sources should be prioritised.

The Department of Home Affairs and relevant government agencies should be used to verify migration rules and published invitation information.

Secondary sources may support research but must not override official information without documented justification.

---

## 11. Explicitly Out of Scope for the Initial MVP

The following features are excluded from the initial MVP unless separately approved.

### 11.1 Complex migration eligibility

- Complete visa eligibility assessment.
- Automated legal advice.
- Full assessment of every occupation list.
- Complete state and territory nomination eligibility.
- Detailed skills assessment decision-making.
- Automated assessment of employment evidence.
- Automated assessment of qualification equivalency.
- Guaranteeing eligibility for a visa.

### 11.2 Application submission

- Submitting an Expression of Interest.
- Submitting a SkillSelect application.
- Submitting a visa application.
- Contacting government departments on behalf of users.
- Paying government fees.
- Making decisions on behalf of applicants.

### 11.3 External integrations

The initial MVP will not require:

- Direct SkillSelect integration.
- Government account integration.
- Migration agent CRM integration.
- Payment gateway integration.
- Automated access to private government records.

### 11.4 Advanced predictive systems

- Official invitation forecasting.
- Guaranteed invitation probability.
- Machine-learning predictions without validated data.
- Automated recommendations claiming a guaranteed migration outcome.

These features may be reconsidered after the underlying data and modelling methodology are validated.

---

## 12. Future Expansion

The architecture should allow future development without requiring a complete rewrite.

Potential future modules include:

| Module | Description |
|---|---|
| State nomination engine | State-specific nomination requirements |
| Occupation intelligence | Occupation list monitoring and historical analysis |
| Skills assessment guide | Assessment authority and occupation guidance |
| Rule change monitor | Tracking official migration rule changes |
| Advanced simulation | More sophisticated applicant pool modelling |
| Statistical forecasting | Validated statistical analysis of invitation trends |
| Migration agent workspace | Tools for managing multiple applicant profiles |
| User accounts | Secure user registration and saved profiles |
| Data automation | Scheduled collection and validation of official data |
| Report generator | Detailed applicant and scenario reports |

Future modules must have their own requirements and acceptance criteria before implementation.

---

## 13. Scope Priorities

Every feature must be classified using the following priorities.

| Priority | Meaning |
|---|---|
| P0 — Critical | Required for the MVP to function correctly |
| P1 — High | Important for completing the MVP |
| P2 — Medium | Valuable enhancement |
| P3 — Future | Not required for the current release |

A feature must not be treated as approved merely because it appears in the future expansion list.

---

## 14. Scope Change Management

Any proposed scope change must be documented before implementation.

The change request should include:

1. Change title.
2. Description.
3. Reason for the change.
4. Affected application modules.
5. Data implications.
6. Legal or regulatory implications.
7. Testing requirements.
8. Impact on the roadmap.
9. Approval status.

Approved changes must update the relevant documentation.

The README, requirements, architecture, roadmap and other affected documents must remain consistent.

---

## 15. Scope Acceptance Criteria

The MVP scope will be considered implemented when:

- Users can create and edit applicant profiles.
- The application calculates points using verified, versioned rules.
- Users can compare the supported visa subclasses.
- Historical invitation records can be stored and analysed.
- Historical data can be filtered by available fields.

Users can run hypothetical invitation simulations.

Simulation outputs are clearly distinguished from historical data.

The dashboard presents the main applicant, historical and simulation information.

The application displays relevant sources, assumptions and limitations.

Automated tests cover important calculation and simulation behaviour.

A feature is not complete merely because its interface exists. Its underlying logic must also work and be tested.

16. Legal and Accuracy Disclaimer

The Australian Immigration Simulator is an informational and educational software project.

It does not provide legal advice, migration agent services or official government decisions.

Migration laws, points requirements, occupation lists and invitation arrangements can change.

Users must independently verify current requirements through official Australian Government sources or obtain advice from an appropriately registered migration professional.

No points score, historical comparison or simulated outcome guarantees an invitation or visa grant.

17. Scope Governance

This document is the baseline reference for deciding whether a feature belongs in the Australian Immigration Simulator.

When implementing new functionality, developers and AI coding assistants must:

Check whether the requested functionality is within this scope.

Identify the affected modules.

Check the relevant requirements and architecture documents.

Avoid silently expanding the MVP.

Record approved changes.

Update tests and documentation.

Core principle: Build a reliable, transparent and testable skilled migration simulator before expanding into complex migration assessment and prediction features.
