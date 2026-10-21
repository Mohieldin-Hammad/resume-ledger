#!/usr/bin/env python3
"""Read a resume the way an applicant tracking system (ATS) does.

usage: ats_parse.py <resume.pdf|.docx|.txt|.md> [--requirements req.txt] [--text-out FILE]

Extracts the text a parser would get, maps it to profile fields, flags what breaks
parsing and, with --requirements, scores keyword and knockout matches.
Output sections: FILE, META, CHECKS (FAIL/WARN/INFO <code>: message), CONTACT, SECTIONS,
POSITIONS, EXPERIENCE, EDUCATION, SKILLS, KEYWORDS, KNOCKOUTS, SCORE, then the extracted
text (or its path, with --text-out).

Standard library only. PDFs need poppler-utils (pdftotext, pdfinfo; pdffonts and pdfimages
are optional). Read-only: never modifies the resume. The parsing is heuristic, like a real
parser's: confirm every finding against the extracted text.
"""
import argparse
import datetime
import difflib
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

checks = []  # (level, code, message)


def check(level, code, msg):
    checks.append((level, code, msg))


def run(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, check=True)
        return out.stdout.decode("utf-8", errors="replace")
    except (OSError, subprocess.CalledProcessError):
        return None


# ---------- Patterns ----------
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"\+?\(?\d[\d\s().-]{6,}\d")
LINKEDIN = re.compile(r"(?:https?://)?(?:[a-z]{2,3}\.)?linkedin\.com/in/[A-Za-z0-9_%-]+", re.I)
GITHUB = re.compile(r"(?:https?://)?github\.com/[A-Za-z0-9_-]+", re.I)
URL = re.compile(r"(?:https?://|www\.)\S+", re.I)
YEAR = re.compile(r"\b(?:19[5-9]\d|20\d\d)\b")

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
MON = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
DATE = rf"(?:{MON}\s+(?:19|20)\d\d|(?:0?[1-9]|1[0-2])/(?:19|20)\d\d|(?:19|20)\d\d-(?:0[1-9]|1[0-2])|(?:19|20)\d\d)"
RANGE = re.compile(
    rf"(?P<start>{DATE})\s*(?:-|–|—|to|until)\s*(?P<end>{DATE}|present|current|now|today|ongoing)\b",
    re.I,
)

SECTIONS = {
    "summary": ["summary", "professional summary", "career summary", "profile", "professional profile",
                "about", "about me", "objective", "career objective", "executive summary", "overview"],
    "experience": ["experience", "work experience", "professional experience", "employment",
                   "employment history", "work history", "career history", "relevant experience",
                   "professional background", "industry experience"],
    "education": ["education", "academic background", "education and training", "academic qualifications",
                  "qualifications", "education and certifications"],
    "skills": ["skills", "technical skills", "core skills", "key skills", "core competencies", "competencies",
               "technologies", "tech stack", "tools", "skills and tools", "technical proficiencies",
               "areas of expertise", "expertise"],
    "projects": ["projects", "personal projects", "selected projects", "academic projects", "key projects",
                 "side projects", "open source", "open source projects", "open source contributions"],
    "certifications": ["certifications", "certificates", "licenses and certifications",
                       "certifications and licenses", "licenses", "courses", "training"],
    "awards": ["awards", "honors", "honors and awards", "awards and honors", "achievements", "accomplishments"],
    "publications": ["publications", "research", "papers", "patents"],
    "volunteering": ["volunteering", "volunteer experience", "volunteer work", "community"],
    "languages": ["languages", "spoken languages", "language skills"],
    "interests": ["interests", "hobbies", "hobbies and interests"],
    "leadership": ["leadership", "leadership experience", "activities", "extracurricular activities"],
    "references": ["references"],
}
HEADING_TO_SECTION = {h: name for name, heads in SECTIONS.items() for h in heads}
# A heading that isn't standard but names a core section, e.g. "My Experience"
FALLBACK = {"experience": "experience", "education": "education", "skill": "skills", "skills": "skills",
            "project": "projects", "projects": "projects", "certification": "certifications",
            "certifications": "certifications", "awards": "awards"}

