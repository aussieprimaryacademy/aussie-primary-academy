# APA Bot V2 — Build Status and Handoff

Last updated: 2026-11-29
Version: 0.1.0-draft
Branch: apa-bot-v2-foundation
Base: main

## Current state
- [x] Isolated feature branch created.
- [x] Operating constitution drafted.
- [x] Validation and failure rules drafted.
- [ ] Final structured-data schema.
- [ ] Automated schema validator.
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

## Protected constraints
See BOT_CONSTITUTION.md. No direct default-branch writes, merge or deployment by Bot. PRs #87/#88/#110/#73 remain untouched. Do not use restore-worksheets.yml. No broad CSS redesign, deletions or compatibility-breaking refactors.

## Pilot
Year 6 Science — Electrical Circuits.
Existing page and asset paths are known from prior read-only review, but PDF contents, answer-key status, page count, hash, curriculum code validity and actual alignment remain unverified until the source PDF is inspected.

## New-session handoff
At every new work session:
1. Read this file, BOT_CONSTITUTION.md and VALIDATION_AND_FAILURE_RULES.md.
2. Inspect current branch, base commit and PR state.
3. Re-check protected PR/file boundaries before any write.
4. Resume only from verified repository state; never rely on chat memory alone.

## Change log
- 2026-11-29: Created isolated branch and initial operating, validation and handoff documents. No APA production pages/assets/scripts/workflows intentionally modified. No PR created, no merge, no deployment.