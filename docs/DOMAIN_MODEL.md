# Domain Model

# Domain Model

## Applicant profile

`ApplicantProfile` is the first implemented domain model. It stores applicant-
entered information without applying migration rules or awarding points.

The model tracks:

- Applicant identifier
- Age
- Partner status
- Education level
- English test type and overall score
- Overseas and Australian skilled employment duration
- ANZSCO occupation code
- Supported visa subclasses

## Incomplete versus invalid information

Missing values are reported through `missing_fields`. They are not converted to
zero or interpreted as negative assessment results.

Structural validation rejects:

- Empty applicant identifiers
- Ages outside 18–120
- Negative employment durations
- Invalid ANZSCO codes
- Negative or incomplete English test values

This model intentionally does not implement points or eligibility rules.
