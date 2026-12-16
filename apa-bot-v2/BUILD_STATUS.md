# APA Bot V2 — Build Status and Handoff

Last updated: 2026-11-29
Version: 0.3.0-draft
Branch: apa-bot-v2-foundation
Base: main
Current review: Draft PR #139 (open, not merged)

## Current state
- [x] Isolated feature branch created.
- [x] Operating constitution drafted.
- [x] Validation and failure rules drafted.
- [x] Draft JSON Schema v1.0.0 added.
- [x] Electrical Circuits example record added with unverified facts explicitly pending.
- [x] Python schema/semantic validator added.
- [x] Unit-test suite added (execution still pending).
- [ ] Execute validator and unit tests in a controlled Python environment and record actual output.
- [ ] PDF intake/integrity inspection.
- [ ] PDF page/text/preview inspection.
- [ ] Electrical Circuits source PDF reviewed.
- [ ] Curriculum code and alignment independently verified.
- [ ] Page generator.
- [ ] Catalogue/year-page/related-link integration.
- [ ] SEO, canonical, structured-data and analytics checks.
- [ ] Regression and scope-allowlist tests.
- [ ] Draft PR review package.
- [ ] Owner acceptance and release decision.

## Current implementation files
- schemas/worksheet-record.schema.json
- examples/year-6-science-electrical-circuits.json
- scripts/validate_record.py
- tests/test_validate_record.py
- requirements-dev.txt

## Protected constraints
See BOT_CONSTITUTION.md. No direct default-branch writes, merge or deployment by Bot. PRs #87/#88/#110/#73 remain untouched. Do not use restore-worksheets.yml. No broad CSS redesign, deletions or compatibility-breaking refactors.

## Pilot
Year 6 Science — Electrical Circuits.
Known source paths:
- Page: pages/year-6-science-electrical-circuits.html
- PDF: worksheets/year-6/science/year6-electrical-circuits-worksheet-free-printable-australia-colour.pdf
- Preview: worksheets/year-6/science/previews/year6-electrical-circuits-worksheet-free-printable-australia-colour.png

The example record is a draft data fixture, not verified content. PDF contents, answer-key status, page count, hash, curriculum code validity and actual alignment remain unverified until the exact source PDF and authoritative curriculum source are inspected.

## Running the current tests
From the repository root, install the development dependency and run:
- python -m pip install -r apa-bot-v2/requirements-dev.txt
- python -m unittest discover -s apa-bot-v2/tests -v
- python apa-bot-v2/scripts/validate_record.py --schema apa-bot-v2/schemas/worksheet-record.schema.json --record apa-bot-v2/examples/year-6-science-electrical-circuits.json

These commands are documented for reproducibility; they have not yet been executed in this session.

## New-session handoff
At every new work session:
1. Read this file, BOT_CONSTITUTION.md and VALIDATION_AND_FAILURE_RULES.md.
2. Inspect current branch, base commit and PR state.
3. Re-check protected PR/file boundaries before any write.
4. Resume only from verified repository state; never rely on chat memory alone.

## Change log
- 2026-11-29: Created isolated branch and initial operating, validation and handoff documents.
- 2026-11-29: Added schema, pending-evidence Electrical Circuits fixture, validator and unit tests. PR #139 remains open as Draft. No production page, PDF, preview, existing script, workflow, CSS, sitemap or analytics file changed. No merge or deployment.
