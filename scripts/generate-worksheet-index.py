#!/usr/bin/env python3
"""Generate the auto-managed worksheet catalogue.

The catalogue page (worksheets.html) stays light: card data is written to
catalogue-data.json and rendered by JavaScript with the same search and
filter behaviour. Entry order in the JSON arrays:
title, level, yearFilter, subject, skill, region, page, pdf, colour,
endOfYear (1/0), searchExtra (curriculum codes + filename stem).
"""

from html import escape
from pathlib import Path
import json
import re
from worksheet_page_paths import page_matches_pdf, page_is_indexable, same_pdf_content, duplicate_pdf_target, find_existing_page_for_pdf, is_temporarily_held_pdf, validate_temporary_holds

ROOT = Path(__file__).resolve().parent.parent
WORKSHEETS_DIR = ROOT / "worksheets"
PAGE = ROOT / "worksheets.html"
DATA = ROOT / "catalogue-data.json"
START = "<!-- AUTO-WORKSHEETS:START -->"
END = "<!-- AUTO-WORKSHEETS:END -->"

ACARA_RE = re.compile(r"^ac9[a-z0-9]+$", re.IGNORECASE)
CCSS_RE = re.compile(r"^(?:ccss|[k1-6](?:cc|oa|nbt|nf|md|g|rf|ri|rl|w|l|sl))[a-z0-9-]*$", re.IGNORECASE)
CODE_FIND_RE = re.compile(
    r"(?:ac9[a-z0-9]+|(?:ccss|[k1-6](?:cc|oa|nbt|nf|md|g|rf|ri|rl|w|l|sl))[a-z0-9-]*)",
    re.IGNORECASE,
)
DROP_WORDS = {
    "worksheet", "worksheets", "free", "printable", "pdf", "australia",
    "australian", "colour", "color", "with", "answers", "answer", "key",
    "final", "version", "copy",
}
SPECIAL = {
    "cvc": "CVC", "ela": "ELA", "naplan": "NAPLAN", "pdf": "PDF",
    "usa": "USA", "us": "USA",
}

SKILL_RULES = [
    ("memory-book", "Reflection"), ("transition", "Transition"),
    ("bushfires", "Extreme Weather"), ("extreme-weather", "Extreme Weather"),
    ("water-safety", "Water Safety"), ("swimming", "Water Safety"),
    ("fractions", "Fractions"), ("fraction", "Fractions"),
    ("phonics", "Phonics"), ("cvc", "Phonics"),
    ("reading", "Reading"), ("comprehension", "Reading"),
    ("naplan", "NAPLAN"),
    ("measurement", "Measurement"), ("metric", "Measurement"),
    ("length", "Measurement"), ("mass", "Measurement"), ("capacity", "Measurement"),
    ("time", "Time"), ("money", "Money"),
    ("addition", "Number"), ("subtraction", "Number"),
    ("multiplication", "Number"), ("division", "Number"),
    ("number", "Number"), ("place-value", "Number"), ("place value", "Number"),
    ("spelling", "Spelling"), ("grammar", "Grammar"),
    ("apostrophe", "Grammar"), ("punctuation", "Grammar"),
    ("letter-formation", "Writing"), ("writing", "Writing"),
    ("sentences", "Writing"), ("sentence", "Writing"),
    ("science", "Science"),
]


def level_and_subject(path: Path) -> tuple[str, str, str]:
    parts = [part.lower() for part in path.parts]
    if "end-of-year-worksheets" in parts:
        stem = path.stem.lower()
        if "year-6-secondary-school-transition" in stem: return "Australia", "Year 6", "Transition"
        if "years-1-2-my-school-year-memory-book" in stem: return "Australia", "Years 1–2", "Wellbeing"
        if "years-1-2-school-swimming" in stem: return "Australia", "Years 1–2", "HPE"
        if "years-3-6-my-school-year-memory-book" in stem: return "Australia", "Years 3–6", "Wellbeing"
        if "years-3-6-school-swimming" in stem: return "Australia", "Years 3–6", "HPE"
    region = "USA" if "usa" in parts or path.name.lower().startswith(("us-", "usa-")) else "Australia"
    level = "Worksheet"
    for part in parts:
        if part == "kindergarten":
            level = "Kindergarten"
            break
        if part == "foundation":
            level = "Foundation"
            break
        match = re.fullmatch(r"(?:year|grade)[-_ ]?(\d)", part)
        if match:
            label = "Grade" if region == "USA" else "Year"
            level = f"{label} {match.group(1)}"
            break

    stem = path.stem.lower()
    if "water-safety-swimming-workbook-year-3-4" in stem:
        return region, "Year 3–4", "HPE"
    if "bushfires-floods-extreme-weather-workbook-year-5-6" in stem:
        return region, "Year 5–6", "Science"

    subject_map = {
        "math": "Math", "maths": "Maths", "ela": "ELA", "english": "English",
        "science": "Science", "reading": "Reading", "writing": "Writing", "phonics": "Phonics",
    }
    subject = next((subject_map[p] for p in parts if p in subject_map), "Worksheet")
    return region, level, subject