DEGREES = [  # (level, rank, pattern), highest first
    ("phd", 5, r"\bph\.?\s?d\b|\bdoctor(?:ate)? of\b|\bd\.phil\b"),
    ("master", 4, r"\bmaster'?s?\b|\bm\.?sc\b|\bm\.s\.|\bmba\b|\bm\.?eng\b|\bm\.?tech\b|\bm\.a\.|\bms in\b"),
    ("bachelor", 3, r"\bbachelor'?s?\b|\bb\.?sc\b|\bb\.s\.|\bb\.a\.|\bb\.?eng\b|\bb\.?tech\b|\bb\.e\.|\bbs in\b|\bba in\b"),
    ("associate", 2, r"\bassociate'?s? (?:degree|of)\b|\ba\.a\.s?\b"),
    ("diploma", 1, r"\bdiploma\b|\bhigh school\b"),
]
DEGREE_RANK = {name: rank for name, rank, _ in DEGREES}
BULLET = re.compile(r"^\s*[•●▪◦∙·\-–*]\s+")
LABEL = re.compile(r"^\s*[^:()]{1,30}:\s+")  # "Backend: " or "Cloud, Data & DevOps: " in a skills line


def norm(s):
    """Lowercase, NFKC (splits ligatures), unify dashes and quotes, collapse spaces."""
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[‐‑‒–—―]", "-", s).replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", s)


# ---------- Extraction ----------
def parse_info(out):
    info = {}
    for line in (out or "").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            info[k.strip()] = v.strip()
    return info


def pdf_fonts(path):
    """Return (font, embedded, has_unicode_map) rows from pdffonts."""
    out = run(["pdffonts", path]) if shutil.which("pdffonts") else None
    if not out:
        return []
    lines = out.splitlines()
    if len(lines) < 2:
        return []
    spans = [m.span() for m in re.finditer(r"-+", lines[1])]
    rows = []
    for line in lines[2:]:
        cols = [line[a:b + 1].strip() for a, b in spans]
        if len(cols) >= 6:
            rows.append((cols[0], cols[3], cols[5]))
    return rows


