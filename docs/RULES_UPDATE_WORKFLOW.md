# Central Rules Update Workflow

## Purpose

The versioned rule repository is the only authority for point values, thresholds,
effective dates, and rule identifiers. The Streamlit adapter may translate UI
answers into domain data, but it must not define Schedule 6D point values.

Active sources:

- `src/immigration_sim/rules/age_rules.py`
- `src/immigration_sim/rules/english_rules.py`
- `src/immigration_sim/rules/schedule6d_rules.py`
- `src/immigration_sim/rules/repository.py`

`src/immigration_sim/points.py` is a compatibility/UI adapter. It maps form
answers and presentation names to `calculate_points_assessment`; it must not
contain point awards or category thresholds.

## Update procedure

1. **Discover the official change.** Prefer Federal Register of Legislation and
   Department of Home Affairs sources. Record the source URL, instrument number,
   effective date, publication date, and review date.
2. **Archive the evidence.** Preserve the downloaded file with
   `tools/archive_source.py`. If direct retrieval is unavailable, write a dated
   factual note under `archive/data/fetches/` and clearly mark that it is not a
   raw source snapshot.
3. **Create a rule snapshot.** Add an extracted review document under
   `archive/data/rules/<rules-version>.json`, including unresolved delegated
   inputs.
4. **Add or version rules centrally.** Update the catalog modules under
   `src/immigration_sim/rules/`. Never overwrite a historical effective period;
   add a new `rules_version` or a new effective interval.
5. **Keep verification explicit.** Every active rule must have a source URL,
   `VerificationStatus`, and review date. A future or delegated criterion must
   remain unknown or provisional until its instrument is published and reviewed.
6. **Update evaluation only when conditions change.** Condition changes belong
   in the central calculator. UI mapping changes belong in `points.py`.
7. **Add boundary tests.** Cover dates immediately before and after the
   effective date, threshold boundaries, unknown data, subclass differences,
   and UI/core parity for representative profiles.
8. **Run release checks.**

```bash
python -m compileall -q src app tests tools
python -m pytest
git diff --check
```

9. **Document the release.** Update `docs/CHANGELOG.md` and the relevant source or
   rules documentation with the source snapshot, effective date, and test result.

## Activation rules

- A source archive is evidence, not activation.
- A scheduled rule becomes active only for its configured application date.
- `get_rules_for()` filters by rules version, effective date, and verification
  state.
- Every awarded rule ID returned by the calculator must exist in the effective
  central catalog.
- Priority-skills criteria and State/Territory group assignments must remain
  unresolved until the delegated instruments are archived and verified.
- Historical assessments must continue to use the rules version effective for
  their application date.

## Automated safety checks

Tests should prevent:

- Point values being reintroduced into the UI adapter.
- A UI result diverging from the centralized assessment engine.
- Overlapping effective rule conditions being registered.
- Unverified rules being used by default.
- Archived source paths or checksums being silently changed.