def human_title(path: Path, level: str, subject: str) -> str:
    stem = path.stem.lower()
    curated_titles = {
        "year-6-secondary-school-transition-workbook-free-printable": "Secondary School Transition Workbook",
        "years-1-2-my-school-year-memory-book-free-printable": "My School Year Memory Book",
        "years-1-2-school-swimming-preparation-reflection-pack-free-printable": "School Swimming Preparation & Reflection Pack",
        "years-3-6-my-school-year-memory-book-free-printable": "My School Year Memory Book",
        "years-3-6-school-swimming-preparation-reflection-pack-free-printable": "School Swimming Preparation & Reflection Pack",
    }
    if stem in curated_titles: return curated_titles[stem]
    if "water-safety-swimming-workbook-year-3-4" in stem:
        return "Water Safety & Swimming Workbook"
    if "bushfires-floods-extreme-weather-workbook-year-5-6" in stem:
        return "Bushfires, Floods & Extreme Weather Workbook"
    words = re.split(r"[-_]+", path.stem)
    kept: list[str] = []
    skip = {
        "us", "usa", "foundation", "math", "maths", "ela", "english",
        "science", "reading", "writing", "phonics",
    }
    skip.update(level.lower().split())
    skip.update(subject.lower().split())
    for word in words:
        low = word.lower()
        if low in skip or low in DROP_WORDS or low.isdigit():
            continue
        if ACARA_RE.fullmatch(low) or CCSS_RE.fullmatch(low) or re.fullmatch(r"[a-z]\d[a-z]?", low):
            continue
        if re.fullmatch(r"(?:year|grade)\d", low):
            continue
        kept.append(SPECIAL.get(low, low.capitalize()))
    title = " ".join(kept).strip()
    return title or f"{level} {subject} Practice"


def skill_for(path: Path, title: str, subject: str) -> str:
    haystack = f"{path.as_posix()} {title} {subject}".lower()
    for needle, skill in SKILL_RULES:
        if needle in haystack:
            return skill
    return subject if subject not in {"Worksheet", "Math"} else "General"


def codes_from_name(path: Path) -> str:
    """Extract ACARA / CCSS style codes from filename so they are searchable."""
    found = CODE_FIND_RE.findall(path.stem)
    return " ".join(dict.fromkeys(found))


