#!/usr/bin/env python3
"""Keep Australian year pages in sync with worksheet PDFs.

New worksheet cards are auto-managed. Foundation cards are placed inside the
relevant subject sections so the subject navigation remains meaningful.
"""
from html import escape
from pathlib import Path
import re
from worksheet_page_paths import resolve_page_path, page_matches_pdf, page_is_indexable

ROOT = Path(__file__).resolve().parent.parent
W = ROOT / "worksheets"
START = "<!-- AUTO-YEAR-WORKSHEETS:START -->"
END = "<!-- AUTO-YEAR-WORKSHEETS:END -->"
EOY_START = "<!-- APA-END-OF-YEAR:START -->"
EOY_END = "<!-- APA-END-OF-YEAR:END -->"

SUBJECTS = {"maths":"Maths","english":"English","science":"Science","phonics":"Phonics","reading":"Reading","writing":"Writing"}

def title_for(p: Path, level: str, subject: str) -> str:
    words = re.split(r"[-_]+", p.stem)
    drop = {"worksheet","free","printable","australia","australian","colour","color","pdf","with","answers","answer","key","year",level.split()[-1].lower(),subject.lower()}
    out=[]
    for w in words:
        low=w.lower()
        if low in drop or re.fullmatch(r"year\d",low) or re.fullmatch(r"ac9[a-z0-9]+",low):
            continue
        out.append({"naplan":"NAPLAN","cvc":"CVC"}.get(low,low.capitalize()))
    return " ".join(out) or f"{level} {subject} Practice"

def subject_for(p: Path) -> str:
    parts=[x.lower() for x in p.parts]
    for key,label in SUBJECTS.items():
        if key in parts:
            return label
    lower=p.stem.lower()
    if re.search(r"ac9m[a-z0-9]+",lower):
        return "Maths"
    if re.search(r"ac9s[a-z0-9]+",lower):
        return "Science"
    if re.search(r"ac9e[a-z0-9]+",lower):
        return "English"
    if any(x in lower for x in ("phonics","reading","writing","spelling","grammar")):
        return "English"
    return "Worksheet"

def page_for_pdf(p: Path, level: str) -> str:
    name = p.stem
    curated_pages = {
        "foundation_summer_school_holiday_learning_pack": "pages/foundation-summer-school-holiday-learning-pack-free-printable.html",
        "year_1_summer_school_holiday_learning_pack": "pages/year-1-summer-school-holiday-learning-pack-free-printable.html",
        "year_2_summer_school_holiday_learning_pack": "pages/year-2-summer-school-holiday-learning-pack-free-printable.html",
        "year-6-maths-same-area-different-perimeter-worksheet-ac9m6m02-free-printable-colour": "pages/year-6-maths-same-area-different-perimeter.html",
        "year-6-maths-base-and-perpendicular-height-extension-worksheet-ac9m7m01-free-printable-colour": "pages/year-6-extension-base-and-perpendicular-height.html",
    }
    curated_path = curated_pages.get(name.lower())
    if curated_path:
        candidate = ROOT / curated_path
        if candidate.is_file() and page_matches_pdf(candidate, p, ROOT) and page_is_indexable(candidate, ROOT):
            return curated_path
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
    base_page = ROOT / "pages" / page_name
    resolved_page = resolve_page_path(p, base_page, ROOT, W, ROOT / "pages")
    return resolved_page.relative_to(ROOT).as_posix()

def existing_card_colours(text: str) -> dict[str, str]:
    """Preserve manually curated thumbnail colours for PDF cards."""
    colours = {}
    for line in text.splitlines():
        # Generated cards receive colours from their sorted PDF position.
        # Do not feed their previous generated colour back into the next run.
        if 'class="wcard auto-year-card"' in line:
            continue
        pdf_match = re.search(r'href="([^"]+\.pdf)"', line, re.I)
        colour_match = re.search(r'<div class="thumb (c[1-4])">', line, re.I)
        if pdf_match and colour_match:
            colours[pdf_match.group(1)] = colour_match.group(1)
    return colours


