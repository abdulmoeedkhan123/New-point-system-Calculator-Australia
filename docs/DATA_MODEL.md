# Data Model
# Data Model and Database Design

**Project:** Australian Immigration Simulator  
**Document:** Data Model and Database Design  
**Version:** 1.0  
**Last Updated:** 24 December 2026  
**Status:** Project Standard

---

## 1. Purpose

This document defines how information must be structured, stored, related and accessed within the Australian Immigration Simulator.

The data model must support:

- Applicant profile management.
- Skilled migration points calculations.
- Visa subclass comparison.
- Migration rules and rule versioning.
- Historical invitation round analysis.
- Hypothetical invitation simulations.
- Dashboard reporting.
- Data source tracking.
- Reproducible calculations.

The data model must be designed to support future expansion without requiring a complete redesign.

---

## 2. Data Architecture Principles

The database and data structures must follow these principles.

### 2.1 Separation of responsibilities

Keep different types of information logically separated.

The application must distinguish between:

1. Applicant information.
2. Migration rules.
3. Points assessments.
4. Historical invitation data.
5. Simulation scenarios.
6. Simulation results.
7. Data sources and provenance.

### 2.2 Data integrity

Every record must have a unique identifier.

Relationships between records must be valid.

Important records must not reference missing or invalid source records.

### 2.3 Historical preservation

Historical points assessments must remain reproducible.

When migration rules change, previous assessments must not be silently recalculated using new rules.

### 2.4 Extensibility

The data model should support additional visa subclasses, occupation categories, migration pathways and simulation methods in future versions.

### 2.5 Explicit uncertainty

Unknown information must not automatically be interpreted as false, zero or not applicable.

The data model must distinguish between:

- Known values.
- Unknown values.
- Missing values.
- Not applicable values.
- Unverified values.

---

## 3. Core Data Entities

The following entities define the initial logical data model.

| Entity | Responsibility |
|---|---|
| Applicant | Applicant profile |
| PartnerProfile | Partner-related information |
| EnglishTest | English test results |
| Qualification | Educational qualifications |
| EmploymentRecord | Employment history |
| Occupation | Occupation classification |
| VisaPathway | Supported visa subclasses |
| MigrationRule | Individual migration rule |
| RulesVersion | Version of applicable migration rules |
| PointsAssessment | Completed points calculation |
| PointsBreakdown | Individual points calculation results |
| DataSource | Source registry |
| InvitationRound | Published invitation round |
| InvitationRecord | Published invitation information |
| SimulationScenario | Simulation configuration |
| SimulatedApplicant | Synthetic applicant |
| SimulationResult | Simulation output |

These are logical entities. Their implementation may use relational tables, Python models or another suitable structure.

---

## 4. Applicant Entity

The Applicant entity represents an individual using the simulator.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| applicant_id | UUID/string | Unique applicant identifier |
| first_name | String | Applicant first name |
| last_name | String | Applicant last name |
| date_of_birth | Date | Date of birth |
| country_of_passport | String | Passport country |
| marital_status | Enum | Marital status |
| current_country | String | Current country |
| current_state | String | Current state or territory |
| current_postcode | String | Postcode |
| created_at | DateTime | Creation timestamp |
| updated_at | DateTime | Last update timestamp |

### Requirements

- Applicant identifiers must be unique.
- Date of birth must be a valid date.
- Personal information must be protected.
- Optional fields must support unknown values.
- Applicant information must not be included in public simulation datasets.

---

## 5. PartnerProfile Entity

Represents partner information relevant to the points assessment.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| partner_id | UUID/string | Unique partner identifier |
| applicant_id | UUID/string | Related applicant |
| relationship_status | Enum | Relationship status |
| partner_age | Integer | Partner age, where relevant |
| partner_english_status | Enum | English category |
| partner_skills_assessment | Boolean/unknown | Assessment status |
| partner_occupation | String | Occupation information |
| partner_assessment_authority | String | Relevant assessing authority |
| created_at | DateTime | Creation timestamp |

### Requirements

- Partner information must be optional.
- Missing partner information must not automatically award or deny points.
- The applicable rules version determines which partner information is relevant.

---

## 6. EnglishTest Entity