def page_for_pdf(path: Path, level: str) -> str | None:
    """Return the exact individual worksheet page path used by generate-worksheet-pages.py."""
    curated = {
        "year-6-secondary-school-transition-workbook-free-printable": "pages/free-printable-secondary-school-transition-workbook-worksheet.html",
        "years-1-2-my-school-year-memory-book-free-printable": "pages/free-printable-years-1-2-my-school-year-memory-book-worksheet.html",
        "years-1-2-school-swimming-preparation-reflection-pack-free-printable": "pages/free-printable-years-1-2-school-swimming-preparation-reflection-pack-worksheet.html",
        "years-3-6-my-school-year-memory-book-free-printable": "pages/free-printable-years-3-6-my-school-year-memory-book-worksheet.html",
        "years-3-6-school-swimming-preparation-reflection-pack-free-printable": "pages/free-printable-years-3-6-school-swimming-preparation-reflection-pack-worksheet.html",
        "foundation_summer_school_holiday_learning_pack": "pages/foundation-summer-school-holiday-learning-pack-free-printable.html",
        "year_1_summer_school_holiday_learning_pack": "pages/year-1-summer-school-holiday-learning-pack-free-printable.html",
        "year_2_summer_school_holiday_learning_pack": "pages/year-2-summer-school-holiday-learning-pack-free-printable.html",
        "year-6-maths-same-area-different-perimeter-worksheet-ac9m6m02-free-printable-colour": "pages/year-6-maths-same-area-different-perimeter.html",
        "year-6-maths-base-and-perpendicular-height-extension-worksheet-ac9m7m01-free-printable-colour": "pages/year-6-extension-base-and-perpendicular-height.html",
    }
    curated_path = curated.get(path.stem.lower())
    if curated_path:
        candidate = ROOT / curated_path
        if candidate.is_file() and page_matches_pdf(candidate, path, ROOT) and page_is_indexable(candidate, ROOT):
            return curated_path
    name = path.stem
    clean = re.sub(r"^(us|usa)-", "", name, flags=re.I)
    clean = re.sub(r"^(grade|year)-?\d+-", "", clean, flags=re.I)
    clean = re.sub(r"^(math|maths|ela|english|science)-", "", clean, flags=re.I)
    clean = re.sub(r"-ccss-[a-z0-9-]+-free-printable$", "", clean, flags=re.I)
    clean = re.sub(r"-ac9[a-z0-9]+-free-printable$", "", clean, flags=re.I)
    clean = re.sub(r"-free-printable$", "", clean, flags=re.I)
    slug = re.sub(r"[^a-z0-9]+", "-", clean.lower()).strip("-")
    if "school-holiday-learning-pack" in slug or "learning-pack" in slug:
        level_slug = re.sub(r"[^a-z0-9]+", "-", level.lower()).strip("-")
        slug = f"{level_slug}-{slug}"
    page_name = f"free-printable-{slug}-worksheet.html"
    page_name = page_name.replace("-worksheet-worksheet.html", "-worksheet.html")
    # Only expose a View Worksheet link when an existing indexable page is
    # verified to serve this exact PDF (or byte-identical PDF content).
    existing_page = find_existing_page_for_pdf(path, ROOT, ROOT / "pages")
    return existing_page.relative_to(ROOT).as_posix() if existing_page else None


def existing_card_colours(text: str) -> dict[str, str]:
    """Keep the existing thumbnail colour for each PDF when regenerating cards."""
    colours = {}
    if DATA.is_file():
        try:
            for entry in json.loads(DATA.read_text(encoding="utf-8")):
                if len(entry) > 8 and entry[7] and entry[8]:
                    colours[entry[7]] = entry[8]
        except (ValueError, TypeError):
            pass
    for line in text.splitlines():
        pdf_match = re.search(r'href="([^"]+\.pdf)"', line, re.I)
        colour_match = re.search(r'<div class="thumb (c[1-4])">', line, re.I)
        if pdf_match and colour_match:
            colours[pdf_match.group(1)] = colour_match.group(1)
    return colours


def card_data(path: Path, index: int, colours: dict[str, str] | None = None) -> list:
    rel = path.relative_to(ROOT).as_posix()
    region, level, subject = level_and_subject(path.relative_to(WORKSHEETS_DIR))
    title = human_title(path, level, subject)
    skill = skill_for(path, title, subject)
    stem = path.stem.lower()
    if "base-and-perpendicular-height-extension" in stem:
        title = "Base and Perpendicular Height (Year 6 Extension)"
        skill = "Year 7 Extension"
    elif "same-area-different-perimeter" in stem:
        title = "Same Area, Different Perimeter"
        skill = "Measurement"
    colour = (colours or {}).get(rel, f"c{index % 4 + 1}")
    search_extra = f"{codes_from_name(path)} {path.stem}".strip()
    year_filter = {"Years 1\u20132": "Year 1|Year 2", "Years 3\u20136": "Year 3|Year 4|Year 5|Year 6", "Year 3\u20134": "Year 3|Year 4", "Year 5\u20136": "Year 5|Year 6"}.get(level, level)
    is_end_of_year = (
        "end-of-year-worksheets" in path.parts
        or "school-holiday-learning-pack" in stem
        or "water-safety-swimming-workbook-year-3-4" in stem
        or "bushfires-floods-extreme-weather-workbook-year-5-6" in stem
    )
    page_path = page_for_pdf(path, level) or ""
    return [title, level, year_filter, subject, skill, region, page_path, rel,
            colour, 1 if is_end_of_year else 0, search_extra]


