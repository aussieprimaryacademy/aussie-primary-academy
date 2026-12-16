# APA Bot V2 — Validation and Failure Rules

Version: 0.1.0-draft
Status: Draft rules; validator not implemented.

## Validation result contract
Every check returns: check_id; status (PASS/REVIEW/BLOCKED/NOT_RUN); severity (critical/major/advisory); evidence (exact path/page/line/hash/test output); observed; expected; message; next_action.

No PASS without evidence. Missing evidence is NOT_RUN or REVIEW, never PASS.

## 1. Intake and file safety — critical
- Approved source PDF exists, is readable and non-empty.
- Record actual file size, page count and SHA-256.
- Destination is inside approved worksheet asset area.
- Resource ID and filename are valid and unique.
- Never overwrite an existing destination; collisions are BLOCKED.
- Check exact hash duplicates and flag likely near-duplicates for REVIEW.
Unreadable/corrupt PDF, unsafe path, unexpected destination, collision or duplicate identity → BLOCKED.

## 2. PDF content inspection
- Extract text page-by-page with page references.
- Identify student and answer/teacher pages only from evidence; never assume the last page is an answer key.
- Count questions/types only when reliably detectable; otherwise REVIEW.
- Preview must be a valid image of the intended source page; record dimensions and path.
- Missing, blank, corrupt or wrong-page preview → BLOCKED.
- Never modify the source PDF during inspection.
Human review is required for ambiguous diagrams, visual-only questions, answer correctness and educational suitability.

## 3. Metadata and structured record
- Required identity: stable resource_id, title, slug, year, subject and PDF path.
- Controlled values and schema version must validate.
- Paths must resolve to intended assets; identity must agree across title/path/record.
- Unknown facts use null plus explicit verification state.
- Record provenance for claims: PDF, current page, official curriculum source or owner input.
Missing required identity, invalid schema or contradictory identity → BLOCKED. Missing optional educational details → REVIEW, not fabricated.

## 4. Curriculum verification
- Extracted code is a candidate only.
- Verify code and descriptor against authoritative Australian Curriculum v9.0 source; record source and date.
- Separately assess whether actual worksheet tasks support the descriptor.
- Code existence and worksheet alignment are separate statuses.
- Never imply ACARA endorsement.
Unclear/partial alignment → REVIEW. Invalid code or material mismatch → BLOCKED from release pending owner correction.

## 5. Page generation
- Use a versioned approved template only.
- Escape PDF-derived text before HTML insertion.
- Validate page structure, title, description, canonical, metadata, structured data and internal links.
- PDF/preview links must resolve to exact approved assets.
- Verify GA4 ID G-41Q0QR6ZHD and download-tracking.js is loaded no more than once where applicable.
- No placeholders, fabricated FAQs, invented answer-key claims or unverified curriculum claims.
- No new dependencies or global CSS changes in pilot.
- Identical inputs/template version must produce deterministic output.
Malformed HTML, broken assets, duplicate analytics load, invalid canonical or unsafe escaping → BLOCKED.

## 6. Site integration
- Catalogue/year-page entries point to exact resource and occur once.
- Related links use verified resource IDs and resolve to real pages.
- Shared keywords alone do not establish a related resource; require rule evidence or owner review.
- Sitemap inclusion follows existing eligibility rules and requires a published, indexable page.
- Draft/unapproved resource must never enter production sitemap.
- Check duplicate URLs, broken links and accidental removals.
Unexpected sitemap changes or protected-file changes → BLOCKED.

## 7. Regression and scope
- Compare changed paths with explicit allowlist; any out-of-scope path → BLOCKED.
- Run relevant existing tests without changing their definitions.
- Test parser/generator compatibility before any refactor.
- Verify protected PRs/files remain untouched.
- Tests unavailable or not run are NOT_RUN.

## 8. Release gate
READY_FOR_OWNER_REVIEW only when all critical automated checks PASS, unresolved human checks are explicitly listed, no critical BLOCKED/NOT_RUN remains, changes are isolated on feature branch, and change summary plus revert guidance exist.
This status does not mean published. Owner approval and merge remain separate manual steps.

## 9. Error handling
- Stop affected resource on critical failure.
- Never silently skip failed checks.
- Do not generate page if source identity/integrity is uncertain.
- Do not integrate site if generated page fails validation.
- Keep logs/temp files outside production asset folders.
- Automatically retry read-only operations only; writes require explicit bounded authorisation.
- Ambiguous/incomplete tool results → REVIEW/NOT_RUN.
- Never claim a test passed unless it actually ran and result was observed.

## 10. Required resource report
Include resource ID; source path and SHA-256; check statuses; curriculum evidence; page/preview outputs; changed paths; regression results; unresolved questions; owner actions; and explicit NOT PUBLISHED / NOT MERGED statement.