Stores English language test information.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| english_test_id | UUID/string | Unique test record |
| applicant_id | UUID/string | Related applicant |
| provider | String | Test provider |
| test_name | String | Test name |
| test_date | Date | Test date |
| listening_score | Decimal | Listening result |
| reading_score | Decimal | Reading result |
| writing_score | Decimal | Writing result |
| speaking_score | Decimal | Speaking result |
| overall_score | Decimal/unknown | Overall result |
| validity_status | Enum | Valid, expired, unknown |
| source_id | UUID/string | Supporting source |
| created_at | DateTime | Creation timestamp |

### Requirements

- Preserve individual component scores.
- Do not assume all test providers use identical scoring systems.
- Test acceptance and score thresholds must be determined by the applicable migration rules.
- Preserve historical results.

---

## 7. Qualification Entity

Stores educational information.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| qualification_id | UUID/string | Unique qualification |
| applicant_id | UUID/string | Related applicant |
| qualification_level | String | Qualification level |
| qualification_title | String | Qualification name |
| institution | String | Education provider |
| country | String | Country of study |
| completion_date | Date | Completion date |
| australian_qualification | Boolean/unknown | Australian qualification status |
| specialist_education | Boolean/unknown | Specialist qualification status |
| regional_study | Boolean/unknown | Regional study status |
| source_id | UUID/string | Supporting evidence reference |

### Requirements

A qualification must not automatically receive points simply because a user enters its title.

The rules engine must evaluate the qualification against the applicable migration requirements.

---

## 8. EmploymentRecord Entity

Stores employment history.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| employment_id | UUID/string | Unique employment record |
| applicant_id | UUID/string | Related applicant |
| employer_name | String | Employer |
| occupation_code | String/unknown | Occupation code |
| job_title | String | Position title |
| country | String | Employment country |
| employment_type | Enum | Full-time, part-time, casual, etc. |
| start_date | Date | Employment start |
| end_date | Date/unknown | Employment end |
| hours_per_week | Decimal | Weekly hours |
| duties_description | Text | Job responsibilities |
| claimed_skilled_experience | Boolean/unknown | Claimed relevant experience |
| verification_status | Enum | Verification status |

### Requirements

- Support multiple employment records.
- Support ongoing employment.
- Preserve exact employment dates.
- Do not automatically assume that all employment is skilled employment.
- The applicable occupation and migration rules must determine whether experience qualifies.
- Avoid double-counting overlapping employment periods.

---

## 9. Occupation Entity

Represents an occupation classification.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| occupation_id | UUID/string | Unique record |
| occupation_code | String | Occupation code |
| occupation_title | String | Occupation title |
| classification_system | String | Classification system |
| classification_version | String | Classification version |
| assessing_authority | String/unknown | Relevant authority |
| effective_from | Date/unknown | Effective start |
| effective_to | Date/unknown | Effective end |
| source_id | UUID/string | Source reference |
| verification_status | Enum | Verification status |

### Requirements

Occupation classification must be separate from visa eligibility.

An occupation record must not automatically imply that an occupation is eligible for subclasses 189, 190 or 491.

---

## 10. VisaPathway Entity

Represents supported skilled migration pathways.

### Initial supported subclasses

| Subclass | Visa |
|---|---|
| 189 | Skilled Independent |
| 190 | Skilled Nominated |
| 491 | Skilled Work Regional (Provisional) |

### Suggested fields

| Field | Type | Description |
|---|---|---|
| pathway_id | UUID/string | Unique pathway |
| subclass_code | String | Visa subclass |
| visa_name | String | Official visa name |
| description | Text | Pathway description |
| points_test_applicable | Boolean | Points test applicability |
| active_in_project | Boolean | Project support status |
| rules_version_id | UUID/string | Applicable rules reference |

### Requirements

Visa subclasses must use standard string identifiers.

Future subclasses may be introduced without redesigning the entire system.

---

## 11. MigrationRule Entity

Represents an individual migration rule.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| rule_id | UUID/string | Unique rule identifier |
| rule_code | String | Human-readable rule code |
| rule_category | Enum | Rule category |
| title | String | Rule title |
| description | Text | Rule explanation |
| points_value | Integer/unknown | Applicable points |
| condition_definition | JSON | Structured rule conditions |
| effective_from | Date | Start date |
| effective_to | Date/unknown | End date |
| verification_status | Enum | Verification status |
| source_id | UUID/string | Supporting source |
| rules_version_id | UUID/string | Related version |