CATALOGUE_SCRIPT = '<script>\n(function () {\n  const list = document.getElementById(\'worksheet-results\');\n  const search = document.getElementById(\'worksheet-search\');\n  const year = document.getElementById(\'worksheet-year\');\n  const subject = document.getElementById(\'worksheet-subject\');\n  const skill = document.getElementById(\'worksheet-skill\');\n  const clear = document.getElementById(\'worksheet-clear-filters\');\n  const searchBtn = document.getElementById(\'worksheet-search-button\');\n  const count = document.getElementById(\'worksheet-results-count\');\n  const empty = document.getElementById(\'worksheet-no-results\');\n  const moreWrap = document.getElementById(\'worksheet-load-more-wrap\');\n  const more = document.getElementById(\'worksheet-load-more\');\n  const chips = Array.from(document.querySelectorAll(\'[data-skill-filter]\'));\n  const endOfYearFilter = document.getElementById(\'end-of-year-filter\');\n  let cards = [];\n  let endOfYearOnly = false;\n  const pageSize = 24;\n  let visibleLimit = pageSize;\n  let searchDebounce = null;\n  let filtersLockedByUser = false;\n  if (!list || !search || !year || !subject || !skill || !clear || !count || !empty || !moreWrap || !more) return;\n  function buildCard(entry) {\n    const title = entry[0], level = entry[1], yearFilter = entry[2], subj = entry[3],\n      skillName = entry[4], region = entry[5], page = entry[6], pdf = entry[7],\n      colour = entry[8], endOfYear = entry[9], searchExtra = entry[10];\n    const li = document.createElement(\'li\');\n    li.className = \'wcard auto-worksheet-card\';\n    li.dataset.region = region;\n    li.dataset.year = yearFilter;\n    li.dataset.subject = subj;\n    li.dataset.skill = skillName;\n    if (endOfYear) li.dataset.endOfYear = \'true\';\n    li.dataset.search = [title, skillName, level, subj, region, searchExtra].join(\' \');\n    const thumb = document.createElement(\'div\');\n    thumb.className = \'thumb \' + colour;\n    thumb.textContent = level + \' · \' + subj;\n    const body = document.createElement(\'div\');\n    body.className = \'body\';\n    const tag = document.createElement(\'p\');\n    tag.className = \'tag\';\n    tag.textContent = region + \' · \' + skillName + \' · Free PDF\';\n    const heading = document.createElement(\'h3\');\n    heading.textContent = title;\n    const actions = document.createElement(\'p\');\n    actions.className = \'card-actions\';\n    if (page) {\n      const view = document.createElement(\'a\');\n      view.className = \'btn btn-secondary btn-sm\';\n      view.href = page;\n      view.textContent = \'View Worksheet\';\n      actions.appendChild(view);\n      actions.appendChild(document.createTextNode(\' \'));\n    }\n    const download = document.createElement(\'a\');\n    download.className = \'btn btn-primary btn-sm\';\n    download.href = pdf;\n    download.setAttribute(\'download\', \'\');\n    download.target = \'_blank\';\n    download.rel = \'noopener\';\n    download.textContent = \'⬇ Download PDF\';\n    actions.appendChild(download);\n    body.appendChild(tag); body.appendChild(heading); body.appendChild(actions);\n    li.appendChild(thumb); li.appendChild(body);\n    li.hidden = true;\n    return li;\n  }\n  function normalise(value) { return (value || \'\').toLowerCase().trim(); }\n  function matches(card) {\n    const query = normalise(search.value);\n    const text = normalise(card.dataset.search || \'\');\n    return (!query || text.includes(query))\n      && (!year.value || (card.dataset.year || "").split("|").includes(year.value))\n      && (!subject.value || card.dataset.subject === subject.value)\n      && (!skill.value || card.dataset.skill === skill.value)\n      && (!endOfYearOnly || card.dataset.endOfYear === \'true\');\n  }\n  function applyFilters(resetLimit = true) {\n    if (resetLimit) visibleLimit = pageSize;\n    const matching = cards.filter(matches);\n    cards.forEach(card => { card.hidden = true; });\n    matching.slice(0, visibleLimit).forEach(card => { card.hidden = false; });\n    count.textContent = matching.length === 1 ? \'Showing 1 worksheet\' : `Showing ${matching.length} worksheets`;\n    empty.hidden = matching.length !== 0;\n    moreWrap.hidden = matching.length <= visibleLimit;\n    more.textContent = `Show more worksheets (${Math.min(pageSize, Math.max(0, matching.length - visibleLimit))})`;\n    chips.forEach(chip => chip.setAttribute(\'aria-pressed\', skill.value === chip.dataset.skillFilter ? \'true\' : \'false\'));\n    if (endOfYearFilter) endOfYearFilter.setAttribute(\'aria-pressed\', endOfYearOnly ? \'true\' : \'false\');\n  }\n  function headerOffset() {\n    const header = document.querySelector(\'header.site\');\n    const h = header ? header.getBoundingClientRect().height : 0;\n    return Math.max(72, Math.round(h + 12));\n  }\n  function scrollToResults() {\n    const firstCard = document.querySelector(\'.auto-worksheet-card:not([hidden])\');\n    const target = firstCard || empty || count || document.getElementById(\'all-worksheet-downloads\');\n    if (!target) return;\n    const top = target.getBoundingClientRect().top + window.pageYOffset - headerOffset();\n    window.scrollTo({ top: Math.max(0, top), behavior: \'smooth\' });\n  }\n  function applyAndScroll(resetLimit = true) {\n    applyFilters(resetLimit);\n    requestAnimationFrame(() => { setTimeout(scrollToResults, 50); });\n  }\n  function runTextSearch() {\n    if (searchDebounce) clearTimeout(searchDebounce);\n    if (!filtersLockedByUser) { year.value = \'\'; subject.value = \'\'; skill.value = \'\'; }\n    applyAndScroll(true);\n  }\n  function onSearchInput() {\n    filtersLockedByUser = false;\n    if (searchDebounce) clearTimeout(searchDebounce);\n    searchDebounce = setTimeout(runTextSearch, 400);\n  }\n  function readQueryFromUrl() {\n    const params = new URLSearchParams(window.location.search);\n    const q = (params.get(\'q\') || \'\').trim();\n    const y = (params.get(\'year\') || \'\').trim();\n    const s = (params.get(\'subject\') || \'\').trim();\n    const sk = (params.get(\'skill\') || \'\').trim();\n    if (q) search.value = q;\n    if (y) { year.value = y; filtersLockedByUser = true; }\n    if (s) {\n      const matchingSubject = Array.from(subject.options).find(option => normalise(option.value) === normalise(s));\n      subject.value = matchingSubject ? matchingSubject.value : s;\n      filtersLockedByUser = true;\n    }\n    if (sk) { skill.value = sk; filtersLockedByUser = true; }\n    return Boolean(q || y || s || sk);\n  }\n  search.addEventListener(\'input\', onSearchInput);\n  search.addEventListener(\'keydown\', (e) => { if (e.key === \'Enter\') { e.preventDefault(); runTextSearch(); } });\n  if (searchBtn) searchBtn.addEventListener(\'click\', runTextSearch);\n  [year, subject, skill].forEach(control => control.addEventListener(\'change\', () => { filtersLockedByUser = true; applyAndScroll(true); }));\n  clear.addEventListener(\'click\', () => {\n    if (searchDebounce) clearTimeout(searchDebounce);\n    search.value = \'\'; year.value = \'\'; subject.value = \'\'; skill.value = \'\';\n    endOfYearOnly = false; filtersLockedByUser = false;\n    if (window.history && window.history.replaceState) window.history.replaceState({}, \'\', window.location.pathname + window.location.hash);\n    applyAndScroll(true); search.focus();\n  });\n  chips.forEach(chip => chip.addEventListener(\'click\', () => {\n    if (searchDebounce) clearTimeout(searchDebounce);\n    skill.value = skill.value === chip.dataset.skillFilter ? \'\' : chip.dataset.skillFilter;\n    filtersLockedByUser = true; applyAndScroll(true);\n  }));\n  more.addEventListener(\'click\', () => { visibleLimit += pageSize; applyFilters(false); });\n  if (endOfYearFilter) endOfYearFilter.addEventListener(\'click\', () => {\n    if (searchDebounce) clearTimeout(searchDebounce);\n    endOfYearOnly = !endOfYearOnly; applyAndScroll(true);\n  });\n  fetch(\'catalogue-data.json\')\n    .then(response => { if (!response.ok) throw new Error(\'Catalogue data failed to load\'); return response.json(); })\n    .then(entries => {\n      const fragment = document.createDocumentFragment();\n      cards = entries.map(entry => { const card = buildCard(entry); fragment.appendChild(card); return card; });\n      list.appendChild(fragment);\n      const skills = [...new Set(cards.map(card => card.dataset.skill).filter(Boolean))].sort((a, b) => a.localeCompare(b));\n      skills.forEach(value => {\n        const option = document.createElement(\'option\');\n        option.value = value; option.textContent = value; skill.appendChild(option);\n      });\n      const hadUrlFilter = readQueryFromUrl();\n      applyFilters();\n      if (hadUrlFilter) requestAnimationFrame(() => { setTimeout(scrollToResults, 60); });\n    })\n    .catch(() => {\n      count.textContent = \'The worksheet catalogue could not load. Please refresh the page.\';\n      empty.hidden = false;\n    });\n})();\n</script>'


