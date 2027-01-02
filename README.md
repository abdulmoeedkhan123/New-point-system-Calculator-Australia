# Australian Immigration Simulator

**Project:** Australian Immigration Simulator  
**Version:** 1.0.0  
**Status:** Initial Development  
**Language:** Python  
**Market:** Australia  
**Development Approach:** Documentation-First, Modular Architecture

---

## 1. Overview

The Australian Immigration Simulator is a Python-based application designed to analyse, calculate and simulate Australia's skilled migration points system.

The project aims to develop an immigration intelligence platform that combines official migration legislation, applicant profiles, historical invitation-round data, configurable simulation models and interactive analytics.

The application will allow users to:

- Calculate Australian skilled migration points.
- Evaluate applicant profiles against supported visa pathways.
- Compare different applicant scenarios.
- Analyse historical SkillSelect invitation rounds.
- Explore occupation-specific invitation trends.
- Simulate hypothetical invitation scenarios.
- Understand the impact of changes in migration rules and applicant circumstances.
- Visualise immigration data through interactive dashboards.

Point values and effective dates are maintained in the centralized, versioned
rule catalog under `src/immigration_sim/rules/`. The Streamlit layer translates
form answers and displays results; it does not define migration point values.
Official retrieval notes and archived rule snapshots are stored under
`archive/data/`. Follow `docs/RULES_UPDATE_WORKFLOW.md` for future rule updates.

The primary objective is to build a reliable, transparent and reproducible platform that can evolve as Australian immigration policies and data change.

## 2. Project Vision

Develop a comprehensive Australian immigration intelligence platform that combines:

1. **Immigration Rules Intelligence** – Version-controlled official migration rules and points calculations.
2. **Applicant Intelligence** – Applicant profiles, points breakdowns and pathway comparisons.
3. **Historical Data Intelligence** – Historical invitation rounds, occupation data and migration trends.
4. **Simulation Intelligence** – Hypothetical applicant pools and invitation selection scenarios.
5. **Analytics Intelligence** – Interactive dashboards, comparisons and data visualisations.

The system must prioritise accuracy, explainability, data integrity and long-term maintainability.

## 3. Initial Project Scope

The first release focuses on Australia's General Skilled Migration (GSM) points-tested visa pathways.

### Supported visa subclasses

| Subclass | Visa |
|---|---|
| 189 | Skilled Independent |
| 190 | Skilled Nominated |
| 491 | Skilled Work Regional |

### MVP features

**A. Applicant Profile**

Users can enter and manage applicant information, including relevant age, English, employment, education and partner-related details.

**B. Points Calculator**

Calculate points using verified official rules and display a detailed breakdown explaining how each score was determined.

**C. Visa Comparison**

Compare applicant profiles across supported visa subclasses and identify pathway-specific differences.

**D. Historical Invitation Analysis**

Import and analyse available official invitation-round datasets, including occupation, points, dates and invitation counts where published.

**E. Immigration Simulation**

Run hypothetical scenarios using configurable candidate pools and clearly documented selection assumptions.

**F. Analytics Dashboard**

Display interactive charts, historical trends, occupation comparisons, points distributions and simulation results.

## 4. Long-Term Product Expansion

The following capabilities are potential future developments and are not automatically included in the MVP.

- State and territory nomination intelligence.
- Occupation demand analysis.
- Skills assessment requirements.
- State-specific eligibility analysis.
- Migration policy change tracking.
- Additional Australian visa categories.
- Advanced statistical modelling.
- Applicant competitiveness analysis.
- Historical policy impact analysis.
- Advanced forecasting, subject to sufficient validated data.

All scope expansions require explicit approval and corresponding documentation updates.

## 5. Core Application Modules

The application must follow a modular architecture.

| Module | Responsibility |
|---|---|
| Applicant Profile Engine | Applicant information and validation |
| Points Calculation Engine | Official points rules and calculations |
| Visa Pathway Engine | Subclass-specific conditions |
| Historical Data Engine | Importing and managing invitation data |
| Simulation Engine | Hypothetical selection and applicant-pool modelling |
| Analytics Engine | Statistical analysis and data processing |
| Dashboard | User interface and visualisations |
| Rules Management | Versioned migration rules and source references |

Each module should have clearly defined responsibilities and interfaces.

The user interface must not contain core immigration calculation logic.

## 6. Technology Stack

The initial proposed technology stack is:

| Component | Technology |
|---|---|
| Programming | Python |
| Frontend | Streamlit |
| Data processing | Pandas |
| Database | SQLite |
| Visualisation | Plotly |
| Data validation | Pydantic |
| Testing | Pytest |
| Version control | Git and GitHub |
| Future deployment | Cloud infrastructure |

Technology changes must be documented in `docs/DECISIONS.md`.

## 7. Data and Official Sources

The project must prioritise authoritative Australian Government sources.

### Primary sources

1. Department of Home Affairs.
2. Federal Register of Legislation.
3. Official SkillSelect invitation-round publications.
4. Australian state and territory government migration publications.

Secondary sources may assist research but must not independently establish legal rules.

### Data governance requirements

Every implemented migration rule must include:

- Unique rule identifier.
- Rule description.
- Official source and URL.
- Effective date.
- Last verification date.
- Verification status.
- Associated test cases.

Every imported dataset must retain its original source, retrieval date and data provenance.

Never fabricate missing data or assume historical invitation outcomes represent future outcomes.

## 8. Accuracy and Simulation Principles

The application must distinguish between:

**Official Rules:** Legal requirements and points criteria supported by authoritative sources.

**Historical Facts:** Published invitation-round information and verified historical records.