def card(p: Path, level: str, i: int, colours: dict[str, str] | None = None) -> str:
    rel=p.relative_to(ROOT).as_posix()
    subject=subject_for(p)
    title=title_for(p,level,subject)
    code=(re.search(r"ac9[a-z0-9]+",p.stem,re.I) or [None])[0]
    badge=f"{code.upper()} · Australian Curriculum V9.0" if code else "Free printable PDF"
    tag=f"{subject} · Free PDF"
    description=f"Printable {level} {subject} practice worksheet."
    stem=p.stem.lower()
    if "base-and-perpendicular-height-extension" in stem:
        title="Base and Perpendicular Height — Year 6 Extension"
        tag="Year 6 Extension · Introductory Year 7"
        badge="AC9M7M01 · Year 7 content · Extension practice"
        description="Identify a triangle's chosen base and matching perpendicular height, including heights that fall outside the triangle."
    elif "same-area-different-perimeter" in stem:
        title="Same Area, Different Perimeter"
        tag="Measurement · AC9M6M02"
        badge="AC9M6M02 · Australian Curriculum v9.0 · Answers included"
        description="Compare rectangles with equal areas but different perimeters, then solve practical fencing and edging problems."
    colour=(colours or {}).get(rel, f"c{i%4+1}")
    return (
      f'        <li class="wcard auto-year-card"><div class="thumb {colour}">{escape(level)} · {escape(subject)}</div>'
      f'<div class="body"><p class="tag">{escape(tag)}</p><h3>{escape(title)}</h3>'
      f'<span class="curriculum-badge">{escape(badge)}</span>'
      f'<p class="card-desc">{escape(description)}</p>'
      f'<p class="card-actions"><a class="btn btn-secondary btn-sm" href="{escape(page_for_pdf(p,level),quote=True)}">View Worksheet</a> '
      f'<a class="btn btn-primary btn-sm" href="{escape(rel,quote=True)}" download>⬇ Download PDF</a></p></div></li>'
    )

def block(paths, level, colours=None):
    if not paths:
        return ""
    cards="\n".join(card(p,level,i,colours) for i,p in enumerate(paths))
    return f'''{START}
<section class="section auto-year-worksheets" aria-label="New {escape(level)} worksheet downloads">
  <div class="wrap">
    <div class="section-head"><div><h2>More {escape(level)} Worksheets</h2><p>New printable worksheets added automatically from the worksheet library.</p></div></div>
    <ul class="grid-cards browse-grid">
{cards}
    </ul>
  </div>
</section>
{END}'''

def foundation_block_by_subject(paths, level):
    groups={label:[] for label in SUBJECTS.values()}
    for p in paths:
        groups.setdefault(subject_for(p),[]).append(p)
    parts=[]
    for subject,items in groups.items():
        if not items:
            continue
        cards="\n".join(card(p,level,i) for i,p in enumerate(items))
        parts.append(f'''<section class="section auto-year-subject" id="{subject.lower()}" aria-labelledby="auto-{subject.lower()}-heading">
  <div class="wrap">
    <div class="section-head"><div><h2 id="auto-{subject.lower()}-heading">Foundation {subject} Worksheets</h2><p>New printable {subject} resources added from the worksheet library.</p></div></div>
    <ul class="grid-cards browse-grid">
{cards}
    </ul>
  </div>
</section>''')
    return "\n".join(parts)

def update_foundation(page: Path, folder: Path, level: str):
    text = page.read_text(encoding="utf-8")
    colours = existing_card_colours(text)

    # Rebuild only bot-owned subject sections. Older versions could append
    # duplicate Reading/Science sections because these sections had no markers.
    text = re.sub(
        r'\s*<section class="section auto-year-subject"[\s\S]*?</section>\s*',
        "\n",
        text,
    )

    extra = []
    for subject in ("Reading", "Writing", "Phonics", "Science"):
        subject_folder = folder / subject.lower()
        pdfs = sorted((p for p in subject_folder.rglob("*.pdf") if not re.search(r"answer[-_ ]?(?:guide|key)|answerkey", p.name, re.I)), key=lambda p: p.as_posix().lower()) if subject_folder.exists() else []
        # A PDF already listed in a hand-curated section should not be duplicated.
        pdfs = [p for p in pdfs if p.relative_to(ROOT).as_posix() not in text]
        if not pdfs:
            continue

        cards = "\n".join(card(p, level, i, colours) for i, p in enumerate(pdfs))
        extra.append(f'''<section class="section auto-year-subject" id="{subject.lower()}" aria-labelledby="auto-{subject.lower()}-heading">
  <div class="wrap">
    <div class="section-head"><div><h2 id="auto-{subject.lower()}-heading">Foundation {subject} Worksheets</h2><p>Printable {subject} resources from the worksheet library.</p></div></div>
    <ul class="grid-cards browse-grid">
{cards}
    </ul>
  </div>
</section>''')

    if extra:
        anchor = re.search(
            r'<section class="section">\s*<div class="wrap">\s*<div class="section-head">\s*<div><h2>Browse more year levels</h2>',
            text,
        )
        insertion = "\n" + "\n".join(extra) + "\n"
        if anchor:
            text = text[:anchor.start()] + insertion + text[anchor.start():]
        else:
            text = text.replace("</main>", insertion + "</main>", 1)

    page.write_text(text, encoding="utf-8")
    print(f"{page.name}: rebuilt {len(extra)} Foundation subject sections without duplicates")