def generated_section(paths: list[Path], colours: dict[str, str] | None = None) -> str:
    return f"""{START}
<style>
.worksheet-search-button {{ min-height: 48px; white-space: nowrap; }}
@media (max-width: 850px) {{
  .worksheet-search-button {{ width: 100%; grid-column: 1 / -1; }}
}}
@media (max-width: 560px) {{
  .worksheet-filter-grid {{ grid-template-columns: 1fr; }}
}}
</style>
<section class="section" id="worksheet-catalogue" aria-labelledby="worksheet-catalogue-heading">
  <div class="wrap">
    <span id="worksheet-grid" aria-hidden="true"></span>
    <div class="worksheet-finder-panel">
      <div class="section-head"><div>
        <p class="eyebrow">Find exactly what you need</p>
        <h2 id="worksheet-catalogue-heading">Search the Worksheet Catalogue</h2>
        <p>Search by worksheet name or skill, then narrow the results by year, subject and topic.</p>
        <p class="catalogue-region-note">This catalogue contains Australian Curriculum resources. <a href="usa-worksheets.html">Browse the separate USA Common Core collection</a>.</p>
      </div></div>
      <div class="worksheet-filter-grid">
        <div class="worksheet-filter-field">
          <label for="worksheet-search">Search</label>
          <input id="worksheet-search" type="search" placeholder="e.g. fractions, phonics, measurement" autocomplete="off">
        </div>
        <div class="worksheet-filter-field">
          <label for="worksheet-year">Year</label>
          <select id="worksheet-year">
            <option value="">All years</option>
            <option>Foundation</option>
            <option>Year 1</option><option>Year 2</option><option>Year 3</option><option>Year 4</option><option>Year 5</option><option>Year 6</option>
            <option>Kindergarten</option>
            <option>Grade 1</option><option>Grade 2</option><option>Grade 3</option><option>Grade 4</option><option>Grade 5</option><option>Grade 6</option>
          </select>
        </div>
        <div class="worksheet-filter-field">
          <label for="worksheet-subject">Subject</label>
          <select id="worksheet-subject">
            <option value="">All subjects</option>
            <option>Maths</option><option>Math</option><option>English</option><option>ELA</option><option>Science</option><option>HPE</option><option>Wellbeing</option><option>Transition</option><option>Reading</option><option>Writing</option><option>Phonics</option>
          </select>
        </div>
        <div class="worksheet-filter-field">
          <label for="worksheet-skill">Topic / Skill</label>
          <select id="worksheet-skill"><option value="">All topics</option></select>
        </div>
        <button class="btn btn-secondary worksheet-clear-button" id="worksheet-clear-filters" type="button">Clear Filters</button>
        <button class="btn btn-primary worksheet-search-button" id="worksheet-search-button" type="button">Search Worksheets</button>
      </div>
      <div class="worksheet-quick-skills" aria-label="Popular skill collections">
        <button class="worksheet-skill-chip" type="button" data-skill-filter="Fractions" aria-pressed="false">Fractions Progression</button>
        <button class="worksheet-skill-chip" type="button" data-skill-filter="Phonics" aria-pressed="false">Phonics Sequence</button>
        <button class="worksheet-skill-chip" type="button" data-skill-filter="Reading" aria-pressed="false">Reading Comprehension Series</button>
        <button class="worksheet-skill-chip" type="button" data-skill-filter="Measurement" aria-pressed="false">Measurement</button>
        <button class="worksheet-skill-chip" type="button" data-skill-filter="NAPLAN" aria-pressed="false">NAPLAN Practice</button>
        <button class="worksheet-skill-chip" type="button" id="end-of-year-filter" aria-pressed="false">End of Year</button>
      </div>
      <div class="worksheet-filter-summary" aria-live="polite">
        <p id="worksheet-results-count">Showing {len(paths)} worksheets</p>
        <p>Use the filters to jump straight to a skill.</p>
      </div>
    </div>
  </div>
</section>

<section class="section" id="all-worksheet-downloads" aria-labelledby="all-worksheet-heading">
  <div class="wrap">
    <div class="section-head"><div>
      <p class="eyebrow">Automatically updated catalogue</p>
      <h2 id="all-worksheet-heading">All Worksheet Downloads</h2>
      <p>{len(paths)} free printable PDF worksheets and learning resources currently available.</p>
    </div></div>
    <ul class="grid-cards" id="worksheet-results"></ul>
    <noscript><p>Browse worksheets by year level using the links below, or enable JavaScript to search the full catalogue.</p></noscript>
    <div class="worksheet-no-results" id="worksheet-no-results" hidden>
      <strong>No worksheets match those filters.</strong>
      <p>Try a broader search or clear the filters to see all available worksheets.</p>
    </div>
    <div class="worksheet-load-more-wrap" id="worksheet-load-more-wrap" hidden>
      <button class="btn btn-secondary" id="worksheet-load-more" type="button">Show more worksheets</button>
    </div>
  </div>
</section>

""" + CATALOGUE_SCRIPT + f"""

{END}"""