### Requirements

- Rules must be centrally managed.
- Rules must have effective dates.
- Rules must reference sources.
- Unverified rules must not be treated as active verified rules.
- Points values must not be hardcoded across unrelated application modules.
- Historical rules must be preserved.

---

## 12. RulesVersion Entity

Represents a collection of migration rules applicable during a particular period.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| rules_version_id | UUID/string | Unique version |
| version_number | String | Version identifier |
| effective_from | Date | Effective start |
| effective_to | Date/unknown | Effective end |
| status | Enum | Draft, active, superseded |
| description | Text | Version notes |
| created_at | DateTime | Creation timestamp |
| approved_at | DateTime/unknown | Approval timestamp |

### Requirements

A rules version must identify the rules applicable to an assessment.

Previous versions must remain available for historical calculations.

Only an appropriately verified version may be used for official-rule-based calculations.

---

## 13. PointsAssessment Entity

Represents one completed points calculation.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| assessment_id | UUID/string | Unique assessment |
| applicant_id | UUID/string | Applicant |
| rules_version_id | UUID/string | Rules version |
| assessment_date | Date | Assessment date |
| total_points | Integer | Calculated total |
| assessment_status | Enum | Complete, incomplete, pending |
| calculation_version | String | Calculation engine version |
| created_at | DateTime | Creation timestamp |

### Requirements

- Each assessment must have a unique identifier.
- Each assessment must reference an applicant.
- Each assessment must reference a rules version.
- The calculation engine version must be recorded.
- The total must be derived from the individual breakdown.
- Incomplete information must be visible to the user.

A historical assessment must not be silently overwritten when an applicant changes their profile.

---

## 14. PointsBreakdown Entity

Stores the individual components of a points assessment.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| breakdown_id | UUID/string | Unique breakdown |
| assessment_id | UUID/string | Parent assessment |
| rule_id | UUID/string | Applied migration rule |
| category | String | Points category |
| awarded_points | Integer | Points awarded |
| evaluation_status | Enum | Awarded, not awarded, unknown, not applicable |
| explanation | Text | Calculation explanation |
| input_snapshot | JSON | Relevant input values |
| source_id | UUID/string | Supporting source |

### Requirements

The breakdown must explain how the final score was calculated.

Example categories:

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

The actual availability and points for each category must be determined by the applicable verified rules.

---

## 15. DataSource Entity

Represents a source used by the application.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| source_id | UUID/string | Unique source |
| source_name | String | Publisher |
| source_category | String | Source category |
| authority_level | Integer | Authority level |
| title | String | Document title |
| url | String | Source URL |
| publication_date | Date/unknown | Publication date |
| retrieved_at | DateTime | Retrieval timestamp |
| effective_from | Date/unknown | Effective start |
| effective_to | Date/unknown | Effective end |
| verification_status | Enum | Verification status |
| notes | Text | Additional information |

### Requirements

Every important migration rule and historical data record must have a source reference.

The initial source registry is persisted in `data/source_registry.json`. Its
Python model records authority level, retrieval time, verification status, and
review metadata. Verified entries require a timezone-aware review timestamp.

---

## 16. InvitationRound Entity

Represents a published government invitation round.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| invitation_round_id | UUID/string | Unique round |
| round_date | Date | Published round date |
| visa_subclass | String | Visa subclass |
| publication_date | Date/unknown | Publication date |
| source_id | UUID/string | Source reference |
| verification_status | Enum | Verification status |
| notes | Text | Additional information |

### Requirements

Only actual published invitation rounds may be represented as historical rounds.

Do not create historical invitation rounds from simulation results.

---

## 17. InvitationRecord Entity

Stores information published for a particular occupation or invitation round.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| invitation_record_id | UUID/string | Unique record |
| invitation_round_id | UUID/string | Parent round |
| occupation_code | String/unknown | Occupation code |
| occupation_name | String/unknown | Occupation name |
| minimum_points | Integer/unknown | Published minimum score |
| invitation_count | Integer/unknown | Published invitation count |
| tie_breaking_information | String/unknown | Published tie-breaking details |
| source_id | UUID/string | Source reference |
| verification_status | Enum | Verification status |

