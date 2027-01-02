# Rule and Data Archive

`archive/data/` preserves immutable evidence used to maintain migration rules and
historical-data interpretations. Application code must never depend on an
archive note as live rule configuration.

## Structure

- `raw/`: downloaded official files, preserved without edits.
- `fetches/`: dated factual retrieval notes when a raw download is unavailable.
- `extracts/`: structured transcriptions from reviewed source tables. Extracts
  are not substitutes for raw official downloads and must retain limitations.
- `rules/`: extracted, reviewable rule snapshots linked to official sources.
- `index.json`: provenance index for raw archives created by `tools/archive_source.py`.

## Archiving a source

Download the source using an authorized, official route, then run:

```bash
python tools/archive_source.py \
  --file /path/to/download \
  --source-id OFFICIAL_SOURCE_ID \
  --title "Official document title" \
  --source-url "https://official.example/document"
```

The tool copies the file into `raw/`, records SHA-256 and size, and appends an
entry to `index.json`. Do not overwrite raw snapshots. A changed source must
produce a new checksum and archive entry.

## Activation process

Archived information is evidence, not an active rule. Update the central rule
catalog under `src/immigration_sim/rules/` only after verification, add tests,
and document the effective date and source snapshot. See
`docs/RULES_UPDATE_WORKFLOW.md`.