def end_of_year_block(year_number: int) -> str:
    resources = [
        ("Years 1–2", "My School Year Memory Book", "Wellbeing", "Reflect on learning, school memories, people who helped and a goal for next year.", "worksheets/end-of-year-worksheets/years-1-2-my-school-year-memory-book-free-printable.pdf", "pages/free-printable-years-1-2-my-school-year-memory-book-worksheet.html"),
        ("Years 1–2", "School Swimming Preparation & Reflection Pack", "HPE", "Prepare for school swimming, discuss safe choices, ask for support and reflect on lessons.", "worksheets/end-of-year-worksheets/years-1-2-school-swimming-preparation-reflection-pack-free-printable.pdf", "pages/free-printable-years-1-2-school-swimming-preparation-reflection-pack-worksheet.html"),
        ("Years 3–6", "My School Year Memory Book", "Wellbeing", "Capture highlights, recognise growth, reflect on challenges and set a goal for the year ahead.", "worksheets/end-of-year-worksheets/years-3-6-my-school-year-memory-book-free-printable.pdf", "pages/free-printable-years-3-6-my-school-year-memory-book-worksheet.html"),
        ("Years 3–6", "School Swimming Preparation & Reflection Pack", "HPE", "Prepare for swimming sessions, consider safety scenarios and reflect on instructor-guided goals.", "worksheets/end-of-year-worksheets/years-3-6-school-swimming-preparation-reflection-pack-free-printable.pdf", "pages/free-printable-years-3-6-school-swimming-preparation-reflection-pack-worksheet.html"),
        ("Year 6", "Secondary School Transition Workbook", "Transition", "Plan for secondary school with organisation, help-seeking, questions and first-weeks strategies.", "worksheets/end-of-year-worksheets/year-6-secondary-school-transition-workbook-free-printable.pdf", "pages/free-printable-secondary-school-transition-workbook-worksheet.html"),
    ]
    cards = []
    for years, title, category, description, pdf, page in resources:
        include = (years == "Years 1–2" and year_number in (1, 2)) or (years == "Years 3–6" and 3 <= year_number <= 6) or (years == "Year 6" and year_number == 6)
        if not include:
            continue
        cards.append(
            '<li class="wcard auto-eoy-card"><div class="thumb c2">' + escape(years) + ' · ' + escape(category) + '</div>'
            '<div class="body"><p class="tag">End-of-year resource · Free PDF</p><h3>' + escape(title) + '</h3>'
            '<p class="card-desc">' + escape(description) + '</p><p class="card-actions">'
            '<a class="btn btn-secondary btn-sm" href="' + escape(page, quote=True) + '">View resource</a> '
            '<a class="btn btn-primary btn-sm" href="' + escape(pdf, quote=True) + '" download>⬇ Download PDF</a>'
            '</p></div></li>'
        )
    if not cards:
        return ""
    return (
        EOY_START + '\n<section class="section auto-end-of-year" aria-labelledby="end-of-year-heading">'
        '<div class="wrap"><div class="section-head"><div><p class="eyebrow">End-of-year learning support</p>'
        '<h2 id="end-of-year-heading">End-of-Year Resources</h2>'
        '<p>Reflection, school swimming preparation and transition resources for students and the adults supporting them.</p>'
        '</div></div><ul class="grid-cards browse-grid">' + '\n'.join(cards) + '</ul></div></section>\n' + EOY_END
    )