### Requirements

- Missing values must remain unknown.
- Do not assume invitation counts are available for every occupation.
- Preserve the original published information.
- Store occupation codes as strings.
- Maintain source traceability.

The initial CSV ingestion model also records the source row, raw-file SHA-256,
and processing status. It preserves all imported rows in its report, flags
duplicate or conflicting records, and refuses to publish a normalized snapshot
until those issues and any unmapped source columns are reviewed.

---

## 18. SimulationScenario Entity

Represents a user-defined hypothetical simulation.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| scenario_id | UUID/string | Unique scenario |
| scenario_name | String | Scenario name |
| visa_subclass | String | Selected subclass |
| occupation_code | String/unknown | Selected occupation |
| applicant_pool_size | Integer | Simulated pool size |
| invitation_capacity | Integer | Simulated invitation capacity |
| points_distribution | JSON | Distribution configuration |
| selection_method | String | Selection approach |
| random_seed | Integer | Reproducibility seed |
| algorithm_version | String | Simulation algorithm version |
| created_at | DateTime | Creation timestamp |

### Requirements

The scenario must record all important configuration values.

A simulation must be reproducible using its configuration, random seed and algorithm version.

---

## 19. SimulatedApplicant Entity

Represents a synthetic applicant created for a simulation.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| simulated_applicant_id | UUID/string | Unique synthetic applicant |
| scenario_id | UUID/string | Parent scenario |
| synthetic_points | Integer | Simulated points |
| occupation_code | String/unknown | Simulated occupation |
| visa_subclass | String | Simulated subclass |
| selection_status | Enum | Selected or not selected |
| synthetic_attributes | JSON | Generated attributes |

### Requirements

- Simulated applicants must be clearly identified as synthetic.
- They must not be mixed with real applicant profiles.
- Generated attributes must follow the scenario configuration.
- Simulation assumptions must be documented.

---

## 20. SimulationResult Entity

Stores the results of a completed simulation.

### Suggested fields

| Field | Type | Description |
|---|---|---|
| simulation_result_id | UUID/string | Unique result |
| scenario_id | UUID/string | Parent scenario |
| completed_at | DateTime | Completion timestamp |
| generated_applicants | Integer | Generated pool size |
| invitation_capacity | Integer | Configured capacity |
| actual_simulated_selections | Integer | Simulated selections |
| simulated_threshold | Integer/unknown | Lowest selected score |
| tie_group_size | Integer/unknown | Relevant tie group |
| algorithm_version | String | Algorithm version |
| random_seed | Integer | Random seed |
| result_status | Enum | Completed, failed, incomplete |
| result_summary | JSON | Summary information |

### Requirements

Results must be labelled as hypothetical.

A simulated threshold must never be presented as a real government invitation threshold.

---

## 21. Entity Relationships

The following relationships define the logical structure.

```text
Applicant
 ├── PartnerProfile
 ├── EnglishTest
 ├── Qualification
 ├── EmploymentRecord
 └── PointsAssessment
       ├── PointsBreakdown
       └── RulesVersion
              └── MigrationRule
                     └── DataSource

Occupation
 ├── EmploymentRecord
 └── InvitationRecord

VisaPathway
 ├── MigrationRule
 ├── PointsAssessment
 ├── InvitationRound
 └── SimulationScenario

InvitationRound
 └── InvitationRecord

SimulationScenario
 ├── SimulatedApplicant
 └── SimulationResult

DataSource
 ├── MigrationRule
 ├── Occupation
 └── InvitationRecord
```

These are logical relationships. The implementation may use foreign keys, object relationships or repository references depending on the chosen persistence technology.

---

## 22. Data Types and Naming Standards

Use consistent data types throughout the application.

| Information | Preferred type |
|---|---|
| Unique identifiers | UUID or string |
| Dates | ISO 8601 date |
| Timestamps | Timezone-aware DateTime |
| Points | Integer |
| Employment hours | Decimal |
| Occupation codes | String |
| Visa subclass | String |
| Configuration objects | JSON |
| Descriptions | Text |
| Boolean states | Boolean with explicit unknown handling where needed |

### Naming conventions