**Derived Analytics:** Statistics calculated from available historical datasets.

**Hypothetical Simulations:** Results generated using configurable assumptions and simulated applicant pools.

These four categories must never be presented as interchangeable.

Simulation outputs must disclose their methodology, assumptions, data coverage and limitations.

The application must not promise invitations or present hypothetical results as official government decisions.

## 9. Software Development Principles

All development must follow these principles:

### Modularity
Keep application modules independent wherever practical.

### Accuracy
Implement migration rules only after official verification.

### Explainability
Every points calculation must provide a transparent breakdown.

### Reproducibility
Historical calculations must remain reproducible using their original rule versions.

### Data Integrity
Preserve raw source datasets and separate them from processed data.

### Testability
Every important calculation and data transformation must have automated tests.

### Maintainability
Use clean code, consistent naming, documentation and controlled changes.

### Scalability
Design the architecture to support additional visa pathways and datasets without requiring a complete rewrite.

## 10. Repository Structure

The project follows this repository structure:

```text
australian-immigration-simulator/
│
├── README.md
│
├── app/
│   └── Application entry points and UI
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│   ├── PROJECT_CHARTER.md
│   ├── SCOPE.md
│   ├── REQUIREMENTS.md
│   ├── DOMAIN_MODEL.md
│   ├── RULES_ENGINE.md
│   ├── SIMULATION_ENGINE.md
│   ├── DATA_SOURCES.md
│   ├── DATA_MODEL.md
│   ├── ARCHITECTURE.md
│   ├── TEST_PLAN.md
│   ├── ROADMAP.md
│   ├── AI_WORKFLOW.md
│   ├── DECISIONS.md
│   └── CHANGELOG.md
│
├── src/
│   └── immigration_sim/
│
└── tests/
    ├── unit/
    ├── integration/
    └── fixtures/
```

This structure may evolve through documented architecture decisions.

## 10.1 Local Setup

From the repository root, create a virtual environment and install the project:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --editable ".[test]"
```

Start the initial Streamlit dashboard:

```bash
python -m streamlit run app/main.py
```

Run the test suite:

```bash
python -m pytest
```

## 11. AI-Assisted Development

AI coding assistants are expected to play an important role in developing and maintaining this project.

The Markdown files inside `docs/` form the primary project specification.

Before implementing changes, AI assistants must:

1. Read `README.md` and `docs/AI_WORKFLOW.md`.
2. Review relevant project documentation.
3. Inspect the existing code and architecture.
4. Identify affected requirements and modules.
5. Explain any conflicts between documentation and implementation.
6. Implement only the approved changes.
7. Add or update relevant tests.
8. Update affected documentation.
9. Record significant decisions and changes.

AI assistants must never invent immigration rules, fabricate official data or silently expand the project scope.

See `docs/AI_WORKFLOW.md` for the complete development protocol.

## 12. Project Roadmap

Development will proceed in controlled phases.

| Phase | Description |
|---|---|
| 0 | Documentation and project foundation |
| 1 | Runnable application foundation |
| 2 | Applicant profile management |
| 3 | Migration rules registry and points calculator |
| 4 | Visa pathway comparison |
| 5 | Historical invitation data |
| 6 | Historical analysis dashboard |
| 7 | Invitation simulation engine |
| 8 | Reporting, quality and usability |

Each phase must have defined requirements, implementation tasks and acceptance criteria.

## 13. Legal Disclaimer

The Australian Immigration Simulator is an independent informational and analytical software project.

It is not affiliated with or endorsed by the Australian Government, Department of Home Affairs or SkillSelect.

Its calculations and simulations do not constitute migration advice, establish legal eligibility or guarantee an invitation or visa grant.

Users must verify current requirements against official government sources and seek appropriately qualified migration advice where necessary.

## 14. Project Success Criteria

The project will be considered successful when it can:

- Calculate skilled migration points using verified, versioned rules.
- Explain every awarded and unavailable point.
- Compare supported visa pathways.
- Analyse historical invitation-round data.
- Run reproducible hypothetical simulations.
- Generate meaningful interactive dashboards.
- Incorporate changes in migration legislation without corrupting historical calculations.
- Support long-term development through AI-assisted documentation and controlled implementation.

---

**Project principle: Build an accurate, explainable and reproducible Australian immigration intelligence platform, one independently testable module at a time.**

---

## 15. Local Development

### Requirements

- Python 3.11 or newer

### Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

### Run the application

```bash
streamlit run app/main.py
```

Open the local URL shown by Streamlit.

The assessment form lets users select the current Schedule 6D, the enacted 2027
Schedule 6D, or a same-profile comparison. It displays category-level point
breakdowns and ranges for unknown answers. The 2027 test takes effect on
1 July 2027; unpublished priority-skills criteria and State/Territory group
assignments are identified as unresolved scenario inputs. The estimate does
not validate documents, determine full visa eligibility, or predict invitation
or permanent-residency outcomes.

The multipage Streamlit dashboard also includes an **Invitation Analytics** page
for published 2024–2026 SkillSelect invitation rounds. It provides federal 189
and family-sponsored 491 invitation totals, occupation-specific published
minimum scores, ANZSCO filtering, annual/round trend charts, and an arithmetic
comparison to the applicant's known subtotal. Historical outcomes are
descriptive and are not invitation predictions.

Enter the six-digit ANZSCO occupation code near the start of the points form.
Occupation context matters because Home Affairs varies invitation rounds by
economic need, occupation ceilings, applications on hand, EOI ranking, and
policy priorities.

### Run tests

```bash
python -m pytest
```