def update(page: Path, folder: Path, level: str):
    if level == "Foundation":
        update_foundation(page, folder, level)
        return

    text = page.read_text(encoding="utf-8")
    colours = existing_card_colours(text)

    # Remove the previous bot-owned "More Year" block and its generated cards
    # before rebuilding. This makes repeat runs idempotent instead of stacking
    # stale cards at the bottom of the page.
    text = re.sub(
        re.escape(START) + r"[\s\S]*?" + re.escape(END),
        "",
        text,
    )
    text = re.sub(
        r'\s*<section class="section auto-year-worksheets"[\s\S]*?</section>\s*',
        "\n",
        text,
    )
    # Remove generated card lines and their surrounding blank lines before
    # rebuilding. This keeps repeated workflow runs byte-for-byte stable.
    cleaned_lines = []
    for line in text.splitlines():
        if 'class="wcard auto-year-card"' in line:
            while cleaned_lines and not cleaned_lines[-1].strip():
                cleaned_lines.pop()
            continue
        cleaned_lines.append(line)
    text = "\n".join(cleaned_lines)
    text = re.sub(r"\n[ \t]*\n+(?=</ul>)", "\n", text)

    pdfs = sorted((p for p in folder.rglob("*.pdf") if not re.search(r"answer[-_ ]?(?:guide|key)|answerkey", p.name, re.I)), key=lambda p: p.as_posix().lower()) if folder.exists() else []
    # The cards remaining in the HTML are manually curated and must be preserved.
    missing = [p for p in pdfs if p.relative_to(ROOT).as_posix() not in text]

    groups = {"maths": [], "english": [], "science": []}
    fallback = []
    for p in missing:
        subject = subject_for(p).lower()
        target = "maths" if subject in {"maths", "math"} else "science" if subject == "science" else "english"
        groups.setdefault(target, []).append(p)

    for target, items in groups.items():
        if not items:
            continue
        section_match = re.search(
            rf'<section\b(?=[^>]*\bid="{re.escape(target)}")[^>]*>[\s\S]*?</section>',
            text,
        )
        if not section_match:
            fallback.extend(items)
            continue

        section = section_match.group(0)
        list_match = re.search(r'<ul class="grid-cards browse-grid"[^>]*>', section)
        if not list_match:
            fallback.extend(items)
            continue

        cards = "\n".join(card(p, level, i, colours) for i, p in enumerate(items))
        # Insert at the start of the closing </ul> line. Inserting immediately
        # before the tag itself leaves its indentation as a whitespace-only line,
        # which the next run then removes and makes the output non-idempotent.
        closing_list = re.search(r"(?m)^[ \t]*</ul>", section)
        if not closing_list:
            fallback.extend(items)
            continue
        insert_at = section_match.start() + closing_list.start()
        text = text[:insert_at] + cards + "\n" + text[insert_at:]

    if fallback:
        section = block(fallback, level, colours)
        text = text.replace("</main>", section + "\n</main>", 1)

    text = re.sub(
        r"\n[ \t\n]*" + re.escape(EOY_START) + r"[\s\S]*?" + re.escape(EOY_END) + r"[ \t\n]*",
        "\n",
        text,
    )
    # Normalise trailing whitespace before </main> so repeated generation is byte-for-byte stable.
    text = re.sub(r"\n[ \t\n]*(?=</main>)", "\n", text)
    eoy = end_of_year_block(int(level.split()[-1]))
    if eoy:
        # Keep seasonal resources immediately below the page hero so families
        # can find them without scrolling through the full worksheet catalogue.
        hero = re.search(
            r'<section\b(?=[^>]*\bclass="[^"]*\bpage-hero\b)[^>]*>[\s\S]*?</section>',
            text,
        )
        if hero:
            insert_at = hero.end()
            text = text[:insert_at] + "\n" + eoy + text[insert_at:]
        else:
            raise RuntimeError(f"Could not find the page hero in {page.name}; refusing to append End-of-Year cards at the bottom.")
    page.write_text(text, encoding="utf-8")
    print(f"{page.name}: worksheet cards refreshed; end-of-year resource cards refreshed")

def main():
    targets=[]
    targets += [(f"year-{n}.html",W/f"year-{n}",f"Year {n}") for n in range(1,7)]
    for name,folder,level in targets:
        page=ROOT/name
        if page.exists():
            update(page,folder,level)

if __name__=="__main__":
    main()