- Database tables: consistent singular or plural naming.
- Python classes: PascalCase.
- Python variables: snake_case.
- Database fields: snake_case.
- Identifiers: descriptive names ending in `_id`.
- Dates: descriptive names ending in `_date`.
- Timestamps: descriptive names ending in `_at`.

Do not mix naming conventions within the same module.

---

## 23. Database Technology

The initial implementation should prioritise simplicity and reliability.

Recommended progression:

### Stage 1

Use structured Python models and JSON or CSV datasets where suitable.

### Stage 2

Introduce SQLite for persistent local application data when required.

### Stage 3

Consider PostgreSQL when the application requires:

- Multi-user access.
- More complex relational queries.
- Concurrent operations.
- Larger datasets.
- Production deployment.

Do not introduce a complex database architecture before the MVP requires it.

The chosen database must preserve the relationships and integrity requirements in this document.

---

## 24. Data Validation Requirements

Every entity must have appropriate validation.

Examples:

### Applicant validation

- Valid date of birth.
- Valid field formats.
- Unique applicant identifier.

### Employment validation

- Valid start and end dates.
- Non-negative weekly hours.
- End date cannot precede start date.

### Points assessment validation

- Total points cannot be negative.
- Every breakdown must reference its parent assessment.
- Every assessment must reference a rules version.
- Total points must match the sum of awarded breakdown points.

### Invitation data validation

- Valid round reference.
- Valid visa subclass identifier.
- Valid occupation code format when supplied.
- Non-negative published points and counts.
- Source reference must exist.

### Simulation validation

- Applicant pool size must be positive.
- Invitation capacity must be non-negative.
- Random seed must be recorded.
- Simulation results must reference the correct scenario.

---

## 25. Data Integrity and Historical Preservation

The application must protect historical records.

Important requirements:

1. Do not overwrite completed historical assessments.
2. Do not silently change previous rules versions.
3. Do not replace published invitation results with estimates.
4. Do not delete source references from processed records.
5. Do not combine historical and hypothetical results.
6. Record corrections with an audit trail.
7. Maintain reproducibility for historical calculations.

If a record requires correction, the system should preserve the correction history wherever practical.

---

## 26. Security and Privacy

Applicant data must be protected.

Requirements:

- Do not expose applicant details in public dashboards.
- Do not store government account passwords.
- Do not store unnecessary identity documents.
- Use synthetic records for simulation testing.
- Keep sensitive information out of Git repositories.
- Apply access controls before introducing multi-user functionality.

Public historical migration data may be used for analytics, subject to source licensing and reuse conditions.

---

## 27. AI Assistant Implementation Rules

AI coding assistants must:

- Read this document before modifying data structures.
- Inspect the existing repository before creating new modules.
- Reuse existing models where appropriate.
- Avoid duplicate entities.
- Preserve historical data.
- Use explicit relationships.
- Validate all imported data.
- Keep simulation records separate.
- Avoid hardcoding migration rules into applicant models.
- Maintain source references.
- Update tests when data structures change.
- Update this document when the logical data model changes.

Do not implement every proposed entity immediately.

Implement only the entities required by the current development stage.

---

## 28. Acceptance Criteria

The data model is considered implemented correctly when:

- [ ] Core entities are represented.
- [ ] Applicant information is separated from public data.
- [ ] Migration rules support versioning.
- [ ] Points assessments preserve their calculation context.
- [ ] Points breakdowns explain individual results.
- [ ] Historical invitation data is represented separately.
- [ ] Simulation scenarios and results are separate from historical records.
- [ ] Source references are maintained.
- [ ] Missing information is represented explicitly.
- [ ] Relationships are validated.
- [ ] Historical records are preserved.
- [ ] Automated tests cover important data constraints.
- [ ] The implementation remains consistent with project scope.

---

## 29. Final Data Model Rule

The data model is the foundation of the Australian Immigration Simulator.

It must make it possible to answer:

1. What information was supplied by the applicant?
2. Which migration rules were applied?
3. Which rules version was used?
4. How were the points calculated?
5. Which sources support the calculation?
6. Which historical invitation records were used for analysis?
7. Which assumptions were used in a simulation?
8. Can the result be reproduced?

**Every important result must be explainable, traceable and reproducible.**

**End of Document**