def remove_legacy_finder(text: str) -> str:
    """Remove the older manually-maintained finder so only one filter UI remains."""
    pattern = r'\n<section class="section" id="worksheet-finder"[\s\S]*?</section>\n(?=\s*' + re.escape(START) + r')'
    return re.sub(pattern, "\n", text, count=1)


def remove_dead_filter_script(text: str) -> str:
    """Remove any leftover broken filter controller that used old element IDs."""
    pattern = (
        r'\n<script>\s*\(function\s*\(\)\s*\{\s*[\'"]use strict[\'\"];\s*'
        r'var catalogue = document\.querySelector\([\'"]#all-worksheet-downloads.*?</script>'
    )
    cleaned = re.sub(pattern, "\n", text, count=1, flags=re.DOTALL)
    return cleaned


def update_page(section: str) -> None:
    text = PAGE.read_text(encoding="utf-8")
    text = remove_legacy_finder(text)
    if START in text and END in text:
        before, remainder = text.split(START, 1)
        _, after = remainder.split(END, 1)
        after = remove_dead_filter_script(after)
        after = re.sub(
            r'\n<script>\s*\(function\s*\(\)\s*\{\s*[\'"]use strict[\'\"];[\s\S]*?worksheet-year-filter[\s\S]*?</script>',
            "\n",
            after,
            count=1,
        )
        updated = before + section + after
    else:
        anchor = '<section class="section" id="years">'
        if anchor not in text:
            raise SystemExit("ERROR: could not find the Year Level section in worksheets.html")
        updated = text.replace(anchor, section + "\n\n" + anchor, 1)
    PAGE.write_text(updated, encoding="utf-8")


