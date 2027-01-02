# Data Sources

# Data Sources and Data Governance

**Project:** Australian Immigration Simulator  
**Document:** Data Sources and Data Governance  
**Version:** 1.0  
**Last Updated:** 24 December 2026  
**Status:** Project Standard

---

## 1. Purpose

This document establishes the standards for collecting, verifying, storing, processing and maintaining data used by the Australian Immigration Simulator.

The application must use reliable and traceable information, particularly when calculating skilled migration points and analysing invitation rounds.

Every important migration rule, points value, occupation classification and historical invitation record must have a documented source.

The system must distinguish between:

- Official government information.
- Official legislation and legislative instruments.
- Published historical statistics.
- Secondary information.
- Estimated or derived information.
- Hypothetical simulation data.

The application must never present estimates or assumptions as official government information.

---

## 2. Data Governance Principles

All project data must follow these principles.

### 2.1 Accuracy

Data must accurately represent the original source.

Points values, dates, visa subclasses, occupation codes and invitation information must not be changed during ingestion without a documented transformation.

### 2.2 Traceability

Every important data record must be traceable to its original source.

The system should record:

- Source name.
- Source URL.
- Publication date, where available.
- Retrieval date.
- Effective date, where applicable.
- Verification status.
- Data processing history.

### 2.3 Version control

Migration rules change over time.

The system must preserve previous versions rather than silently replacing historical rules.

A points assessment must identify the rules version used when the assessment was performed.

### 2.4 Separation of data types

The application must keep the following datasets separate:

1. Official migration rules.
2. Historical invitation data.
3. Applicant-provided information.
4. Derived analytical datasets.
5. Hypothetical simulation datasets.

Simulation results must never be inserted into historical government records.

### 2.5 Reproducibility

A processed dataset should be reproducible from its original source and documented transformation steps.

Where possible, record file hashes and processing versions.

---

## 3. Source Authority Hierarchy

Sources must be evaluated according to their legal authority and reliability.

### Level 1 — Legislation and legislative instruments

Highest authority for legal migration requirements.

Examples:

- Migration Act 1958.
- Migration Regulations 1994.
- Relevant legislative instruments.
- Amendments and commencement provisions.

Primary source platform:

Federal Register of Legislation.

Use these sources when determining legally binding requirements.

### Level 2 — Department of Home Affairs

Official operational guidance and migration information.

Examples:

- Skilled Independent visa subclass 189 information.
- Skilled Nominated visa subclass 190 information.
- Skilled Work Regional visa subclass 491 information.
- Points test information.
- Skilled migration occupation information.
- SkillSelect invitation round publications.

Primary source:

Department of Home Affairs.

Use the applicable official information together with relevant legislation and instruments.

### Level 3 — Other Australian Government sources

Examples include:

- Australian Bureau of Statistics.
- Official Australian occupation classifications.
- Government statistical publications.
- State and territory government migration publications, where relevant.

These sources may support occupation information, economic context and future nomination-related modules.

State and territory nomination requirements must only be added to the active rules engine when the relevant pathway is formally included in project scope.

### Level 4 — Official test and assessment organisations

Examples include:

- PTE Academic.
- IELTS.
- TOEFL iBT.
- Cambridge English.
- Other recognised English test providers.
- Relevant skills assessment authorities.

Use these sources for test formats, score information and assessment process documentation.

The simulator must still verify which tests, scores and assessment requirements are recognised under the applicable migration rules.

### Level 5 — Secondary sources

Examples include:

- Migration law firms.
- Registered migration agents.
- Migration education websites.
- Industry publications.
- News articles.
- Independent migration research.

Secondary sources may help identify changes or explain complex topics.

However, they must not override legislation or official government information.

A secondary source must never be treated as the sole authority for a migration points value.

---

## 4. Required Data Source Categories

The source registry must support the following categories.

### 4.1 Migration legislation and instruments

Purpose:

To establish the legal basis for migration requirements.

Examples:

- Points test provisions.
- Visa eligibility provisions.
- Skilled occupation provisions.
- Relevant amendments.
- Commencement and transitional provisions.

