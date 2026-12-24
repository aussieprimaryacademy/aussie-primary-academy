# APA Individual Learning Page Quality Audit

**Audit started:** 24 December 2026  
**Repository baseline:** `main`  
**Inventory:** 376 individual Year 1–6 HTML pages  
**Status:** In progress — this is an audit record, not a claim that all pages have been reviewed.

## Inventory

| Year | Individual HTML pages |
|---|---:|
| Year 1 | 92 |
| Year 2 | 48 |
| Year 3 | 64 |
| Year 4 | 52 |
| Year 5 | 56 |
| Year 6 | 64 |
| **Total** | **376** |

The companion CSV register contains one row per page. Pages not yet examined remain marked **Not reviewed**.

## Quality benchmark

Use strong Year 6 examples (including the Year 6 Angles page) as a reference for completeness, not as copy-and-paste templates. Keep explanations, vocabulary, task complexity and independence age-appropriate.

Review each page for:
1. Accurate page title, H1, search description and social metadata.
2. Clear learning intention and student-friendly success criteria.
3. Correct Australian Curriculum version, year level, code and descriptor — or an honest **supplementary** label when there is no direct match.
4. Accurate worksheet preview, PDF download and answer-key claims.
5. Clear teaching/explanation content, not just a list of worksheet skills.
6. Key vocabulary and worked examples or a simple learning strategy.
7. Teacher, parent/carer and homeschool guidance where useful.
8. Support, core and extension pathways.
9. Common misconceptions, checking or reflection prompts.
10. Relevant internal links, accessible headings, mobile layout and working page assets.

## Early structural sample

The following pages received an initial structural review only. This did **not** include a complete PDF-content or live-rendering verification.

- Year 1: 2D Shapes; Addition Within 20; Alphabetical Order; At the Beach; Proper Nouns; Day and Night Sky.
- Year 2: Addition Within 100; Common and Proper Nouns.
- Year 3: Addition and Subtraction Strategies.
- Year 4: Area and Perimeter.
- Year 5: Persuasive Writing.
- Year 6: Angles; The Ethics of Zoos; Active and Passive Voice; Complex Punctuation; Adding and Subtracting Fractions.

Initial observation: some Year 1–5 pages already contain learning intentions, success criteria, vocabulary, teacher/family guidance and differentiation. They should not be rewritten merely to make them resemble another page. The audit must identify actual gaps.

## Year 1 batch PR #264 — review hold

PR #264 is open as a draft and has not been merged. The following issues were found during the first pass:

- **Day and Night Sky:** page now displays AC9S1U02, but the linked preview/PDF filenames contain AC9S1U03. Verify the PDF content and printed curriculum label before approval.
- **Addition Within 20:** page now displays AC9M1N06, which matches ACARA's revised F–2 Mathematics descriptor for addition/subtraction to 20. The PDF filename still contains the previous code AC9M1N04; inspect the PDF and update its printed code/metadata only if needed.
- **Skip Counting by 2s:** page uses revised code AC9M1N04; PDF filename retains older code AC9M1N02. Verify the PDF label/content.
- **Proper Nouns:** page uses AC9E1LA10, the descriptor covering punctuation and capital letters for familiar proper nouns; PDF filename retains AC9E1LA06. Verify PDF label/content.
- **Life Cycles:** page correctly labels the resource supplementary in its visible content, but its asset filename still carries AC9S1U02, a Year 1 daily/seasonal change descriptor. Keep supplementary status; do not present this code as direct alignment.
- **Number Lines and Number Charts to 120:** page displays AC9M1N01 only. The revised curriculum has a separate AC9M1N02 descriptor specifically for locating and representing numbers on a number line. Review the worksheet tasks and align the page to the relevant descriptor(s).
- **Alphabetical Order:** page appropriately avoids claiming a one-to-one Year 1 descriptor; retain supplementary wording unless a direct match is evidenced.
- **Singular and Plural Nouns:** page currently claims AC9E1LA07 and AC9E1LY15. Verify both descriptor texts and the worksheet tasks before retaining both codes.

These are review findings, not all confirmed PDF errors. File-name codes can be legacy identifiers; the PDF's actual printed content and answer pages must be inspected before deciding whether to rename assets or revise curriculum claims.

## Official curriculum reference

ACARA published revised Foundation–Year 2 Mathematics content on 15 December 2026. For Year 1, the revised content includes:
- AC9M1N01 — name, represent and order numbers from zero to 120.
- AC9M1N02 — locate and represent numbers on a number line.
- AC9M1N04 — skip count by twos, fives and tens, up to 120.
- AC9M1N06 — add and subtract numbers to 20 using part-part-whole knowledge and calculation strategies.

The page audit must use the revised F–2 Mathematics content for current Year 1 and Year 2 Maths claims, while checking the implementation context and the actual resource before updating old PDFs.

## Approval rule

No page or batch is marked **Verified** until the page, curriculum claim, PDF/preview assets, links and relevant layout checks have been checked together. No draft batch is merged solely because its HTML edits look complete.
