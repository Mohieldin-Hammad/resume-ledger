# resume-ledger

Three [Claude Code](https://claude.com/claude-code) skills that keep your resume up to date **as you work**, instead of in a panic before you apply, and show you how an ATS will read it.

- **`log-work`**: when you finish a feature, it reads your new commits, asks you up to 3 quick questions about why the work mattered, and saves a verified entry to your **works ledger**. Each entry holds the problem, what you did, the result and its source, the evidence (commit hashes) and ready-to-use XYZ bullets.
- **`tailor-resume`**: give it a job description. It picks the best-matching entries from your ledger and builds a **one-page, ATS-friendly resume** (LaTeX → PDF, page count and text extraction checked), plus a **match report** of covered requirements, gaps and interview prep.
- **`ats-check`**: give it any resume (PDF, DOCX or text) and, optionally, a job description. It reads the file the way an applicant tracking system does: extracts the text, parses contact details, positions, dates, education and skills, flags what breaks parsing, scores keyword and knockout matches, and writes a report of what to fix first. Works without a ledger.

No rescanning old repos, no rewriting the same bullets every time, and no made-up numbers.

```
finish a feature ──/log-work──▶  ledger/projects/*.md  ──/tailor-resume <job description>──▶  resume.pdf + match-report.md
                                                                          any resume ──/ats-check──▶  ats-report.md
```

## Why

Good bullets follow Google's XYZ formula: *accomplished [X] as measured by [Y], by doing [Z]*. The Y and the "why" are the parts you forget months later, and commits never record them. `log-work` captures them while they're fresh. It also refuses to invent metrics, because every number on a resume is an interview question.

## Install

```bash
git clone <this repo> ~/resume-ledger
mkdir -p ~/.claude/skills
ln -s ~/resume-ledger/skills/log-work ~/.claude/skills/log-work
ln -s ~/resume-ledger/skills/tailor-resume ~/.claude/skills/tailor-resume
ln -s ~/resume-ledger/skills/ats-check ~/.claude/skills/ats-check
```

The scripts need `bash`, `git` and Python 3 (standard library only). To build PDFs you also need `pdflatex`, `pdfinfo` and `pdftotext`. They come from TeX Live and poppler-utils, e.g. `sudo apt install texlive-latex-extra poppler-utils`, or MacTeX plus `brew install poppler`.

## Quick start

```text
> /log-work init                        # creates your ledger + profile/rules files
> /log-work import ~/old-resume.pdf     # optional: seed the ledger from your current resume
... finish a feature in any repo ...
> /log-work                             # capture it
... later ...
> /tailor-resume <paste a job description>
> /ats-check ~/Downloads/My_Resume.pdf <paste a job description>   # works on any resume
```

## Your data stays yours

The skills contain **no personal data**. Everything about you lives in a ledger folder you choose:

```
<ledger>/
  profile.md        name, contact, timeline, education, skills, git author emails
  rules.md          your own rules: names that must never appear, confidential projects, wording to keep
  projects/*.md     one file per project, entries newest first
  applications/     generated resumes + match reports, one folder per application
```

The skills find it through `$RESUME_LEDGER_DIR`, or `~/.config/resume-ledger/config.yaml` (`ledger_dir: ...`). Keep the ledger in a private place (a private git repo is a good idea). **Never commit it to this repo.**

`rules.md` is where your corrections live. If you tell the skill "never mention the client's name" or "that job was part-time", it offers to save the correction there, and both skills obey it from then on.

## Repo layout

```
skills/log-work/        SKILL.md, references (entry format, bullet writing), init templates, scripts
skills/tailor-resume/   SKILL.md, references (selection, ATS checklist), Jake's Resume template, build checker
skills/ats-check/       SKILL.md, references (how ATS work, scoring), ATS parser simulation
examples/demo-ledger/   a fictional persona (Alex Rivera) showing what a ledger looks like
examples/demo-resume.tex a fictional resume for trying `import`
```

## Customize

All settings live in the `Resume settings` part of `profile.md`:

- **Paper:** `paper: letter` (US, Canada) or `paper: a4` (most other countries).
- **Sections:** `section_names` sets which sections appear, in order. Add `Projects` to show personal, open-source or academic project files, or `Certifications` / `Awards` to show the profile's `Other sections`. To add a new kind of section to the template itself, see the "Adding a section" comment in `skills/tailor-resume/assets/jake-resume.tex`.
- **Side projects:** log them like any other work: run `/log-work` in the project's repo and choose `personal`, `open-source` or `academic` as the type. Don't add the project's slug to a role's `projects:` list in `profile.md`, or the resume presents it as work for that employer. Then choose when it appears:
  - **On one resume:** ask when you build it, e.g. `/tailor-resume <job description> — include my <project> side project in a Projects section`.
  - **On every resume:** add `Projects` to `section_names`. tailor-resume then shows a project when it covers a must-have the roles don't, and the match report names any it left out.
  - If a project already appears elsewhere (say, a graduation project under Education), mention it or add a rule to `rules.md`, so it isn't shown twice.
- **Your own template:** set `template: /path/to/your.tex`. tailor-resume reuses its preamble and macros. The bundled default is Jake Gutierrez's "Jake's Resume" (MIT), tuned for clean ATS text extraction.

## License

MIT; see [LICENSE](LICENSE). The bundled resume template is adapted from Jake's Resume (MIT), which builds on sb2nov/resume.