def main() -> None:
    validate_temporary_holds(ROOT)
    candidate_paths = sorted(
        (path for path in WORKSHEETS_DIR.rglob("*.pdf") if path.is_file() and not re.search(r"answer[-_ ]?(?:guide|key)|answerkey", path.name, re.I) and level_and_subject(path.relative_to(WORKSHEETS_DIR))[0] == "Australia"),
        key=lambda path: path.relative_to(ROOT).as_posix().lower(),
    )
    held_paths = [path for path in candidate_paths if is_temporarily_held_pdf(path, ROOT)]
    for path in held_paths:
        print(f"Temporarily held, excluded from catalogue: {path.relative_to(ROOT).as_posix()}")
    candidate_paths = [path for path in candidate_paths if path not in held_paths]
    paths = []
    for path in candidate_paths:
        _, level, _ = level_and_subject(path.relative_to(WORKSHEETS_DIR))
        page_rel = page_for_pdf(path, level)
        page_file = ROOT / page_rel if page_rel else None
        duplicate_target = duplicate_pdf_target(path, page_file, ROOT) if page_file else None
        if duplicate_target:
            print(
                "Skipping duplicate PDF copy: "
                f"{path.relative_to(ROOT)}; canonical page links to "
                f"{duplicate_target.relative_to(ROOT)}"
            )
            continue
        paths.append(path)
    if not paths:
        raise SystemExit("ERROR: no worksheet PDFs found")
    if len({path.relative_to(ROOT).as_posix() for path in paths}) != len(paths):
        raise SystemExit("ERROR: duplicate worksheet paths found")
    current_page = PAGE.read_text(encoding="utf-8")
    colours = existing_card_colours(current_page)
    entries = [card_data(path, index, colours) for index, path in enumerate(paths)]
    DATA.write_text(json.dumps(entries, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    update_page(generated_section(paths, colours))
    result = PAGE.read_text(encoding="utf-8")
    data_text = DATA.read_text(encoding="utf-8")
    for held in validate_temporary_holds(ROOT):
        if f'"{held}"' in data_text:
            raise SystemExit(f"ERROR: temporarily held PDF leaked into catalogue: {held}")
    for path in paths:
        rel = path.relative_to(ROOT).as_posix()
        if f'"{rel}"' not in data_text:
            raise SystemExit(f"ERROR: missing generated link for {rel}")

    if __import__("os").getenv("REQUIRE_PAGE_MAP_VALIDATION") == "1":
        page_owners = {}
        for path in paths:
            _, level, _ = level_and_subject(path.relative_to(WORKSHEETS_DIR))
            page_rel = page_for_pdf(path, level)
            if page_rel:
                page_file = ROOT / page_rel
                if not page_file.is_file():
                    raise SystemExit(f"ERROR: individual worksheet page is missing: {page_rel} <- {path.relative_to(ROOT)}")
                if not page_matches_pdf(page_file, path, ROOT):
                    raise SystemExit(f"ERROR: worksheet page links to a different PDF: {page_rel} <- {path.relative_to(ROOT)}")
                if not page_is_indexable(page_file, ROOT):
                    raise SystemExit(f"ERROR: worksheet card points to a noindex or non-canonical page: {page_rel} <- {path.relative_to(ROOT)}")
                previous = page_owners.get(page_rel)
                if previous and not same_pdf_content(previous, path):
                    raise SystemExit(
                        f"ERROR: different PDFs share one worksheet page: {page_rel} "
                        f"({previous.relative_to(ROOT)} and {path.relative_to(ROOT)})"
                    )
                page_owners[page_rel] = path
            else:
                print(f"Direct-PDF-only card (no verified landing page): {path.relative_to(ROOT)}")
        print(f"Verified {len(paths)} worksheet PDFs against {len(page_owners)} collision-safe landing pages.")
    if any(entry[5] == "USA" for entry in entries):
        raise SystemExit("ERROR: USA Common Core resources must remain in the separate USA collection")
    if "readQueryFromUrl" not in result or "URLSearchParams" not in result:
        raise SystemExit("ERROR: URL query handler missing from generated page")
    if "searchDebounce" not in result:
        raise SystemExit("ERROR: debounced search scroll missing from generated page")
    if "worksheet-search-button" not in result:
        raise SystemExit("ERROR: Search Worksheets button missing from generated page")
    if "headerOffset" not in result:
        raise SystemExit("ERROR: header-offset scroll missing from generated page")
    if "worksheet-year-filter" in result:
        raise SystemExit("ERROR: dead filter IDs still present")
    print(f"Generated worksheets.html + catalogue-data.json catalogue for {len(paths)} PDFs")


if __name__ == "__main__":
    main()
