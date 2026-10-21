---
name: tailor-resume
description: Build a one-page, ATS-friendly resume tailored to a specific job description from the user's works ledger (the verified entries collected by log-work), plus a match report of covered and missing requirements. Use this whenever the user pastes or links a job posting or job description and wants a resume or CV for it, wants to know which of their work fits a role, asks "what should I put on my resume for this job", or wants to check how well they match a position. Works from the ledger instead of rescanning repos. If no ledger exists yet, it points the user to log-work init or import.
---

# tailor-resume

Turns **job description + works ledger → tailored resume (LaTeX → PDF) + match report**. It never rescans the user's repos and never invents experience. Every bullet on the page traces back to an approved ledger entry, or to a fact in the profile.

## Inputs

- **Job description:** pasted text, a file path, or a URL (fetch it if you have a fetch tool; otherwise ask for the text).
- Optional: company name, role name, page limit, or a strategy note from the user ("emphasize backend").

## Steps

### 1. Load the ledger and the user's rules
Run `scripts/find_ledger.sh`. If it fails, stop and tell the user to run **log-work init** (or **log-work import** with their current resume).

Read:
- `<ledger>/profile.md`: facts, timeline, skills, template choice, page limit;
- `<ledger>/rules.md`: confidentiality and wording rules. These override everything else here, because they record corrections the user already made once;
- every `<ledger>/projects/*.md`. Use only entries with `status: approved`.

### 2. Analyse the job description and select entries
Follow `references/selection.md`: extract must-haves and keywords, score the entries, choose the bullets, plan the Summary and Skills order, and run the honesty checks.

If the user's fit is weak (for example, the job requires far more years, or a core skill has no evidence), say so up front in a sentence and continue. Don't silently pad the resume.

### 3. Write the resume
- **Folder:** `<ledger>/applications/<YYYY-MM-DD>-<company-slug>-<role-slug>/`.
  - Save the job description as `jd.md`.
  - Write `resume.tex`.
- **Template:**
  - If `profile.md` names a custom template, copy its preamble and macros and reuse its structure.
  - Otherwise use `assets/jake-resume.tex` and replace everything between `%% ==== BODY START ====` and `%% ==== BODY END ====`.
  - If the profile says `paper: a4`, change `letterpaper` to `a4paper` in `\documentclass`.
  - Set `\hypersetup{pdftitle={<Name> - Resume}, pdfauthor={<Name>}}` at the top of the body.
- **Content:**
  - Sections follow the profile's `section_names`, in that order (the default is Summary, Work Experience, Technical Skills, Education).
  - Header and education come from the profile. Add `work_authorization` to the contact line only when it is filled and the job asks about location or visas.
  - For roles, use the profile's experience list in order, with each role's `note` line if present (`\resumeNote`).
  - Write every date as `Mon YYYY – Mon YYYY` or `Mon YYYY – Present`, converting from the profile's `YYYY-MM`.
  - Bullets: the chosen entries' text. You may tighten wording to fit the space, or swap the opening verb for another so verbs don't repeat, but keep every fact and every number exactly as the entry states it.
  - **Projects** (only if listed in `section_names`, or the user asks for it for this resume; then place it after Work Experience): entries from `personal`, `open-source` or `academic` project files that no role lists, with `\resumeProjectHeading`.
  - **Other sections** (Certifications, Awards, …): from the profile's `Other sections`, only if listed in `section_names`. The template's "Adding a section" comment shows the pattern.
- **LaTeX:** escape special characters (see `references/ats-checklist.md`). Bold only the measured result.

### 4. Build and check
```bash
scripts/build_check.sh <app-dir>/resume.tex <page_limit>
```
Then read the generated `resume.txt` (the ATS view) and check it against `references/ats-checklist.md`.
- **Over the limit (exit 4):** drop or shorten the lowest-scoring bullet and rebuild. Bullets that wrap for 1–2 words (`short_wraps`) are the cheapest place to save a line.
- **Exit 5:** template text is still on the page. Replace it.
- **Compile failure:** usually an unescaped `&`, `%` or `_`.
- Repeat until the build exits 0. Don't fix overflow by shrinking fonts or margins below the template's values.

When it passes, copy `resume.pdf` to `<Firstname>_<Lastname>_<Role>_Resume.pdf` in the same folder. That is the file to send; recruiters download dozens of files named `resume.pdf`.

### 5. Write the match report
Write `<app-dir>/match-report.md`:

```markdown
# Match report: <Role> at <Company>
## Fit summary
<2–3 sentences: overall fit, biggest strengths, biggest gap>
## Requirements
| Requirement | Must/Nice | Covered by | Status |
|---|---|---|---|
| Python, 3+ yrs | Must | profile timeline (2.5 yrs) | ⚠️ partial |
## Keywords
- On the page: ...
- In the job description but not supported by the ledger: ...  (do not add these without evidence)
## Selected entries
- <entry id>: why it was chosen
## Honesty flags
- <anything an interviewer may probe, e.g. a number's source, part-time years>
## Interview prep
- <for the top 3–5 bullets: the `interview` notes from the ledger>
## Gaps worth closing
- <draft entries to approve, work worth logging, skills to evidence>
```

### 6. Report back
Give the paths to the named PDF and `match-report.md`, the fit summary, and the top 2–3 gaps, in a few lines. Offer to adjust the emphasis (for example, more backend, fewer AI bullets) and rebuild. If the ats-check skill is installed, offer to run it on the PDF with this job description for a full ATS simulation.

## Principles

- **Select, don't invent.** The ledger is the only source of claims. When the job wants something the ledger lacks, the right output is a gap in the report, not a creative bullet.
- **Match the job description's vocabulary honestly.** Rewording "Postgres" to the job's "PostgreSQL" is good. Adding "Kubernetes" because the job description mentions it is not.
- **One page means making choices.** A weaker bullet that is on-target beats a strong bullet that is irrelevant.