Required handling:

- Preserve the exact legislation or instrument reference.
- Record commencement and expiry dates where applicable.
- Identify superseded instruments.
- Record the relevant provision or section.
- Link each implemented rule to its legal source.

### 4.2 Home Affairs migration information

Purpose:

To provide official visa and skilled migration guidance.

Examples:

- Subclass 189 information.
- Subclass 190 information.
- Subclass 491 information.
- Points test guidance.
- English language requirements.
- Invitation round publications.

Required handling:

- Record the official page or document URL.
- Record retrieval and publication dates where available.
- Record changes to the published information.
- Cross-check legally significant information against legislation.

### 4.3 Invitation round data

Purpose:

To support historical invitation analysis and hypothetical simulations.

Capture available fields such as:

- Invitation round date.
- Visa subclass.
- Occupation code.
- Occupation name.
- Published minimum points score.
- Published tie-breaking information, if available.
- Published invitation count, if available.
- Source publication.
- Data verification status.

Important:

Do not assume that every invitation round publishes all these fields.

Only capture information actually available from a reliable source.

Do not invent missing invitation counts, occupation thresholds or tie-breaking information.

### 4.4 Occupation classifications

Purpose:

To maintain consistent occupation names and codes.

Potential sources include:

- Australian Bureau of Statistics occupation classification publications.
- Official Australian skilled occupation lists.
- Relevant government occupation instruments.

Store:

- Occupation code.
- Occupation title.
- Classification system.
- Classification version.
- Effective dates, where available.
- Source reference.
- Status.

Do not assume that an occupation's inclusion in a classification automatically means it is eligible for a particular visa subclass.

Occupation classification and migration eligibility are separate concepts.

### 4.5 English language information

Purpose:

To support applicant English test records and rule evaluation.

Store relevant information such as:

- Test provider.
- Test name.
- Test format.
- Component names.
- Published score information.
- Relevant validity or acceptance requirements.
- Source reference.
- Verification date.

The rules engine must determine the applicable migration English category using the migration rules effective on the relevant assessment date.

### 4.6 Official statistics and contextual information

Purpose:

To support reporting and future analytical features.

Potential information:

- Australian population statistics.
- Employment statistics.
- Occupation-related statistics.
- Regional population information.
- Other relevant government publications.

These datasets may provide context but must not be treated as direct evidence of SkillSelect applicant numbers or invitation probabilities.

### 4.7 Secondary information

Secondary information may be stored for research purposes.

It must include:

- Publisher.
- Article or document title.
- Publication date.
- URL.
- Retrieval date.
- Source authority level.
- Verification status.

Secondary information must be clearly labelled and must not automatically update the rules engine.

---

## 5. Data Source Registry

The application must maintain a central registry of sources.

A logical implementation may be created within the data module after inspecting the existing repository.

Suggested source record:

```json
{
  "source_id": "SOURCE_001",
  "source_name": "Department of Home Affairs",
  "source_category": "OFFICIAL_GOVERNMENT",
  "authority_level": 2,
  "title": "Skilled migration information",
  "url": "VERIFIED_SOURCE_URL",
  "publication_date": null,
  "retrieved_at": "2026-12-24T10:00:00+11:00",
  "effective_from": null,
  "effective_to": null,
  "verification_status": "PENDING",
  "verified_by": null,
  "last_reviewed_at": null,
  "notes": "Official migration information"
}
```

The example is illustrative. The URL and dates must be populated from an actual verified source.

### 5.1 Required source fields

| Field | Description |
|---|---|
| source_id | Unique source identifier |
| source_name | Organisation or publisher |
| source_category | Type of source |
| authority_level | Source authority classification |
| title | Document or webpage title |
| url | Original source location |
| publication_date | Original publication date |
| retrieved_at | Date and time collected |
| effective_from | Start of applicable period |
| effective_to | End of applicable period |
| verification_status | Verification state |
| verified_by | Reviewer or process |
| last_reviewed_at | Most recent review |
| notes | Additional information |

