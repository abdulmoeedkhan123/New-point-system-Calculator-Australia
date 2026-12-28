# Rules Engine
# Migration Rules Engine — Australian Immigration Simulator

**Document:** `docs/RULES_ENGINE.md`  
**Version:** 1.1

**Status:** Approved Baseline

**Last Updated:** 28 December 2026

---

## 1. Purpose

The Rules Engine is responsible for managing and applying Australian skilled migration points rules.

It is the authoritative internal source of calculation logic used by the application.

The Rules Engine must ensure that:

- Points are calculated consistently.
- Rules are based on verified official information.
- Historical rules can be preserved.
- Rule changes can be introduced without rewriting calculation logic.
- Each assessment can be traced to the rules used.
- Unverified information is never presented as confirmed.

The Rules Engine must remain independent of the user interface, dashboard and simulation engine.

---

## 2. Supported Visa Subclasses

The initial Rules Engine must support:

| Subclass | Visa pathway |
|---|---|
| 189 | Skilled Independent |
| 190 | Skilled Nominated |
| 491 | Skilled Work Regional (Provisional) |

The application must support subclass-specific conditions where applicable.

Rules must not be assumed to be identical across all three pathways.

---

## 3. Rules Engine Architecture

The Rules Engine should contain five logical components.

### 3.1 Rule Repository

Stores migration rules and their associated metadata.

Responsibilities:

- Store points values.
- Store eligibility conditions.
- Store effective dates.
- Store official sources.
- Store verification status.
- Retrieve rules for a requested assessment date.

### 3.2 Rule Validator

Checks whether rule definitions are internally consistent.

Responsibilities:

- Validate required fields.
- Check effective dates.
- Detect conflicting rules.
- Check source references.
- Validate supported rule categories.
- Identify unverified rules.

### 3.3 Rule Evaluator

Evaluates applicant information against applicable migration rules.

Responsibilities:

- Read applicant attributes.
- Evaluate eligibility conditions.
- Determine whether a rule applies.
- Calculate points awarded.
- Return explanations.

### 3.4 Points Aggregator

Combines applicable points into an assessment result.

Responsibilities:

- Calculate category totals.
- Calculate overall points.
- Apply applicable constraints.
- Detect incomplete assessments.
- Produce a structured points breakdown.

### 3.5 Rule Version Manager

Manages changes to migration rules over time.

Responsibilities:

- Maintain rule versions.
- Preserve historical versions.
- Identify effective dates.
- Record changes.
- Support historical recalculation where appropriate.

---

## 4. Rule Categories

The assessment engine currently returns a category-by-category result for the
following Schedule 6D categories. Subclass-specific and date-effective rules
determine which categories apply.

| Category | Description |
|---|---|
| AGE | Applicant age |
| ENGLISH | English language proficiency |
| OVERSEAS_EMPLOYMENT | Overseas skilled employment |
| AUSTRALIAN_EMPLOYMENT | Australian skilled employment |
| EDUCATION | Educational qualifications |
| AUSTRALIAN_STUDY | Australian study requirements |
| SPECIALIST_EDUCATION | Recognised specialist educational qualifications |
| PROFESSIONAL_YEAR | Recognised Professional Year |
| COMMUNITY_LANGUAGE | Credentialled community language |
| REGIONAL_STUDY | Eligible regional study |
| PARTNER | Partner-related points |
| NOMINATION | Applicable nomination-related points |

Each category must have its own evaluation logic where necessary.

### 4.1 Supported rule sets and English evidence

