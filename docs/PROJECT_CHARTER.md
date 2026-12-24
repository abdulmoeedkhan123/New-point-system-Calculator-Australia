# Project Charter
# Project Charter — Australian Immigration Simulator

**Document Version:** 1.0  
**Project Version:** 1.0.0  
**Status:** Approved Baseline  
**Last Updated:** 24 December 2026  
**Document Owner:** Project Owner

---

# 1. Project Identity

## 1.1 Project Name

Australian Immigration Simulator

## 1.2 Project Description

An independent Python-based immigration intelligence and simulation platform focused on Australia's skilled migration system.

The platform combines official immigration legislation, applicant information, historical invitation data, statistical analysis and configurable simulation models.

## 1.3 Project Mission

To develop a transparent, data-driven platform that helps users understand Australia's skilled migration points system, analyse historical invitation outcomes and explore hypothetical migration scenarios.

## 1.4 Long-Term Vision

Build a comprehensive Australian immigration intelligence platform capable of modelling the skilled migration system through interconnected data, rules, applicant profiles and simulation engines.

The long-term platform should provide capabilities beyond a conventional points calculator.

It should help users investigate questions such as:

- How are skilled migration points calculated?
- Which visa pathways apply to a particular applicant profile?
- How have invitation outcomes changed over time?
- Which occupations have received invitations?
- How do applicant characteristics affect their points?
- How might hypothetical changes in applicant pools affect selection?
- How do changes in migration legislation affect previous calculations?
- What happens when an applicant improves their English, employment or qualifications?

The platform must make the underlying methodology visible rather than producing unexplained numerical predictions.

---

# 2. Business Objectives

The project has the following primary objectives.

## BO-001: Accurate Immigration Calculations

Develop a points calculation engine based on verified Australian migration legislation and official government guidance.

## BO-002: Applicant Scenario Planning

Allow users to create multiple applicant profiles and compare possible changes in their circumstances.

## BO-003: Historical Immigration Intelligence

Build a structured historical database of available Australian skilled migration invitation information.

## BO-004: Simulation Capability

Develop configurable simulation models that allow users to explore hypothetical invitation scenarios.

## BO-005: Data Visualisation

Convert complex migration datasets into understandable interactive dashboards.

## BO-006: Long-Term Maintainability

Create a modular application that can be maintained, expanded and modified through documented development processes and AI-assisted coding.

---

# 3. Target Users and Stakeholders

## 3.1 Primary Users

### Skilled Migration Applicants

People interested in understanding their points, comparing visa pathways and exploring possible changes to their applicant profiles.

### Immigration Researchers

People studying historical migration patterns, occupation trends and invitation outcomes.

### Data Analysts

People interested in analysing immigration datasets and developing statistical models.

### Migration Industry Professionals

Professionals who may use the platform for informational research and scenario exploration.

## 3.2 Project Stakeholders

| Stakeholder | Responsibility |
|---|---|
| Project Owner | Defines project direction and approves scope changes |
| AI Coding Assistant | Implements documented requirements and maintains code |
| Data Sources | Supply official migration legislation and published datasets |
| Application Users | Use the platform for analysis and scenario exploration |
| Test Framework | Validates application behaviour and calculations |

The Project Owner has final authority over product scope and feature approval.

AI assistants may recommend architectural or functional improvements but must not independently redefine the project's objectives.

---

# 4. Product Philosophy

The following principles govern all development decisions.

## 4.1 Accuracy Over Convenience

Correct immigration calculations are more important than quickly producing features.

A rule that cannot be verified must not be presented as official.

## 4.2 Transparency Over Black-Box Predictions

Every calculation and simulation should explain how its result was produced.

## 4.3 Historical Reproducibility

A calculation performed under an earlier rule version must remain reproducible even after migration legislation changes.

## 4.4 Data-Driven Development

Where reliable historical data exists, use it for descriptive analysis and model validation.

Do not invent missing data or treat incomplete datasets as comprehensive.

## 4.5 Modular Development

Each major component should have a clearly defined responsibility.

Changes to the dashboard should not require rewriting the points engine.

Changes to official points rules should not require rewriting historical data imports.

## 4.6 Controlled AI Development

AI must follow the documented project specifications and existing architecture.

Every material change should be traceable through documentation, tests and version control.

---

# 5. Core Product Capabilities

The long-term product consists of seven major capabilities.

## 5.1 Applicant Intelligence

Manage applicant profiles and their relevant migration attributes.

Potential attributes include:

- Age
- English language results
- Educational qualifications
- Employment history
- Australian study
- Overseas study
- Partner information
- Skills assessment information
- Occupation
- State nomination
- Other applicable points criteria

The profile engine must distinguish missing information from ineligible or zero-point information.

## 5.2 Rules Intelligence

Maintain structured and version-controlled migration rules.

Each rule must contain its official reference, effective dates, applicability and verification status.

## 5.3 Points Intelligence

Calculate points based on the selected applicant profile, visa pathway and applicable rule version.

Provide a detailed explanation of each scoring decision.

## 5.4 Historical Intelligence

Store and analyse published historical invitation information.

Enable filtering by:

- Invitation date
- Occupation
- ANZSCO code
- Visa subclass
- Points
- Invitation count
- Other available source fields

## 5.5 Simulation Intelligence

