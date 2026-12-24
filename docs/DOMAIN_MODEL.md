# Domain Model

# Domain Model

## Implemented applicant entities

The initial implementation provides Python dataclasses for:

- `Applicant`
- `PartnerProfile`
- `EnglishTest`
- `Qualification`
- `EmploymentRecord`

These models distinguish known values from missing values and preserve unknown
or not-applicable information using `None`, enums and explicit validation.
They do not calculate visa eligibility or award migration points.