### 5.2 Verification statuses

Use the following statuses:

- PENDING
- VERIFIED
- UNVERIFIED
- SUPERSEDED
- EXPIRED
- REJECTED

A source must not be used as verified authority for a migration rule until it has been reviewed.

### 5.3 Implemented registry

The versioned JSON registry is stored at `data/source_registry.json` and is loaded
through `immigration_sim.historical.load_source_registry`. The Department of Home
Affairs [Invitation rounds outcomes](https://immi.homeaffairs.gov.au/visas/working-in-australia/skillselect/rounds/invitation-rounds)
page is registered as pending. No invitation dataset has been collected or
imported yet, so the registry does not claim any historical results are verified.

---

## 6. Data Storage Structure

Use the existing repository directories.

### 6.1 Raw data

Location:

`data/raw/`

Purpose:

Preserve original downloaded or collected data.

Possible logical organisation:

```text
data/
└── raw/
    ├── legislation/
    ├── home_affairs/
    ├── invitation_rounds/
    ├── occupations/
    ├── english_tests/
    ├── statistics/
    └── secondary_sources/
```

These are proposed subdirectories. Create them only when needed.

Raw data must not be silently overwritten.

Where a source is updated, preserve the previous snapshot when permitted.

### 6.2 Processed data

Location:

`data/processed/`

Purpose:

Store validated and normalised datasets ready for application use.

Possible logical organisation:

```text
data/
└── processed/
    ├── migration_rules/
    ├── occupations/
    ├── invitation_rounds/
    ├── english_tests/
    └── statistics/
```

Processed datasets must maintain a reference to their original source records.

### 6.3 Application data module

Logical code responsibility:

`src/immigration_sim/data/`

Potential responsibilities:

- Source registry.
- Data ingestion.
- Data validation.
- Data normalisation.
- Provenance tracking.
- Dataset version management.
- Import and export utilities.

Do not create or move modules without first inspecting the repository and existing implementation.

---

## 7. Data Ingestion Workflow

All new datasets should follow a consistent ingestion process.

### Step 1 — Discover

Identify the original source.

Determine:

- Who published it?
- Is it an official source?
- What information does it contain?
- Is the information relevant to project scope?
- Is the source current or historical?

### Step 2 — Collect

Collect the original document or dataset.

Record:

- Source URL.
- Retrieval date.
- Publication date, if available.
- Document title.
- File format.
- Collection method.

### Step 3 — Preserve raw data

Store the original source in `data/raw/`.

Do not modify the original file.

Where practical, calculate a file hash to identify changes or duplicate downloads.

### Step 4 — Extract

Extract relevant information.

Examples:

- Points values.
- Visa subclass information.
- Occupation codes.
- Invitation round results.
- Effective dates.

Keep the extracted data linked to the original source.

### Step 5 — Normalise

Convert the extracted information into consistent formats.

Examples:

- Dates into ISO 8601 format.
- Occupation codes into strings.
- Visa subclasses into standard identifiers.
- Points values into integers.
- Missing values into explicit unknown states.

Do not convert missing information into zero unless zero is explicitly supported by the source and the field definition.

### Step 6 — Validate

Check:

- Required fields.
- Data types.
- Date formats.
- Duplicate records.
- Invalid occupation codes.
- Unsupported visa subclasses.
- Contradictory values.
- Missing source references.

### Step 7 — Verify

Compare important migration information against authoritative sources.

Rules affecting points calculations require particular care.

Unverified rules must not be activated in production calculations.

### Step 8 — Publish processed data

Store validated information in `data/processed/`.

Ensure that the processed dataset contains source references and version information.

### Step 9 — Record provenance

Record:

- Original source identifier.
- Processing date.
- Processing version.
- Validation result.
- Verification status.
- Any manual corrections.
- Any assumptions or limitations.

The initial CSV importer is available with:

```bash
python -m immigration_sim.historical \
  --source-registry data/source_registry.json \
  --source-id HOME_AFFAIRS_INVITATION_ROUNDS \
  --raw-csv data/raw/invitation_rounds/source.csv \
  --processed-csv data/processed/invitation_rounds/source.csv \
  --report-json data/processed/invitation_rounds/source.report.json
```

CSV input uses `round_date` and `visa_subclass` as required columns. Optional
columns are `occupation_code`, `occupation_name`, `minimum_points`,
`invitation_count`, and `tie_breaking_information`. Use repeated
`--map-column FIELD=HEADER` arguments for source-specific headings and
`--ignore-column HEADER` only for fields intentionally excluded from normalized
output. Unmapped columns, duplicates, and conflicting records block publication.
Missing optional values remain blank/unknown; they are never converted to zero.
The importer hashes and reads the original file without modifying it, records
row-level provenance and the source verification state, and refuses to overwrite
either the raw input or an existing processed snapshot.
It writes a JSON validation report before attempting publication, including
missing-value counts, ignored/unmapped columns, duplicates, conflicts, and the
raw-file hash. If omitted, `--report-json` defaults to
`<processed-csv>.report.json`; reports are also protected from overwrites.

This is a manual CSV workflow; it does not scrape the Home Affairs website or
create invitation records when no source file is available.

---

## 8. Data Quality Standards

All datasets must be assessed against the following quality dimensions.

| Quality dimension | Requirement |
|---|---|
| Completeness | Required information is present |
| Accuracy | Information matches the source |
| Consistency | Fields use standard formats |
| Timeliness | Information is appropriate for its intended period |
| Uniqueness | Duplicate records are identified |
| Traceability | Records link to their original sources |
| Validity | Values follow defined constraints |

### 8.1 Missing information

Missing information must be represented explicitly.

Examples:

- UNKNOWN
- NOT_AVAILABLE
- NOT_APPLICABLE
- NOT_PUBLISHED
- NOT_VERIFIED

These states must not be treated as interchangeable.

### 8.2 Conflicting information

When two sources provide different information:

1. Identify both sources.
2. Compare their authority levels.
3. Check publication and effective dates.
4. Check whether one source has superseded the other.
5. Refer to legislation where legal interpretation is involved.
6. Record the resolution.
7. Escalate unresolved conflicts for manual review.

The system must not automatically select a value simply because it appears more frequently across websites.

### 8.3 Revised information

When an official source is updated:

- Preserve the previous version where permitted.
- Record the new retrieval date.
- Identify the changes.
- Determine the applicable effective date.
- Update the relevant processed dataset.
- Update the rules version if required.
- Preserve existing historical assessments.

---

## 9. Historical Invitation Data Standards

Historical invitation data is a major input to the simulator.

The application must distinguish between published invitation results and assumptions about the broader applicant population.

### 9.1 Historical data limitations

Published invitation results do not necessarily reveal:

- The complete SkillSelect applicant pool.
- The number of applicants at every points score.
- The number of applicants who were eligible but not invited.
- All tie-breaking details.
- Future invitation allocations.
- The probability that a particular applicant will receive an invitation.

The simulator must never infer these values as official facts.

### 9.2 Historical record structure

A historical invitation record should support:

```json
{
  "invitation_record_id": "INV_001",
  "round_date": "2026-01-01",
  "visa_subclass": "189",
  "occupation_code": null,
  "occupation_name": null,
  "minimum_points": null,
  "invitation_count": null,
  "tie_breaking_information": null,
  "source_id": "SOURCE_001",
  "verification_status": "PENDING",
  "notes": "Illustrative record structure"
}
```

The example contains placeholders, not actual invitation results.

Only populate values supported by the source.

### 9.3 Historical versus simulated records

Historical invitation records must be stored separately from simulation results.

Every simulation output must be labelled:

`HYPOTHETICAL_SIMULATION`

Never present a simulated invitation threshold as an actual government invitation result.

---

## 10. Data Versioning and Provenance

Each important dataset must have a version or identifiable snapshot.

Suggested metadata:

```json
{
  "dataset_id": "DATASET_001",
  "dataset_name": "Historical Invitation Records",
  "dataset_version": "1.0.0",
  "source_ids": [
    "SOURCE_001"
  ],
  "created_at": "2026-12-24T10:00:00+11:00",
  "last_updated_at": "2026-12-24T10:00:00+11:00",
  "processing_version": "1.0.0",
  "verification_status": "PENDING"
}
```

### 10.1 Versioning requirements

Use semantic versioning where appropriate:

- Major: breaking structural or interpretation changes.
- Minor: compatible dataset additions.
- Patch: corrections that do not change the dataset structure.

Rules must also have their own effective-date and rules-version management.

A dataset version and a migration rules version are not necessarily the same thing.

### 10.2 Provenance requirements

For every processed record, preserve enough information to identify:

- Where the information originated.
- When it was collected.
- How it was transformed.
- Which validation checks were performed.
- Whether it was verified.
- Which version of the processing logic was used.

### 10.3 2024–2026 invitation analytics snapshot

The repository includes a processed SkillSelect invitation analytics snapshot at:

`data/processed/home_affairs_invitation_rounds_2024_2026.csv`

Its official-page structured transcription and retrieval limitations are archived
at:

- `archive/data/extracts/home_affairs_invitation_rounds_2024_2026.csv`
- `archive/data/fetches/2027-01-02-invitation-rounds-2024-2026.json`
- `data/processed/home_affairs_invitation_rounds_2024_2026.report.json`

The snapshot covers calendar years 2024, 2025, and 2026. It retains round totals,
subclass, tie-break information, published occupation minimum scores, and
six-digit ANZSCO enrichment identifiers. Missing source values remain missing.
ANZSCO identifiers supplement source occupation names and must be reviewed
against the applicable Australian Bureau of Statistics classification when the
extract is updated.

The source is currently `PENDING` verification because the environment could
access indexed official-page results but could not directly archive the
Home Affairs HTML. The dashboard therefore displays the verification state and
does not present gaps, totals, or thresholds as future forecasts. Replace the
transcription with an immutable official download and update verification only
after a direct source review.

### 10.4 BI calculation rules

- Sum invitation counts only on round-level rows without an occupation code.
- Keep occupation-specific score rows out of invitation-volume totals.
- Report minimum, average, median, and maximum historical scores only from
  published numeric observations.
- Filter by ANZSCO code or occupation without changing source records.
- Show applicant-to-history gaps as descriptive arithmetic only.
- Never infer invitation probability, a future invitation, or visa eligibility
  from historical outcomes.

---

## 11. Data Collection Methods

### 11.1 Initial approach

The first version should prioritise controlled manual ingestion.

This means:

1. Identify an official source.
2. Download or collect the information.
3. Preserve the raw document.
4. Extract relevant information.
5. Validate the information.
6. Record the source.
7. Publish the processed dataset.

Manual ingestion is preferred initially because migration rules require careful verification.

### 11.2 Future automation

Future versions may support:

- Scheduled source checks.
- Government publication monitoring.
- Structured data imports.
- Document extraction.
- Change detection.
- Automated data quality checks.
- Notifications when relevant sources change.

Automation must not automatically activate a new migration rule without verification.

### 11.3 Website access and restrictions

Before automating data collection:

- Review website terms of use.
- Respect robots.txt and applicable access restrictions.
- Avoid excessive requests.
- Prefer official downloadable datasets and documented APIs.
- Preserve source attribution.
- Do not bypass authentication or technical access controls.

---

## 12. Privacy and Security

The simulator may process applicant information.

Applicant records must be treated separately from public migration datasets.

Requirements:

- Do not place personal applicant information in public datasets.
- Do not store passwords or government account credentials.
- Avoid collecting unnecessary sensitive information.
- Use anonymised or synthetic applicant records for testing.
- Do not commit private applicant data to GitHub.
- Keep secrets outside source code.
- Apply appropriate access controls if the application becomes multi-user.

Public government information and personal applicant information must not be mixed in the same uncontrolled dataset.

---

## 13. Copyright and Licensing

Before downloading, redistributing or publishing data:

- Check the source's licensing conditions.
- Check copyright restrictions.
- Record attribution requirements.
- Check whether commercial use is permitted.
- Avoid redistributing restricted datasets.
- Preserve links to original publications.

A publicly accessible webpage is not automatically free of copyright restrictions.

The project should prefer official datasets with clear reuse permissions.

---

## 14. AI Assistant Instructions

Any AI coding assistant working on this repository must follow these requirements.

### 14.1 Source integrity

- Never fabricate a government source.
- Never invent a source URL.
- Never invent points values.
- Never invent invitation round results.
- Never invent occupation eligibility.
- Never treat an unverified source as official.
- Never silently replace historical data.

### 14.2 Rule verification

Before implementing a migration rule:

1. Locate the authoritative source.
2. Identify the applicable provision or official guidance.
3. Determine the effective date.
4. Record the source in the registry.
5. Verify the rule.
6. Add or update tests.
7. Document the rule version.

If the source cannot be verified, mark the rule as pending or unverified.

### 14.3 Data handling

- Preserve raw source files.
- Do not overwrite historical snapshots without a documented reason.
- Keep raw and processed data separate.
- Validate imported datasets.
- Preserve source references.
- Do not mix simulated and historical data.

### 14.4 Uncertainty

If information is unavailable or unclear:

- State what is missing.
- Preserve the uncertainty.
- Do not guess.
- Request manual verification when necessary.

### 14.5 Repository safety

Before adding data files or modules:

- Inspect the existing repository.
- Reuse existing structures where possible.
- Avoid unnecessary dependencies.
- Do not reorganise unrelated files.
- Update relevant documentation when the data architecture changes.

---

## 15. Testing Requirements

Data-related tests should cover:

### Source registry tests

- Unique source identifiers.
- Valid authority levels.
- Valid verification statuses.
- Required source metadata.
- Valid URL format where a URL is required.

### Ingestion tests

- Valid file imports.
- Unsupported file handling.
- Missing field handling.
- Duplicate detection.
- Invalid data type handling.

### Validation tests

- Invalid dates.
- Invalid occupation codes.
- Invalid visa subclass identifiers.
- Missing source references.
- Contradictory records.
- Unsupported points values.

### Provenance tests

- Processed records retain source references.
- Dataset versions are recorded.
- Retrieval dates are preserved.
- Historical snapshots remain identifiable.

### Historical data tests

- Missing published values remain missing.
- Historical and simulated records remain separate.
- Unverified records are not presented as verified.

---

## 16. Acceptance Criteria

The data governance implementation is acceptable when:

- [ ] A central data source registry exists.
- [ ] Source authority levels are defined.
- [ ] Official and secondary sources are distinguishable.
- [ ] Source verification statuses are implemented.
- [ ] Raw and processed data are separated.
- [ ] Data ingestion follows a documented workflow.
- [ ] Important records retain source references.
- [ ] Dataset versions are recorded.
- [ ] Missing information is represented explicitly.
- [ ] Historical invitation records are separated from simulations.
- [ ] Unverified migration rules cannot silently enter active calculations.
- [ ] Data validation tests exist.
- [ ] Privacy and licensing requirements are documented.
- [ ] AI coding assistants follow these data integrity rules.

---

## 17. Future Improvements

Potential future enhancements:

1. Automated monitoring of official migration publications.
2. Historical migration rule comparison.
3. Source change notifications.
4. Automated PDF and document extraction.
5. Dataset quality dashboards.
6. Source reliability reporting.
7. Historical invitation data visualisation.
8. Automated occupation classification updates.
9. Data lineage visualisation.
10. Administrative source verification interface.

These features should be introduced incrementally without compromising source accuracy.

---

## 18. Final Project Rule

**The Australian Immigration Simulator must be evidence-driven.**

Every important migration rule and historical data point must be supported by a traceable source.

When reliable information is unavailable, the application must communicate uncertainty rather than inventing an answer.

Accuracy, transparency, reproducibility and historical integrity take priority over the quantity of data or the apparent sophistication of the simulation.

**End of Document**