def second_column(layout):
    """Find a text block that keeps starting at the same column, as a sidebar or second column does.

    Returns (column, lines starting there) or None. Right-aligned dates start at varying
    columns, and centred headings have nothing to their left, so neither counts.
    """
    starts, beside = {}, {}
    for line in layout.splitlines():
        for m in re.finditer(r"(?:^|\s{3,})(\S)", line):
            col = m.start(1)
            if col < 20:
                continue
            starts[col // 2] = starts.get(col // 2, 0) + 1
            if line[:col].strip():
                beside[col // 2] = beside.get(col // 2, 0) + 1
    best = max(starts, key=lambda b: starts[b] + starts.get(b + 1, 0), default=None)
    if best is None:
        return None
    hits = starts[best] + starts.get(best + 1, 0)
    near = beside.get(best, 0) + beside.get(best + 1, 0)
    return (best * 2, hits) if hits >= 6 and near >= 3 and hits - near >= 2 else None


def extract_pdf(path, meta):
    for tool in ("pdftotext", "pdfinfo"):
        if not shutil.which(tool):
            sys.exit(f"MISSING: {tool} (install poppler-utils)")
    info = parse_info(run(["pdfinfo", path]))
    meta.update({"pages": info.get("Pages", "?"), "title": info.get("Title", ""),
                 "author": info.get("Author", ""), "producer": info.get("Producer", ""),
                 "page size": info.get("Page size", "")})
    if info.get("Encrypted", "no").startswith("yes"):
        check("WARN", "encrypted", "the PDF is encrypted; some ATS refuse it or fail to read it")

    text = run(["pdftotext", "-enc", "UTF-8", path, "-"]) or ""
    layout = run(["pdftotext", "-enc", "UTF-8", "-layout", path, "-"]) or ""
    raw = run(["pdftotext", "-enc", "UTF-8", "-raw", path, "-"]) or ""

    col = second_column(layout)
    if col:
        check("WARN", "multi_column", f"a second column starts at character {col[0]} on {col[1]} lines; "
              "parsers that read straight across mix the columns, and sidebars often lose their section")
    a, b = text.split(), raw.split()
    if a and b:
        ratio = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
        if ratio < 0.9:
            check("WARN", "reading_order", f"the text order depends on how the parser reads the page "
                  f"({ratio:.0%} agreement between reading-order and stream-order extraction)")

    pages = [p for p in text.split("\f") if p.strip()]
    if len(pages) >= 2:
        edges = [set(l.strip() for l in (p.strip().splitlines()[:2] + p.strip().splitlines()[-2:]) if l.strip())
                 for p in pages]
        for line in sorted(set.intersection(*edges)):
            if EMAIL.search(line) or PHONE.search(line):
                check("WARN", "contact_in_header", f"contact details repeat as a page header or footer "
                      f"(\"{line[:60]}\"); some parsers drop headers and footers")
            else:
                check("INFO", "repeated_line", f"\"{line[:60]}\" repeats on every page (header or footer)")
    if len(raw.strip()) < 0.5 * len(text.strip()):
        raw = text  # stream order came out broken; use reading order as the primary text

    fonts = pdf_fonts(path)
    no_map = [f for f, _, uni in fonts if uni == "no"]
    if no_map:
        check("WARN", "font_unicode", f"{len(no_map)} font(s) have no Unicode map, so their text may extract "
              f"as garbage: {', '.join(no_map[:3])}")
    if any(emb == "no" for _, emb, _ in fonts):
        check("INFO", "font_not_embedded", "some fonts are not embedded; the PDF may look different elsewhere")

    if shutil.which("pdfimages"):
        rows = (run(["pdfimages", "-list", path]) or "").splitlines()[2:]
        if rows:
            check("INFO", "images", f"{len(rows)} image(s): photos, logos and icons carry no text for the ATS, "
                  "and any text inside them is lost")
    # Parser A reads the PDF's stream order (the default in many PDF libraries);
    # parser B rebuilds reading order from positions. Real parsers use one or the other.
    return raw, text


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def walk_skip_boxes(el):
    """Yield descendants in document order, skipping text boxes (many parsers skip them too)."""
    for child in el:
        if child.tag == W + "txbxContent":
            continue
        yield child
        yield from walk_skip_boxes(child)


def para_text(p, skip_boxes=True):
    parts = []
    for el in (walk_skip_boxes(p) if skip_boxes else p.iter()):
        if el.tag == W + "t":
            parts.append(el.text or "")
        elif el.tag == W + "tab":
            parts.append("\t")
        elif el.tag in (W + "br", W + "cr"):
            parts.append("\n")
    return "".join(parts)


def extract_docx(path, meta):
    try:
        z = zipfile.ZipFile(path)
        root = ET.fromstring(z.read("word/document.xml"))
    except (zipfile.BadZipFile, KeyError, ET.ParseError):
        sys.exit("UNREADABLE: not a valid .docx file")
    body = root.find(W + "body")
    paras = [para_text(el) for el in walk_skip_boxes(body) if el.tag == W + "p"]

    boxed = []
    for box in root.iter(W + "txbxContent"):
        t = " ".join(para_text(p, skip_boxes=False) for p in box.iter(W + "p")).strip()
        if t and t not in boxed:
            boxed.append(t)
    if boxed:
        check("WARN", "text_boxes", f"{len(boxed)} text box(es) that many parsers skip, e.g. \"{boxed[0][:60]}\"")

    wide = 0
    for tbl in root.iter(W + "tbl"):
        for tr in tbl.iter(W + "tr"):
            filled = [tc for tc in tr.findall(W + "tc") if para_text(tc).strip()]
            if len(filled) >= 2:
                wide += 1
                break
    if wide:
        check("WARN", "tables", f"{wide} table(s) with text in several columns; cells may be read out of order")

    for name in sorted(n for n in z.namelist() if re.match(r"word/(header|footer)\d*\.xml$", n)):
        t = " ".join(el.text or "" for el in ET.fromstring(z.read(name)).iter(W + "t")).strip()
        if t and (EMAIL.search(t) or PHONE.search(t)):
            check("WARN", "contact_in_header", f"contact details sit in the {name[5:11]} (\"{t[:60]}\"); "
                  "many parsers ignore headers and footers")
        elif t:
            check("INFO", "header_text", f"text in the {name[5:11]} may be ignored: \"{t[:60]}\"")

    if sum(1 for _ in root.iter(W + "sym")):
        check("INFO", "symbol_icons", "symbol-font icons (e.g. Wingdings) don't extract as text")
    images = [n for n in z.namelist() if n.startswith("word/media/")]
    if images:
        check("INFO", "images", f"{len(images)} image(s): photos, logos and icons carry no text for the ATS")

    if "docProps/core.xml" in z.namelist():
        core = ET.fromstring(z.read("docProps/core.xml"))
        for el in core:
            tag = el.tag.split("}")[1]
            if tag in ("title", "creator") and el.text:
                meta["title" if tag == "title" else "author"] = el.text
    return "\n".join(paras), None


# ---------- Text checks ----------
def text_checks(text):
    if len(text.strip()) < 300:
        check("FAIL", "no_text", f"only {len(text.strip())} characters of text; the file is probably a scan or "
              "an image, so the ATS sees an empty resume")
    bad = text.count("(cid:") + text.count("�")
    if bad:
        check("FAIL", "garbled", f"{bad} unreadable glyph(s) (\"(cid:..)\" or \"�\") in the extracted text")
    pua = [c for c in text if 0xE000 <= ord(c) <= 0xF8FF]
    if pua:
        check("WARN", "icon_glyphs", f"{len(pua)} private-use character(s), usually icon fonts; they extract as "
              "junk next to your contact details or headings")
    lig = sorted({c for c in text if 0xFB00 <= ord(c) <= 0xFB06})
    if lig:
        check("WARN", "ligatures", f"ligature characters {' '.join(lig)} in the text; a parser that doesn't "
              "normalize them won't match words like \"certified\" or \"workflow\"")
    spaced = re.findall(r"\b(?:[A-Za-z] ){3,}[A-Za-z]\b", text)
    if spaced:
        check("WARN", "letter_spaced", f"letter-spaced words such as \"{spaced[0]}\" won't match as keywords "
              "or section names")
    merged = re.findall(r"[A-Za-z]{26,}", text)
    if merged:
        check("WARN", "merged_words", f"words without spaces between them, e.g. \"{merged[0][:40]}\"")
    broken = re.findall(r"([A-Za-z]{2,})-\n\s*([a-z]{2,})", text)
    if broken:
        check("WARN", "hyphenated_breaks", f"{len(broken)} word(s) split across lines with a hyphen, e.g. "
              f"\"{broken[0][0]}-{broken[0][1]}\"; a literal keyword search misses them. Turn hyphenation off")


# ---------- Parsing ----------
def heading_of(line, idx):
    """Return (section, standard?) if the line is a section heading, else None."""
    s = line.strip()
    if not s or len(s) > 40 or re.search(r"[\d@|]", s) or s[-1] in ".,;":
        return None
    if ":" in s.rstrip(":"):
        return None
    words = s.rstrip(":").split()
    if not 1 <= len(words) <= 5:
        return None
    key = re.sub(r"\s+", " ", re.sub(r"[^a-z& ]", " ", s.lower()).replace("&", " and ")).strip()
    if key in HEADING_TO_SECTION:
        return HEADING_TO_SECTION[key], True
    cased = s.isupper() or all(w[0].isupper() for w in words if w[0].isalpha())
    last = key.split()[-1] if key else ""
    if cased and len(words) <= 3 and last in FALLBACK:
        return FALLBACK[last], False
    if s.isupper() and len(words) <= 4 and len(s) >= 4 and idx > 3:
        return "unknown", False
    return None


def split_sections(lines):
    spans, current, start = [], "header", 0
    for i, line in enumerate(lines):
        h = heading_of(line, i)
        if not h:
            continue
        name, standard = h
        if name == "unknown":
            check("WARN", "unrecognized_heading", f"\"{line.strip()}\" is not a heading parsers know; "
                  "its content gets attached to the previous section")
            continue
        if not standard:
            check("INFO", "nonstandard_heading", f"\"{line.strip()}\" was read as {name}; the plain name is safer")
        spans.append((current, start, i))
        current, start = name, i + 1
    spans.append((current, start, len(lines)))
    return [s for s in spans if s[0] != "header" or s[2] > s[1]]


def section_lines(lines, spans, name):
    return [(i, lines[i]) for sec, a, b in spans if sec == name for i in range(a, b)]


def range_in_sentence(line, m):
    """True when a date range sits inside a sentence ("Part-time Jun 2025 – Feb 2026, alongside ...")."""
    return line[m.end():].lstrip()[:1] in (",", ";", ".")


def check_swallowed_roles(lines, spans):
    """Warn when a sub-heading inside Experience starts a new section that holds a dated line.

    A sub-heading such as "Client Projects" inside a role is read as a new Projects section,
    so a role listed after it is filed as a project and its dates never count as experience.
    It is told apart from a real section by what follows it: bullets, not an entry's name line.
    """
    for (prev, _, _), (sec, a, b) in zip(spans, spans[1:]):
        if prev != "experience" or sec in ("experience", "education") or a == 0:
            continue
        h = heading_of(lines[a - 1], a - 1)
        first = next((l for l in lines[a:b] if l.strip()), "")
        if not h or h[1] or not BULLET.match(first):
            continue
        for i in range(a, b):
            m = RANGE.search(lines[i])
            if m and not range_in_sentence(lines[i], m):
                check("WARN", "section_swallows_role", f"\"{lines[a - 1].strip()}\" starts a {sec} section right "
                      f"after Experience, and it holds a dated line (\"{lines[i].strip()[:60]}\"); if that is a job, "
                      f"parsers file it under {sec} and its dates don't count as experience. Rename the heading "
                      "so it doesn't end in a section word")
                break


def parse_date(s, is_end, today):
    t = s.strip().lower().rstrip(".")
    if t in ("present", "current", "now", "today", "ongoing"):
        return (today.year, today.month), "present"
    m = re.match(rf"({MON})\s+(\d{{4}})", t)
    if m:
        mon = MONTHS.index(m.group(1)[:3])
        return (int(m.group(2)), mon + 1), ("Month YYYY" if len(m.group(1).rstrip(".")) > 3 else "Mon YYYY")
    m = re.match(r"(\d{1,2})/(\d{4})", t)
    if m:
        return (int(m.group(2)), int(m.group(1))), "MM/YYYY"
    m = re.match(r"(\d{4})-(\d{2})", t)
    if m:
        return (int(m.group(1)), int(m.group(2))), "YYYY-MM"
    return (int(t[:4]), 12 if is_end else 1), "YYYY"


def months_between(a, b):
    return (b[0] - a[0]) * 12 + (b[1] - a[1]) + 1


def find_contact(lines, spans):
    text = "\n".join(lines)
    top = "\n".join(lines[:12])
    contact = {}
    for key, rx in (("email", EMAIL), ("linkedin", LINKEDIN), ("github", GITHUB)):
        m = rx.search(top) or rx.search(text)
        if m:
            contact[key] = m.group(0)
            if not rx.search(top):
                check("WARN", f"{key}_not_at_top", f"the {key} appears far from the top; parsers look for "
                      "contact details in the first lines")
    for m in list(PHONE.finditer(top)) + list(PHONE.finditer(text)):
        cand = m.group(0).strip()
        digits = re.sub(r"\D", "", cand)
        if 8 <= len(digits) <= 15 and not re.fullmatch(r"(?:19|20)\d\d\s*[-–]?\s*(?:(?:19|20)\d\d)?", cand):
            contact["phone"] = cand
            break
    heads = {line.strip().lower() for line in lines if heading_of(line, 99)}
    for line in lines[:6]:
        s = line.strip()
        words = s.split()
        if (2 <= len(words) <= 4 and len(s) <= 40 and s.lower() not in heads
                and not re.search(r"[\d@|/:,]", s) and all(w[0].isalpha() for w in words)):
            contact["name"] = s
            break
    header_end = next((b for sec, a, b in spans if sec == "header"), 0)
    for line in lines[:min(12, header_end or 12)]:
        for part in re.split(r"\s*[|•·]\s*", line):
            part = part.strip()
            if EMAIL.search(part) or URL.search(part) or re.search(r"\d|\.com|\.\w{2,3}/", part):
                continue
            if re.fullmatch(r"[A-Z][A-Za-z .'-]+,\s*(?:[A-Z]{2}|[A-Z][A-Za-z .'-]+)", part) or part.lower() == "remote":
                contact.setdefault("location", part)
    for key in ("name", "email", "phone"):
        if key not in contact:
            check("FAIL" if key != "phone" else "WARN", f"no_{key}",
                  f"no {key} found; the ATS profile will have it blank")
    return contact


def find_positions(lines, spans, today):
    exp = section_lines(lines, spans, "experience")
    fallback = not exp
    if fallback:  # no experience heading: use every section except education, minus degree lines
        exp = [(i, l) for sec, a, b in spans if sec != "education" for i, l in
               ((j, lines[j]) for j in range(a, b))]
    positions, formats = [], set()
    for k, (i, line) in enumerate(exp):
        m = RANGE.search(line)
        if not m:
            continue
        if range_in_sentence(line, m):
            check("WARN", "date_range_in_text", f"\"{line.strip()[:70]}\" has a date range inside a sentence; "
                  "some parsers read it as another position. Write it without a range, e.g. \"until Feb 2026\"")
            continue
        nearby = " ".join(l for _, l in exp[max(0, k - 1):k + 1]).lower()
        if fallback and any(re.search(rx, nearby) for _, _, rx in DEGREES):
            continue
        start, f1 = parse_date(m.group("start"), False, today)
        end, f2 = parse_date(m.group("end"), True, today)
        formats.update(f for f in (f1, f2) if f != "present")
        head = (line[:m.start()] + line[m.end():]).strip(" |–-,·•\t")
        context = [l.strip() for _, l in exp[max(0, k - 1):k] if l.strip() and not BULLET.match(l)]
        after = [l.strip() for _, l in exp[k + 1:k + 3] if l.strip() and not BULLET.match(l) and not RANGE.search(l)]
        if len(head) < 2:
            head = context[0] if context else ""
        positions.append({"start": start, "end": end, "head": head, "sub": after[0] if after else "",
                          "raw": m.group(0), "present": f2 == "present"})
        if months_between(start, end) < 1:
            check("WARN", "date_order", f"\"{m.group(0)}\" ends before it starts")
    if "YYYY" in formats:
        check("INFO", "year_only_dates", "some dates have no month; parsers count them from January or December, "
              "which can add or drop up to a year")
    if len(formats - {"YYYY"}) > 1:
        check("INFO", "mixed_date_formats", f"dates use several formats ({', '.join(sorted(formats))}); "
              "pick one")
    if section_lines(lines, spans, "experience") and not positions:
        check("FAIL", "no_dates", "no date ranges found under experience; the ATS can't compute years of experience")
    return positions


def experience_summary(positions):
    ivs = sorted((p["start"], p["end"]) for p in positions if months_between(p["start"], p["end"]) >= 1)
    merged = []
    for a, b in ivs:
        if merged and months_between(merged[-1][1], a) <= 2:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    total = sum(months_between(a, b) for a, b in merged)
    gaps = []
    for (a1, b1), (a2, b2) in zip(merged, merged[1:]):
        gap = months_between(b1, a2) - 2
        if gap > 6:
            gaps.append(f"{fmt(b1)} – {fmt(a2)} ({gap} mo)")
    return total, gaps


def fmt(ym):
    return f"{MONTHS[ym[1] - 1].title()} {ym[0]}"


def find_education(lines, spans):
    edu = [l for _, l in section_lines(lines, spans, "education")] or lines
    found, best = [], None
    for line in edu:
        low = line.lower()
        for name, rank, rx in DEGREES:
            if re.search(rx, low):
                found.append(line.strip())
                if not best or rank > DEGREE_RANK[best]:
                    best = name
                break
    if not section_lines(lines, spans, "education") and found:
        check("INFO", "education_unsectioned", "degree found, but not under an Education heading")
    return best, found


def split_outside_parens(s, seps=",|;•·"):
    """Split on separators outside brackets, so "LLM Agents (LangGraph, LangChain)" stays one item."""
    parts, cur, depth = [], "", 0
    for c in s:
        if c in "([":
            depth += 1
        elif c in ")]":
            depth = max(0, depth - 1)
        if c in seps and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += c
    return parts + [cur]


def find_skills(lines, spans):
    rows = []  # logical lines: a list that wraps onto the next line is joined back together
    for _, line in section_lines(lines, spans, "skills"):
        new_row = BULLET.match(line) or LABEL.match(line)
        line = BULLET.sub("", line).strip()
        if not line:
            continue
        if rows and not new_row and re.search(r"[,|;]", rows[-1]):
            rows[-1] += " " + line
        else:
            rows.append(line)
    items = []
    for row in rows:
        for part in split_outside_parens(LABEL.sub("", row)):
            part = LABEL.sub("", part).strip(" .")
            if part and len(part) <= 40 and part.lower() not in (i.lower() for i in items):
                items.append(part)
    return items


# ---------- Requirements ----------
def load_requirements(path):
    req = {"must": [], "nice": [], "title": None, "years": None, "degree": None}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = re.sub(r"(^|\s)#.*$", "", line).strip()  # comments; keeps "C#" and "F#"
            if ":" not in line:
                continue
            key, val = (s.strip() for s in line.split(":", 1))
            key = key.lower()
            if key in ("must", "nice"):
                req[key].append([v.strip() for v in val.split("|") if v.strip()])
            elif key == "years":
                req["years"] = float(re.sub(r"[^\d.]", "", val) or 0)
            elif key in ("title", "degree"):
                req[key] = val
    return req


def term_rx(term):
    t = re.escape(norm(term)).replace(r"\ ", r"\s+")
    return re.compile(rf"(?<![a-z0-9]){t}(?![a-z0-9])")


def squash(s):
    return re.sub(r"[^a-z0-9+#]", "", norm(s))


def match_keywords(req, lines, spans):
    full = norm("\n".join(lines))
    squashed = squash(full)
    sec_text = {}
    for sec, a, b in spans:
        sec_text[sec] = sec_text.get(sec, "") + "\n" + norm("\n".join(lines[a:b]))
    has_exp = "experience" in sec_text
    results = []
    for kind in ("must", "nice"):
        for variants in req[kind]:
            status, hit, count = "missing", None, 0
            for n, v in enumerate(variants):
                c = len(term_rx(v).findall(full))
                if c:
                    status, hit, count = ("exact" if n == 0 else "variant"), v, c
                    break
            if status == "missing":
                for v in variants:
                    if len(squash(v)) >= 4 and squash(v) in squashed:
                        status, hit = "near", v
                        break
            where = [s for s, t in sec_text.items() if hit and term_rx(hit).search(t)]
            results.append({"kind": kind, "term": variants[0], "status": status, "hit": hit,
                            "count": count, "where": where,
                            "skills_only": has_exp and where == ["skills"]})
    return results


CREDIT = {"exact": 1.0, "variant": 0.75, "near": 0.5, "missing": 0.0}


def match_score(results):
    weight = {"must": 3, "nice": 1}
    total = sum(weight[r["kind"]] for r in results)
    got = sum(weight[r["kind"]] * CREDIT[r["status"]] for r in results)
    return round(100 * got / total) if total else None


# ---------- Main ----------
def main():
    ap = argparse.ArgumentParser(description="Read a resume the way an ATS does.")
    ap.add_argument("resume")
    ap.add_argument("--requirements", help="job requirements file (see SKILL.md)")
    ap.add_argument("--text-out", help="write the extracted text here instead of printing it")
    args = ap.parse_args()

    path = args.resume
    if not os.path.isfile(path):
        sys.exit(f"NOT_FOUND: {path}")
    ext = os.path.splitext(path)[1].lower()
    meta, alt = {}, None
    if ext == ".pdf":
        text, alt = extract_pdf(path, meta)
    elif ext == ".docx":
        text, alt = extract_docx(path, meta)
    elif ext in (".txt", ".md"):
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    else:
        sys.exit(f"UNSUPPORTED: {ext or 'no extension'}; export the resume as PDF or DOCX first")

    size_kb = os.path.getsize(path) // 1024
    if size_kb > 2048:
        check("WARN", "large_file", f"{size_kb} KB; many portals cap uploads at 2-5 MB")
    if ext in (".pdf", ".docx") and not meta.get("title"):
        check("INFO", "no_title_metadata", "the file has no title metadata; some ATS show it instead of the name")

    today = datetime.date.today()
    text_checks(text)
    lines = unicodedata.normalize("NFKC", text).replace("\f", "\n").splitlines()
    spans = split_sections(lines)
    found = [s for s, _, _ in spans]
    for core in ("experience", "education", "skills"):
        if core not in found:
            check("WARN", f"no_{core}_section", f"no {core.title()} heading recognized; that content won't be "
                  "filed in the right profile fields")
    contact = find_contact(lines, spans)
    check_swallowed_roles(lines, spans)
    # A file named "main_v3.pdf" or "resume.pdf" doesn't say whose it is among dozens of downloads
    stem = norm(os.path.splitext(os.path.basename(path))[0])
    name_parts = [w for w in norm(contact.get("name", "")).split() if len(w) >= 3]
    if (re.fullmatch(r"(resume|cv|main|untitled|document|my[ _-]?(resume|cv))(\s*\(\d+\))?", stem)
            or (name_parts and not any(w in stem for w in name_parts))):
        check("INFO", "generic_filename", f"\"{os.path.basename(path)}\" doesn't say whose resume it is; "
              "use Firstname_Lastname_Role_Resume" + ext)
    positions = find_positions(lines, spans, today)
    total_months, gaps = experience_summary(positions)
    if alt:  # re-parse with parser B; keep only its disagreements about positions
        n = len(checks)
        alt_lines = unicodedata.normalize("NFKC", alt).replace("\f", "\n").splitlines()
        alt_heads = {p["raw"]: p["head"] for p in find_positions(alt_lines, split_sections(alt_lines), today)}
        del checks[n:]
        detached = [p["head"] for p in positions if p["head"] and alt_heads.get(p["raw"]) != p["head"]]
        if detached:
            check("INFO", "dates_detached", "with reading-order extraction the dates of " +
                  ", ".join(f"\"{h}\"" for h in detached[:3]) + " no longer sit next to the title; "
                  "parsers that read that way may not link them")
    degree, degree_lines = find_education(lines, spans)
    skills = find_skills(lines, spans)

    req = load_requirements(args.requirements) if args.requirements else None
    results = match_keywords(req, lines, spans) if req else []
    knockouts = []
    if req:
        if req["years"]:
            have = total_months / 12
            knockouts.append(("years", f"need {req['years']:g}, found {have:.1f}", have >= req["years"]))
        if req["degree"]:
            need = req["degree"].lower()
            rank = DEGREE_RANK.get(need, 0)
            ok = degree is not None and DEGREE_RANK[degree] >= rank
            knockouts.append(("degree", f"need {need}, found {degree or 'none'}", ok))
        if req["title"]:
            rx = term_rx(req["title"])
            in_top = any(rx.search(norm(l)) for l in lines[:6])
            in_pos = any(rx.search(norm(p["head"] + " " + p["sub"])) for p in positions)
            in_any = bool(rx.search(norm("\n".join(lines))))
            where = ("in the headline" if in_top else "in a position title" if in_pos
                     else "only in the body text" if in_any else "nowhere")
            knockouts.append(("title", f"\"{req['title']}\" appears {where}", in_top or in_pos))
        for r in results:
            if r["skills_only"]:
                check("INFO", "skills_only", f"\"{r['term']}\" is only in the skills list; parsers that date "
                      "skills by position give it no years of experience")

    parse_score = max(0, 100 - 25 * sum(1 for c in checks if c[0] == "FAIL")
                      - 8 * sum(1 for c in checks if c[0] == "WARN"))
    kw_score = match_score(results) if req else None

    # ---------- Output ----------
    pages = f", {meta['pages']} page(s)" if meta.get("pages") else ""
    print(f"FILE: {os.path.basename(path)} ({ext[1:]}{pages}, {size_kb} KB)")
    if meta:
        print("META: " + "; ".join(f"{k}={v!r}" for k, v in meta.items() if k != "pages"))
    print("CHECKS:")
    order = {"FAIL": 0, "WARN": 1, "INFO": 2}
    for level, code, msg in sorted(checks, key=lambda c: order[c[0]]) or [("", "", "")]:
        print(f"  {level} {code}: {msg}" if level else "  (none)")
    print("CONTACT:")
    for key in ("name", "email", "phone", "location", "linkedin", "github"):
        print(f"  {key}: {contact.get(key, '(not found)')}")
    print("SECTIONS: " + ", ".join(found))
    print("POSITIONS:")
    for p in positions:
        end = "Present" if p["present"] else fmt(p["end"])
        print(f"  {fmt(p['start'])} – {end} ({months_between(p['start'], p['end'])} mo) | "
              f"{p['head'] or '(no title found)'} | {p['sub']}")
    if not positions:
        print("  (none)")
    print(f"EXPERIENCE: {total_months / 12:.1f} years (overlaps merged); gaps over 6 months: "
          f"{', '.join(gaps) or 'none'}")
    print(f"EDUCATION: highest={degree or 'none'}")
    for line in degree_lines[:4]:
        print(f"  {line}")
    print(f"SKILLS ({len(skills)}): {', '.join(skills[:60]) or '(none)'}")
    if req:
        found_must = sum(1 for r in results if r["kind"] == "must" and r["status"] != "missing")
        found_nice = sum(1 for r in results if r["kind"] == "nice" and r["status"] != "missing")
        print(f"KEYWORDS: must {found_must}/{len(req['must'])}, nice {found_nice}/{len(req['nice'])}")
        for r in results:
            hit = {"variant": f" (as \"{r['hit']}\")", "near": " (spelled differently in the text)"}.get(r["status"], "")
            count = f" x{r['count']}" if r["count"] else ""
            where = f" in {', '.join(r['where'])}" if r["where"] else ""
            print(f"  {r['kind']:<4} {r['status']:<7} {r['term']}{hit}{count}{where}")
        print("KNOCKOUTS:")
        for name, msg, ok in knockouts or [("", "", True)]:
            print(f"  {'pass' if ok else 'FAIL'} {name}: {msg}" if name else "  (none given)")
    overall = round(0.4 * parse_score + 0.6 * kw_score) if kw_score is not None else None
    print(f"SCORE: parse {parse_score}/100" + (f", keywords {kw_score}/100, overall {overall}/100"
                                              if overall is not None else ""))

    if args.text_out:
        with open(args.text_out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"TEXT: {args.text_out}")
    else:
        print("TEXT:\n" + text)


if __name__ == "__main__":
    main()