- Current Schedule 6D rules are covered from 16 December 2026 through
  30 June 2027 ([Migration Regulations 1994, compilation C296](https://www.legislation.gov.au/F1996B03551/2026-12-16/2026-12-16/text/original/epub/OEBPS/document_3/document_3.html)).
- The Points Test Reform Regulations 2026 apply to visa applications made on
  or after 1 July 2027 ([F2026L01742](https://www.legislation.gov.au/F2026L01742/asmade/2026-12-15/text/original/epub/OEBPS/document_1/document_1.html)).
- Unknown applicable information makes the assessment incomplete. The known
  subtotal must not be presented as a total.
- English proficiency is inferred from the four listening, reading, writing
  and speaking scores. The applicant's overall test score is recorded for
  reference but does not determine the points band.
- English score thresholds vary by test and by whether the test was taken
  before or on/after 7 August 2025. The calculator also checks test date,
  secure test-centre status, TOEFL registration and the historical Cambridge
  paper-test requirement.
- The English threshold table is based on Home Affairs' [competent](https://immi.homeaffairs.gov.au/help-support/meeting-our-requirements/english-language/competent-english),
  [proficient](https://immi.homeaffairs.gov.au/help-support/meeting-our-requirements/english-language/proficient-english)
  and [superior](https://immi.homeaffairs.gov.au/help-support/meeting-our-requirements/english-language/superior-english)
  English pages. Test validity can depend on the visa subclass; users should
  check the applicable visa evidence requirements.
- Applicant-entered evidence and occupation/qualification claims are not
  independently verified by this application.

---

## 5. Rule Data Structure

Every migration rule must follow a standard structure.

### 5.1 Required fields

| Field | Description |
|---|---|
| rule_id | Unique rule identifier |
| rule_name | Human-readable name |
| category | Rule category |
| description | Explanation of rule |
| points_value | Points awarded, where applicable |
| condition_definition | Structured evaluation conditions |
| effective_from | Start date |
| effective_to | End date, if applicable |
| source_url | Official source |
| verification_status | Verification state |
| last_reviewed | Last review date |
| rules_version | Associated rules version |

### 5.2 Example rule structure

The following is an illustrative structure, not a confirmed migration rule or points value.

```json
{
  "rule_id": "AGE_EXAMPLE_001",
  "rule_name": "Illustrative age category",
  "category": "AGE",
  "description": "Example age-based rule structure",
  "points_value": null,
  "condition_definition": {
    "field": "age",
    "operator": "between",
    "minimum": null,
    "maximum": null
  },
  "effective_from": null,
  "effective_to": null,
  "source_url": null,
  "verification_status": "UNVERIFIED",
  "last_reviewed": null,
  "rules_version": "DRAFT"
}
```

Real values must only be added after official verification.

---

## 6. Official Rule Verification

### 6.1 Source hierarchy

The application should prioritise sources in this order:

1. Australian Government legislation and legislative instruments.
2. Department of Home Affairs official visa and points-test guidance.
3. Official government publications and policy information.
4. Other government sources relevant to a specific rule.

Secondary websites may be used for research but cannot independently establish an official rule.

### 6.2 Verification requirements

Before a rule is marked `VERIFIED`, the reviewer must confirm:

- The source is authoritative.
- The rule applies to the relevant visa pathway.
- The rule is current for the relevant effective date.
- The interpretation is consistent with the source.
- Any conditions or exceptions are recorded.
- The points value is accurate where applicable.

### 6.3 Verification states

| Status | Meaning |
|---|---|
| VERIFIED | Confirmed against an authoritative source |
| UNVERIFIED | Entered but not confirmed |
| PENDING | Awaiting verification |
| EXPIRED | No longer applicable after its effective period |
| REJECTED | Found to be incorrect |

The application must not silently use unverified rules for a result presented as officially verified.

---

## 7. Effective Dates and Rule Versioning

Migration rules can change.

The application must support date-aware rule evaluation.

### 7.1 Effective date logic

Each rule should support:

- Effective start date.
- Effective end date.
- Assessment date.
- Rules version.

A rule should only be selected when its effective period matches the assessment context.

### 7.2 Historical preservation

When a rule changes:

1. Preserve the previous rule.
2. Create a new rule version or effective-dated record.
3. Record the official source.
4. Record the change date.
5. Verify the new rule.
6. Run relevant regression tests.

Previously stored assessments must retain their original rule references.

### 7.3 Recalculation

The application should distinguish between:

- Original assessment.
- Recalculation using the original rules version.
- New assessment using a newer rules version.

The system must not silently replace historical results.

---

## 8. Rule Evaluation Process

The standard evaluation process is:

1. Receive applicant profile.
2. Receive selected visa pathway.
3. Receive assessment date.
4. Retrieve applicable rules.
5. Validate rules.
6. Validate applicant information.
7. Evaluate each relevant category.
8. Calculate points.
9. Aggregate the results.
10. Generate explanations.
11. Return assessment status.
12. Save the assessment and rules version.

### Evaluation output

Every rule evaluation should return:

- Rule identifier.
- Category.
- Applicable status.
- Points awarded.
- Explanation.
- Missing information, if any.
- Verification status.
- Source reference.

---

## 9. Applicant Information Validation

Before applying rules, the engine must validate applicant data.

Examples include:

- Valid date of birth.
- Valid assessment date.
- Valid English test information.
- Valid employment date ranges.
- Recognised qualification categories.
- Relevant partner information.
- Consistent employment records.

### Unknown information

The system must distinguish between:

- True.
- False.
- Unknown.
- Not applicable.

Missing information must not automatically be treated as a negative answer.

If missing information prevents a reliable calculation, the result must be marked incomplete or qualified.

---

## 10. Points Aggregation

The Points Aggregator combines the results of individual rules.

### Required behaviour

- Sum applicable points.
- Avoid duplicate points.
- Apply category-specific conditions.
- Apply subclass-specific conditions where relevant.
- Preserve the category breakdown.
- Identify incomplete assessments.
- Return a transparent total.

### Calculation integrity

The total must always reconcile with the points breakdown.

The system must never award points merely because a field contains a non-empty value.

Eligibility conditions must be evaluated before awarding points.

---

## 11. Subclass-Specific Rules

The Rules Engine must support subclass-specific logic.

### Subclass 189

Apply the relevant Skilled Independent points-tested requirements.

### Subclass 190

Apply the relevant Skilled Nominated requirements, including applicable nomination-related treatment.

### Subclass 491

Apply the relevant Skilled Work Regional (Provisional) requirements, including applicable nomination or sponsorship-related treatment.

The engine must not assume that nomination-related points are interchangeable or that nomination eligibility is established by the points calculation alone.

---

## 12. Rule Conflicts and Missing Rules

The engine must detect problems before calculation.

Examples:

- Two conflicting active rules for the same category.
- Missing official source.
- Missing effective date.
- Unsupported rule category.
- Invalid points value.
- Unverified rule.
- No applicable rule for the requested date.

### Expected behaviour

The engine must:

- Return a clear validation error or warning.
- Avoid silently selecting an arbitrary rule.
- Record the affected rule identifiers.
- Explain whether the assessment can continue.
- Prevent an incomplete result from being labelled fully verified.

---

## 13. Rules Engine Outputs

A completed assessment should return a structured result similar to the following.

Illustrative example only:

```json
{
  "assessment_id": "example-assessment",
  "pathway": "189",
  "assessment_date": "YYYY-MM-DD",
  "rules_version": "DRAFT",
  "calculation_status": "INCOMPLETE",
  "total_points": null,
  "breakdown": [
    {
      "category": "AGE",
      "rule_id": "AGE_EXAMPLE_001",
      "points_awarded": null,
      "status": "UNVERIFIED",
      "explanation": "Illustrative rule awaiting verification"
    }
  ],
  "warnings": [
    "Official rules have not been fully verified."
  ]
}
```

The production output must use actual verified rules and applicant information.

---

## 14. Testing Requirements

The Rules Engine must have comprehensive automated tests.

### Unit tests

Test:

- Individual rule evaluation.
- Age calculations.
- English category evaluation.
- Employment duration evaluation.
- Qualification evaluation.
- Partner-related evaluation.
- Points aggregation.
- Effective date selection.

### Boundary tests

Test:

- Minimum and maximum age boundaries.
- Employment duration boundaries.
- Test validity boundaries.
- Rule effective start dates.
- Rule effective end dates.
- Missing applicant information.
- Conflicting rule definitions.

### Integration tests

Test:

- Complete applicant assessment.
- Subclass 189 assessment.
- Subclass 190 assessment.
- Subclass 491 assessment.
- Rules version selection.
- Historical recalculation.

### Regression tests

Whenever a rule changes, all relevant existing tests must run.

Expected results must be based on independently verified official examples or approved test fixtures.

---

## 15. Recommended Python Design

The Rules Engine should use modular Python components.

Suggested logical structure:

```text
src/immigration_sim/
    rules/
        __init__.py
        models.py
        repository.py
        validator.py
        evaluator.py
        version_manager.py
        registry.py

    calculator/
        __init__.py
        points_calculator.py
        aggregator.py
        assessment_service.py
```

Responsibilities:

| Module | Responsibility |
|---|---|
| models.py | Rule data structures |
| repository.py | Rule storage and retrieval |
| validator.py | Rule validation |
| evaluator.py | Individual rule evaluation |
| version_manager.py | Rule version management |
| registry.py | Rule category registration |
| points_calculator.py | Assessment orchestration |
| aggregator.py | Points totals and breakdown |
| assessment_service.py | Public assessment interface |

This is a logical design. Existing repository files should be inspected before creating or moving modules.

---

## 16. Configuration and Data Storage

Migration rules should be stored separately from Python calculation logic.

Possible formats:

- JSON for structured rule definitions.
- YAML for human-readable rule configuration.
- SQLite for local database storage.
- Python models for validation and evaluation.

The initial implementation should favour a simple, transparent format that can be version-controlled in Git.

Do not create multiple competing sources of truth for the same rule.

---

## 17. AI Coding Assistant Rules

AI coding assistants must follow these mandatory instructions:

1. Never invent migration points values.
2. Never assume a rule is current without checking its effective date.
3. Never use unofficial sources as the sole authority for a verified rule.
4. Never hardcode points throughout the application.
5. Never delete historical rule versions without approval.
6. Never silently modify previous assessments.
7. Never award points without evaluating eligibility conditions.
8. Never treat unknown information as confirmed.
9. Always provide tests for rule changes.
10. Always document the source of new rules.
11. Always explain assumptions.
12. Always preserve calculation traceability.

If a requested rule cannot be verified, implement the supporting structure but leave the rule unverified.

---

## 18. Definition of Done

The Rules Engine is considered ready for MVP use when:

- Rule definitions are stored centrally.
- Rules have effective dates.
- Rules have source references.
- Verification status is supported.
- Rule validation works.
- Applicant information is evaluated consistently.
- Points are aggregated correctly.
- Subclass-specific conditions are supported.
- Historical versions are preserved.
- Unit and integration tests pass.
- Results explain how points were calculated.

---

## 19. Version History

## Implemented verified category: age

The age category is based on Schedule 6D, Part 6D.1 of the Migration
Regulations 1994. The active table for visa applications before 1 July 2027
is from compilation C296, dated 16 December 2026:

https://www.legislation.gov.au/F1996B03551/2026-12-16/2026-12-16/text/original/epub/OEBPS/document_3/document_3.html

The Migration Amendment (Points Test Reform) Regulations 2026 replaces that
table for visa applications made on or after 1 July 2027. The instrument's
Schedule 13, Part 174, clause 17401(3) specifies that application date
transition:

https://www.legislation.gov.au/F2026L01742/asmade/2026-12-15/text/original/epub/OEBPS/document_1/document_1.html

The implementation selects `MGR1994-C296` before that date and
`MGR1994-PTREFORM-2026` from that date onward. Both tables evaluate the
applicant's age at invitation. The date used to select a table is the intended
visa application date. The dashboard must not present this single category as
the full points-test result.

The implemented rules snapshot begins on 16 December 2026, the compilation
date of C296. This is the application's supported coverage boundary, not a
claim that the underlying age rules first commenced on that date. Earlier
application dates are reported as unsupported until their applicable rule
versions are researched and added.

The implementation is in `src/immigration_sim/rules/age_rules.py` and
`src/immigration_sim/calculator/age_calculator.py`. No other points category is
active until its source, conditions and applicant inputs are verified.

## Implemented verified category: English

The English category is based on Schedule 6D, Part 6D.2 of the Migration
Regulations 1994. Superior English awards 20 points and Proficient English
awards 10 points. Competent English awards no points under this category.

The implementation accepts an applicant-selected proficiency level and does
not convert test scores into proficiency itself. Test score conversion and
test validity remain subject to the relevant official score instrument and
test-date conditions.

The implementation is in `src/immigration_sim/rules/english_rules.py` and
`src/immigration_sim/calculator/english_calculator.py`.

## Central Schedule 6D catalog

The versioned positive-point rule catalog is implemented in
`src/immigration_sim/rules/schedule6d_rules.py`. It registers supported
Schedule 6D category rule identifiers for the current and reformed rule
versions and keeps them accessible through `RuleRepository`.

| Version | Date | Change |
|---|---|---|
| 1.0 | 24 December 2026 | Initial Rules Engine specification |
| 1.1 | 28 December 2026 | Documented the enacted 2027 points test and comparison |

## 15. Initial points assessment implementation

The first user-facing assessment implements an indicative Schedule 6D calculation
for subclasses 189, 190 and 491. It uses the applicant's self-reported answers;
it does not validate supporting documents, English test scores or validity,
qualification recognition, employment evidence, nomination eligibility, or
complete visa criteria. Unknown answers remain unresolved and are not treated
as negative answers.

The points schedule was checked against the Migration Regulations 1994,
Compilation No. 296, in force from 16 December 2026:

- [Official legislation, Volume 3, including Schedule 6D](https://www.legislation.gov.au/F1996B03551/2026-12-16/2026-12-16/text/original/epub/OEBPS/document_3/document_3.html)
- [Department of Home Affairs points calculator](https://immi.homeaffairs.gov.au/help-support/departmental-forms/online-forms/points-calculator)

Implemented schedule items:

| Schedule 6D items | Implemented scoring |
|---|---|
| 6D11–6D14 | Age bands: 25, 30, 25, and 15 points for ages 18–24, 25–32, 33–39, and 40–44 |
| 6D21–6D22 | Proficient English: 10; superior English: 20 |
| 6D31–6D51 | Overseas and Australian qualifying employment, including the 20-point combined cap |
| 6D61 | Qualifying Australian professional year: 5 |
| 6D71–6D75 | Highest qualifying education category: 10, 15, or 20 |
| 6D7A1, 6D81, 6D91, 6D101 | Specialist education, Australian study, credentialled community language, and qualifying regional study |
| 6D111–6D113 | Partner qualification categories: 0, 5, or 10 |
| 6D121 | Subclass 190 nomination: 5 |
| 6D131 | Subclass 491 nomination or accepted family sponsorship: 15 |

The application describes the 65-point minimum as a threshold only. Reaching it
does not guarantee an invitation. No invitation probability or PR outcome is
calculated because this project does not yet have a validated representative
applicant-pool model. Subclass 491 is provisional and is not itself permanent
residency.

## 16. Enacted 2027 points test

The application also implements a scenario calculation for the Migration
Amendment (Points Test Reform) Regulations 2026, instrument F2026L01742. The
instrument is enacted, but its Schedule 6D applies only to applications made on
or after **1 July 2027**. It is not the current test before that date.

- [Enacted instrument, F2026L01742](https://www.legislation.gov.au/F2026L01742/asmade/text)
- [Department of Home Affairs announcement](https://www.homeaffairs.gov.au/news-subsite/Pages/2026-Dec/new-skilled-visa-points-test-what-you-need-to-know.aspx)

Implemented future schedule:

| Schedule 6D category | 2027 points and conditions |
|---|---|
| Age, 6D11–6D17 | 18–20: 35; 21–29: 40; 30–33: 32; 34–36: 24; 37–39: 16; 40–41: 8; 42–43: 4; no age points at 44 |
| English, 6D21–6D22 | Proficient: 20; superior: 40 |
| Skilled employment, 6D31–6D32 | At least 24 qualifying months in the prior 10 years; Skill Level 1: 20; Level 2: 10; Levels 3–5: 0. Australian and overseas employment are combined. |
| Education and priority skills, 6D41–6D46 | One category only: priority skills: 50; doctorate: 50; bachelor: 20; Australian trade/diploma: 10; qualification recognised by the assessing authority as suitable: 10 |
| Australian study, 6D51 | 5 |
| Credentialled community language, 6D61 | 5 |
| Regional study, 6D71 | 5 for subclasses 190 and 491; unavailable for subclass 189 |
| Partner, 6D81–6D89 | 20 for no partner or an Australian citizen/permanent-resident partner; otherwise the partner's eligible education and English levels determine points, up to 20 |
| State/Territory group, 6D91–6D105 | For subclasses 190 and 491: Groups 1–5 map to 5, 10, 15, 20 and 25 points |

The future table removes Professional Year and specialist education points.
The calculator treats future occupation skill level, employment duration,
priority-skills eligibility, partner details, and nomination/sponsorship as
self-reported inputs. It preserves unknowns as score ranges. A claimed
priority-skills outcome and an assumed State/Territory group are visibly marked
as provisional scenarios rather than confirmed eligibility.

The detailed priority-skills criteria and the State/Territory group assignments
are delegated to later instruments and were unpublished when this implementation
was checked. The app must not guess those details. The future regulations set
no pass mark; the 65-point current minimum and current invitation outlook must
not be applied to the 2027 score. The app does not estimate future invitation
chances.

Home Affairs has announced that EOI updates for the new test are expected from
2 April 2027, with the current test applying to applications lodged by
30 June 2027 and the new test applying from 1 July 2027. The selector supports
current-only, 2027-only, and same-profile comparison modes. A comparison shows
score ranges and category changes; it does not establish visa eligibility or
predict an invitation.

**End of document.**