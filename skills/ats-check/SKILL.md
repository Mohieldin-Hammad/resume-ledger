---
name: ats-check
description: Review a resume or CV the way an applicant tracking system (ATS) reads it. Extracts the text a parser gets, maps it to profile fields (contact, positions and dates, years of experience, education, skills), flags everything that breaks parsing, and scores keyword and knockout matches against a job description, then writes a report with prioritized fixes. Use this whenever the user asks whether their resume or CV is "ATS friendly", wants an "ATS score", "ATS check" or resume review, asks how Workday, Greenhouse, Lever or another ATS would read their file, or wants to see how well their CV matches a job posting before applying. Works on any PDF, DOCX or text resume; no works ledger needed.
---

# ats-check

Shows the user **what an ATS actually sees** in their resume, and what to fix. A real ATS does three things with an upload: it extracts the text, a parser turns that text into profile fields, and recruiters filter and search those fields (knockouts, keywords, titles). This skill simulates all three with `scripts/ats_parse.py`, then you check the result and explain it.

No vendor publishes its parser, so this is a faithful simulation of the common pipeline, not a copy of one product. Say so in the report, and never present the score as what a specific employer will see.

## Inputs

- **The resume:** the exact file the user will upload. PDF and DOCX are read as they are; `.txt` and `.md` too.
  - `.tex`: compile it first (`pdflatex`), then check the PDF.
  - `.doc`, `.odt`, `.rtf`, `.pages`: convert with `soffice --headless --convert-to pdf <file>` if LibreOffice is installed; otherwise ask the user to export a PDF.
- **Optional job description:** pasted text, a file, or a URL (fetch it if you have a fetch tool). Without one, run the parse checks only, and say that keyword and knockout scoring needs a posting.

## Steps

### 1. Load the background
Read `references/how-ats-work.md`. It explains each check, so your report can say *why* something matters and how much.

### 2. Turn the job description into a requirements file
Skip this step if there is no job description. Otherwise write `requirements.txt` next to where the report will go:

```text
# <Role> at <Company>
title: Backend Engineer           # the job title exactly as posted
years: 3                          # minimum years required, if stated
degree: bachelor                  # phd | master | bachelor | associate | diploma, if required
must: Python
must: PostgreSQL | Postgres       # first spelling = the posting's; then common alternates
must: CI/CD | continuous integration
nice: Kubernetes | K8s
```

- `must` = required or "must have"; `nice` = "preferred", "bonus", "plus".
- Use the posting's **exact spelling first**. ATS matching ranges from literal to synonym-aware, and only the exact spelling is safe with both. Add alternates after `|` only when they really mean the same thing.
- Hard skills, tools, platforms, certifications and methods only. Leave out soft skills ("team player") unless the posting repeats them.
- Usually 8–25 terms. Write a term once even if the posting repeats it.

### 3. Run the parser
```bash
python3 -I scripts/ats_parse.py <resume> --requirements <requirements.txt> --text-out <dir>/ats-text.txt
```
It prints tagged sections: `CHECKS` (`FAIL`, `WARN`, `INFO` with a code), `CONTACT`, `SECTIONS`, `POSITIONS`, `EXPERIENCE`, `EDUCATION`, `SKILLS`, `KEYWORDS` (`exact`, `variant`, `near`, `missing`, plus the sections each term was found in), `KNOCKOUTS` and `SCORE`. For PDFs, the main text is the stream-order extraction many parsers use; a second reading-order extraction is compared against it (`reading_order`, `dates_detached`).

### 4. Verify against the text
Read `ats-text.txt` yourself. The parser is heuristic, like a real one, so check:
- every position in `POSITIONS` has the right title, employer and dates;
- the reading order makes sense, and no bullet is cut or mixed with another column;
- each `missing` keyword really is absent (an ambiguous short term like "Go" or "R" can mislead the count either way).

If the script got something wrong that a real parser would get right, correct it in the report and say so. If it got something wrong because the resume is genuinely ambiguous, that's a finding: a real parser can trip on it too.

### 5. Write the report
Save `<resume-name>-ats-report.md` next to the resume, unless the user asks for another place:

```markdown
# ATS report: <file name> (for <Role> at <Company>)
**Scores:** parse <n>/100 · keywords <n>/100 · overall <n>/100. A simulation, not a vendor's score; see "How this was scored".

## What the ATS profile would show
| Field | Parsed value | OK? |
|---|---|---|
| Name / Email / Phone / Location / Links | ... | ✅ / ⚠️ / ❌ |
| Positions | <title, employer, dates> per row | |
| Total experience | <n> years | |
| Education | <highest degree> | |
| Skills | <count>, <first few> | |

## Fix first
1. <the highest-impact fix: what is wrong, the evidence from the extracted text, exactly how to fix it>
...

## Parsing checks
<each FAIL and WARN: what happened, why it matters, the fix; INFO items in one short list>

## Keyword match
| Requirement | Must/Nice | Status | Where found |
|---|---|---|---|
<then: which missing terms the user can honestly add, and where (a bullet beats the skills list)>

## Knockouts
<years, degree and title: pass or fail, and what to do about each fail>

## How this was scored
<one paragraph, from the scoring section of references/how-ats-work.md>
```

### 6. Reply
In a few lines: the three scores, the top 3 fixes, and the report's path. Offer to re-run after the user edits the file.

## Principles

- **Show, don't guess.** Every finding quotes the extracted text or the parsed field it comes from.
- **Fix order:** parsing failures first (an unreadable resume can't match anything), then knockouts, then missing must-have keywords, then warnings, then nice-to-haves.
- **Honest keywords only.** Suggest adding a term only if the user has that experience; otherwise list it as a gap. Never suggest hidden text, white text or keyword stuffing. It all shows up in the extracted text and the parsed profile, which a recruiter reads.
- **Keep the user's voice.** Suggest concrete wording changes for bullets, but don't rewrite the whole resume unless asked.
- If the resume was built with **tailor-resume** from a works ledger, offer to apply the fixes there and rebuild, so the ledger stays the source of truth.
