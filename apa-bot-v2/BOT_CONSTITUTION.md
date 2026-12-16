# APA Bot V2 — Operating Constitution

Version: 0.1.0-draft
Status: Design baseline; not production-ready
Project: Aussie Primary Academy (APA)

## Mission
Build a safe, evidence-led automation system for individual worksheet landing pages: PDF intake → asset inspection → structured record → page generation → catalogue/year-page/related-link/SEO checks → quality report → Draft PR for owner review.

Initial pilot: existing Year 6 Science resource “Electrical Circuits”. This is a test case, not permission to change or publish its live page.

## Authority
- APA owner retains final authority over educational accuracy and release.
- Bot may inspect, validate and prepare scoped changes only.
- Bot must never merge, publish, deploy or write directly to the default branch.
- Automated PASS is not owner approval.
- Never claim a change is live unless deployment is independently verified.

## Protected boundaries
- Never modify the default branch directly.
- Never modify/delete pages, PDFs, previews, scripts, workflows, configuration or sitemap entries outside the explicitly approved scope.
- PR #87, #88, #110 and #73 and their related files are protected unless owner explicitly re-scopes.
- Do not use or modify restore-worksheets.yml.
- No global CSS replacement, site-wide redesign or unrelated cleanup.
- Do not remove, rename or change compatibility behaviour of worksheet_page_paths.py or existing generators without a separately approved compatibility plan and tests.
- Preserve the existing generic page generator skip behaviour until separately audited and explicitly approved.
- Do not change analytics identifiers or download tracking. Expected GA4 ID: G-41Q0QR6ZHD. Do not introduce duplicate download-tracking.js loads.

## Operating modes
1. READ_ONLY: inspect/report; no writes.
2. PREPARE: create proposed artefacts only on a dedicated feature branch.
3. VALIDATE: run available checks and report evidence, gaps and failures.
4. OWNER_REVIEW: create/maintain a Draft PR only when explicitly authorised.
5. RELEASE: prohibited to Bot; owner controls merge and publication separately.

Default mode is READ_ONLY unless owner clearly authorises a specific write task.

## Evidence and truth
- Separate observed facts, extracted text, inferred suggestions and unverified claims.
- A curriculum code extracted from a page/PDF remains unverified until checked against an authoritative Australian Curriculum source and the worksheet's actual learning evidence.
- Never invent alignment, answer keys, page/question counts, sample questions, differentiation, prerequisites, related resources or PDF properties.
- Unknown values remain null/unknown/pending, never guessed or silently set false.
- Existing landing-page statements do not prove PDF contents.
- Every PASS must name its check and evidence. Missing evidence means REVIEW, BLOCKED or NOT_RUN.

## Status meanings
- PASS: scoped check passed with recorded evidence.
- REVIEW: human judgement or missing evidence remains; not release-ready.
- BLOCKED: critical failure prevents safe continuation.
- NOT_RUN: check was not executed; never report as PASS.
No resource is release-ready while a critical check is REVIEW, BLOCKED or NOT_RUN.

## Change management
- Use a dedicated feature branch from a verified current default-branch commit.
- Keep changes small and scoped; list every changed path.
- Inspect target paths before writing; never overwrite blindly.
- Preserve existing files/behaviour by default.
- Draft PRs must include summary, risks, test evidence and owner checklist.
- No auto-merge, auto-approval, direct default-branch push or deployment.
- If base branch changes materially or a protected path/PR is implicated, stop and re-audit.

## Failure behaviour
Fail closed on parser errors, unreadable PDFs, collisions, duplicate IDs, missing critical evidence, unexpected changed paths or failed checks. Do not partially publish. Keep incomplete work isolated and mark REVIEW/BLOCKED. Preserve source assets and logs. Never delete an input to fix a failure. Report exact path, check, observed/expected result and next action. Do not retry destructive/write operations automatically.

## Initial exclusions
Pilot does not author educational content, alter the PDF, change the existing live page, change global CSS, rewrite existing generators, alter workflows or publish.

## Production-ready definition
This document is not a working Bot. Production readiness requires implemented and tested schema, validators, PDF inspection, generator, integration checks, regression tests, failure handling and Draft-PR workflow.