Allow users to explore hypothetical applicant pools and selection scenarios.

The simulation engine must separate hypothetical outcomes from actual historical invitation results.

## 5.6 Analytics Intelligence

Generate meaningful visualisations and statistical summaries.

Examples:

- Points distribution charts
- Occupation comparisons
- Invitation history
- Subclass comparisons
- Applicant scenario comparisons
- Historical trend analysis

## 5.7 Reporting Intelligence

Allow users to export calculation results, scenario comparisons and analytical summaries.

Reports must identify their data sources, calculation versions and assumptions.

---

# 6. Project Boundaries

## 6.1 Initial Focus

The initial project focuses on Australia's points-tested General Skilled Migration pathways:

- Subclass 189
- Subclass 190
- Subclass 491

## 6.2 Outside Initial Scope

The following are not part of the initial release:

- Employer-sponsored visa processing.
- Family migration applications.
- Student visa assessment.
- Humanitarian migration.
- Actual visa application lodgement.
- Direct SkillSelect account access.
- Government-system integrations.
- Legal representation or migration advice.
- Guaranteed invitation predictions.

These capabilities require separate approval and documentation.

## 6.3 Future Expansion

Possible future developments include:

- State and territory nomination intelligence.
- Occupation demand analysis.
- Skills assessment authority requirements.
- Additional migration pathways.
- Migration policy change monitoring.
- Advanced statistical analysis.
- Additional historical datasets.

---

# 7. Technical Direction

The application should follow a modular Python architecture.

Initial preferred technologies:

| Area | Technology |
|---|---|
| Language | Python |
| UI | Streamlit |
| Data processing | Pandas |
| Database | SQLite |
| Visualisation | Plotly |
| Validation | Pydantic |
| Testing | Pytest |
| Repository | GitHub |

The application should separate:

1. User interface.
2. Application services.
3. Business and migration logic.
4. Rules and configuration.
5. Data processing.
6. Database access.
7. Testing.

Technical decisions must be recorded in `docs/DECISIONS.md`.

---

# 8. Data Governance

Data is one of the most important assets of this project.

The following requirements are mandatory.

1. Preserve original source files.
2. Never overwrite historical source data.
3. Maintain separate raw and processed datasets.
4. Record dataset retrieval dates.
5. Record source URLs.
6. Track transformations.
7. Validate imported data.
8. Identify missing or incomplete records.
9. Maintain data version information.
10. Avoid committing sensitive applicant information.

Every dataset must have sufficient metadata to establish its origin and limitations.

---

# 9. Legal and Regulatory Governance

Australian migration rules can change.

Therefore, migration rules must be maintained independently of the application interface and must support historical versions.

Before a rule is implemented or modified:

1. Identify the relevant official legislation or government guidance.
2. Confirm the exact legal requirement.
3. Identify the commencement or effective date.
4. Record the official reference.
5. Implement the rule.
6. Add automated tests.
7. Record the change.
8. Preserve the previous rule version.

Unverified rules must be marked provisional.

No AI-generated explanation or secondary website is sufficient by itself to establish a legal points rule.

---

# 10. AI Development Governance

AI assistants are development collaborators, not independent project owners.

They must:

- Read relevant project documentation.
- Respect the approved scope.
- Inspect existing code before editing.
- Follow the documented architecture.
- Avoid unnecessary rewrites.
- Preserve existing working functionality.
- Never invent migration legislation or historical data.
- Write tests for modified functionality.
- Update affected documentation.
- Explain implementation decisions.
- Identify unresolved issues.

If documentation conflicts with existing implementation, AI must report the conflict before making a potentially destructive change.

Detailed instructions are maintained in `docs/AI_WORKFLOW.md`.

---

# 11. Project Success Indicators

The project will be evaluated against the following indicators.

| ID | Success Indicator |
|---|---|
| KPI-001 | Verified and reproducible points calculations |
| KPI-002 | Transparent calculation breakdowns |
| KPI-003 | Version-controlled migration rules |
| KPI-004 | Validated historical datasets |
| KPI-005 | Reproducible simulation results |
| KPI-006 | Useful interactive dashboards |
| KPI-007 | Automated test coverage for critical logic |
| KPI-008 | Maintainable modular architecture |
| KPI-009 | Consistent AI-assisted documentation updates |

These indicators are project quality objectives, not claims that the application already satisfies them.

---

# 12. Change Management

All significant project changes must be documented.

A change may affect:

- Product scope
- Functional requirements
- Architecture
- Database structure
- Migration rules
- Data sources
- Simulation methodology
- User interface
- Testing

When a change is approved:

1. Update the relevant Markdown specification.
2. Identify affected application modules.
3. Identify database and testing implications.
4. Implement the approved change.
5. Update related documentation.
6. Record the change in `CHANGELOG.md`.
7. Record significant technical decisions in `DECISIONS.md`.

---

# 13. Project Charter Approval

This document establishes the baseline direction of the Australian Immigration Simulator.

The Project Owner retains final authority over:

- Product vision.
- Project objectives.
- Scope approval.
- Feature prioritisation.
- Architectural direction.
- Major development decisions.

AI assistants must treat this document as a foundational project specification.

Changes to the project's fundamental objectives require explicit Project Owner approval.

---

**End of Project Charter**