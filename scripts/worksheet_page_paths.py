"""Collision-safe mapping between worksheet PDFs and their landing pages."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import urlparse


def _linked_pdf(page: Path, root: Path) -> Path | None:
    if not page.is_file():
        return None
    text = page.read_text(encoding="utf-8", errors="ignore")
    patterns = (
        r'<a\b(?=[^>]*\bdownload(?:\s|=|>))[^>]*\bhref=["\'](?:\.\./)?(worksheets/[^"\']+)["\']',
        r'href=["\'](?:\.\./)?(worksheets/[^"\']+)["\']',
    )
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            relative = match.group(1).split("#", 1)[0].split("?", 1)[0]
            candidate = (root / relative).resolve()
            if candidate.is_file():
                return candidate
    return None


def same_pdf_content(first: Path, second: Path) -> bool:
    first = Path(first)
    second = Path(second)
    if not first.is_file() or not second.is_file():
        return False
    if first.resolve() == second.resolve():
        return True
    if first.stat().st_size != second.stat().st_size:
        return False
    return hashlib.sha256(first.read_bytes()).digest() == hashlib.sha256(second.read_bytes()).digest()


def duplicate_pdf_target(pdf: Path, page: Path, root: Path) -> Path | None:
    """Return the page-linked PDF when pdf is an identical, redundant copy."""
    linked = _linked_pdf(Path(page), Path(root).resolve())
    candidate = Path(pdf).resolve()
    if linked and linked.resolve() != candidate and same_pdf_content(linked, candidate):
        return linked
    return None


def is_duplicate_pdf_copy(pdf: Path, page: Path, root: Path) -> bool:
    """Return True when a PDF is an identical copy, not the file linked by its page."""
    return duplicate_pdf_target(pdf, page, root) is not None


def page_matches_pdf(page: Path, pdf: Path, root: Path) -> bool:
    linked = _linked_pdf(Path(page), Path(root).resolve())
    return bool(linked and same_pdf_content(linked, Path(pdf)))


def _canonical_page(page: Path, root: Path) -> Path | None:
    if not page.is_file():
        return None
    text = page.read_text(encoding="utf-8", errors="ignore")
    tag = re.search(r'<link\b(?=[^>]*\brel=["\']canonical["\'])[^>]*>', text, re.IGNORECASE)
    if not tag:
        return None
    href = re.search(r'\bhref=["\']([^"\']+)["\']', tag.group(0), re.IGNORECASE)
    if not href:
        return None
    parsed = urlparse(href.group(1))
    if parsed.netloc and parsed.netloc.lower() != "aussieprimaryacademy.github.io":
        return None
    path = parsed.path
    marker = "/aussie-primary-academy/"
    if marker in path:
        relative = path.split(marker, 1)[1]
    elif path.startswith("/"):
        relative = path.lstrip("/")
    else:
        try:
            relative = (page.parent / path).resolve().relative_to(Path(root).resolve()).as_posix()
        except ValueError:
            return None
    candidate = (Path(root).resolve() / relative).resolve()
    return candidate if candidate.is_file() else None


def page_is_indexable(page: Path, root: Path) -> bool:
    page = Path(page)
    if not page.is_file():
        return False
    text = page.read_text(encoding="utf-8", errors="ignore")
    robots = re.search(
        r'<meta\b(?=[^>]*\bname=["\']robots["\'])[^>]*\bcontent=["\']([^"\']+)["\']',
        text,
        re.IGNORECASE,
    )
    if robots and "noindex" in robots.group(1).lower():
        return False
    canonical = _canonical_page(page, Path(root).resolve())
    return canonical is None or canonical.resolve() == page.resolve()



_PAGE_PDF_INDEX: dict[tuple[str, str], dict[bytes, list[Path]]] = {}


def find_existing_page_for_pdf(pdf: Path, root: Path, pages_root: Path) -> Path | None:
    """Find an existing indexable page that links to this exact PDF content.

    This deliberately returns None when no verified page exists. Callers must
    then offer the direct PDF download without inventing a landing-page URL.
    Identical PDF copies may share a page because their SHA-256 content matches.
    """
    root = Path(root).resolve()
    pdf = Path(pdf)
    if not pdf.is_absolute():
        pdf = root / pdf
    pdf = pdf.resolve()
    pages_root = Path(pages_root)
    if not pages_root.is_absolute():
        pages_root = root / pages_root
    if not pdf.is_file() or not pages_root.is_dir():
        return None

    cache_key = (str(root), str(pages_root.resolve()))
    index = _PAGE_PDF_INDEX.get(cache_key)
    if index is None:
        index = {}
        for page in sorted(pages_root.rglob("*.html")):
            linked = _linked_pdf(page, root)
            if not linked or not page_is_indexable(page, root):
                continue
            digest = hashlib.sha256(linked.read_bytes()).digest()
            index.setdefault(digest, []).append(page.resolve())
        _PAGE_PDF_INDEX[cache_key] = index

    digest = hashlib.sha256(pdf.read_bytes()).digest()
    candidates = index.get(digest, [])
    if not candidates:
        return None

    # Prefer the page linked to this exact file; otherwise use a stable path
    # for a byte-identical duplicate PDF.
    candidates = sorted(
        candidates,
        key=lambda page: (
            0 if (_linked_pdf(page, root) or Path()).resolve() == pdf else 1,
            len(page.as_posix()),
            page.as_posix().lower(),
        ),
    )
    for candidate in candidates:
        if page_is_indexable(candidate, root) and page_matches_pdf(candidate, pdf, root):
            return candidate
    return None


def _unique_page(pdf: Path, root: Path, worksheets_root: Path, pages_root: Path) -> Path:
    relative = Path(pdf).resolve().relative_to(Path(worksheets_root).resolve()).with_suffix("").as_posix()
    slug = re.sub(r"[^a-z0-9]+", "-", relative.lower()).strip("-")
    candidate = Path(pages_root) / f"free-printable-{slug}-worksheet.html"
    if candidate.exists() and not page_matches_pdf(candidate, pdf, root):
        digest = hashlib.sha256(Path(pdf).read_bytes()).hexdigest()[:8]
        candidate = Path(pages_root) / f"free-printable-{slug}-{digest}-worksheet.html"
    if candidate.exists() and not page_matches_pdf(candidate, pdf, root):
        raise RuntimeError(f"Unique worksheet page path is already owned by another PDF: {candidate}")
    return candidate


def resolve_page_path(
    pdf: Path,
    base_page: Path,
    root: Path,
    worksheets_root: Path,
    pages_root: Path,
) -> Path:
    """Keep an existing page only when it serves this PDF (or identical PDF bytes).

    If another, different worksheet already owns the legacy title-based URL,
    give this PDF a deterministic path containing its year/subject/file path.
    """
    root = Path(root).resolve()
    pdf = Path(pdf)
    if not pdf.is_absolute():
        pdf = root / pdf
    pdf = pdf.resolve()
    worksheets_root = Path(worksheets_root)
    if not worksheets_root.is_absolute():
        worksheets_root = root / worksheets_root
    pages_root = Path(pages_root)
    if not pages_root.is_absolute():
        pages_root = root / pages_root
    base_page = Path(base_page)
    if not base_page.is_absolute():
        base_page = root / base_page

    if base_page.exists():
        canonical = _canonical_page(base_page, root)
        if canonical and page_matches_pdf(canonical, pdf, root) and page_is_indexable(canonical, root):
            return canonical
        if page_matches_pdf(base_page, pdf, root) and page_is_indexable(base_page, root):
            return base_page

    unique_page = _unique_page(pdf, root, worksheets_root, pages_root)
    if unique_page.exists():
        canonical = _canonical_page(unique_page, root)
        if canonical and page_matches_pdf(canonical, pdf, root) and page_is_indexable(canonical, root):
            return canonical
        if page_matches_pdf(unique_page, pdf, root) and page_is_indexable(unique_page, root):
            return unique_page
    if base_page.exists():
        return unique_page
    return base_page

# TEMPORARY HOLD (Batch 1, 22 December 2026) -- owner-approved de-promotion.
# Exact repo-relative PDF paths whose download must NOT be re-added to the
# catalogue (generate-worksheet-index.py) or year-hub cards
# (generate-year-pages.py) while the worksheet is being corrected.
# Rules: exact paths only (no substrings/globs/titles/codes); one line per
# resource with its removal condition; adding/removing a line needs owner
# approval. validate_temporary_holds() fails loudly on a typo/missing file
# so a hold can never silently do nothing. This only stops generator
# re-promotion: the PDF file/URL stays live, and hand-written download
# anchors on landing/hub/blog pages must be removed separately -- the
# generators never strip manual anchors.
TEMPORARY_HOLD_PDFS = frozenset({
    # Electrical Circuits: remove when the corrected premium PDF is live at this same filename.
    "worksheets/year-6/science/year6-electrical-circuits-worksheet-free-printable-australia-colour.pdf",
    # Year 1 Compare: remove when the owner-approved corrected PDF is live at this same filename.
    "worksheets/year-1/maths/year-1-maths-compare-length-mass-capacity-duration-ac9m1m01-free-printable.pdf",
    # Year 1 Measure: remove when the owner-approved corrected PDF is live at this same filename.
    "worksheets/year-1/maths/year-1-maths-measure-length-uniform-informal-units-ac9m1m02-free-printable.pdf",
    # STAGED, NOT ACTIVE: NAPLAN Reading -- uncomment only if Plan B/B+ is
    # triggered (decision point 29 December 2026); remove when corrected PDF is live.
    # "worksheets/year-5/english/naplan-practice-reading-worksheet-year-5-free-printable-australia.pdf",
})


def is_temporarily_held_pdf(pdf: Path, root: Path, holds=None) -> bool:
    """True only for an exact TEMPORARY_HOLD_PDFS repo-relative path."""
    try:
        relative = Path(pdf).resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return False
    return relative in (TEMPORARY_HOLD_PDFS if holds is None else holds)


def validate_temporary_holds(root: Path, holds=None) -> tuple:
    """Fail loudly if any hold path is malformed or its PDF does not exist.

    A typo'd hold would otherwise match nothing and the defective worksheet
    would silently return to the catalogue/hubs. Generators call this before
    writing anything. Consequence: deleting a held PDF requires removing its
    hold line in the same change, or generation stops with this error.
    """
    active = TEMPORARY_HOLD_PDFS if holds is None else holds
    problems = []
    for relative in sorted(active):
        parts = Path(relative).parts
        if (
            relative != Path(relative).as_posix()
            or "\\" in relative
            or ".." in parts
            or not relative.startswith("worksheets/")
            or not relative.endswith(".pdf")
        ):
            problems.append(f"invalid temporary hold path (exact worksheets/.../*.pdf required): {relative!r}")
        elif not (Path(root) / relative).is_file():
            problems.append(f"temporary hold PDF does not exist (typo or deleted file?): {relative}")
    if problems:
        raise RuntimeError(
            "ERROR: temporary hold validation failed; refusing to generate:\n"
            + "\n".join(problems)
        )
    return tuple(sorted(active))
