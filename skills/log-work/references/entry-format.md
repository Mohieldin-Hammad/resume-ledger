# Ledger format

The ledger is a folder of plain markdown files that the user owns. Nothing in it belongs in the skill repo.

```
<ledger_dir>/
  profile.md            personal facts: identity, contact, timeline, education, author emails
  rules.md              personal writing + confidentiality rules (override the skill defaults)
  projects/<slug>.md    one file per project: header, then entries (newest first)
  applications/         written by tailor-resume
```

## Locating the ledger

Run `scripts/find_ledger.sh`. It prints the ledger path, or exits non-zero with a message if none is configured. Resolution order:

1. `$RESUME_LEDGER_DIR`
2. `ledger_dir:` in `${XDG_CONFIG_HOME:-~/.config}/resume-ledger/config.yaml`

## Project file

A slug is short, lowercase and hyphenated. Prefix it with the employer or context so files sort sensibly, for example `acme-insights.md`, `client-greenfield.md` or `personal-budget-app.md`.

```markdown
# <Display name used in your own notes>

- slug: acme-insights
- employer: Acme Analytics            # who you did it for
- type: production                    # production | r&d | client | personal | academic | open-source
- public_name: "Insights"             # the name allowed on a resume, or "none" to describe it generically
- period: 2025-06 – present
- stack: Python, Django, PostgreSQL
- repos:
  - path: ~/code/insights-api
    last_logged: 3f2a9c1             # newest commit already captured (set by log-work)
- confidentiality: never name internal services; no customer names

## Entries

<entries go here, newest first>
```

`last_logged` is what makes capture incremental. Update it after every approved entry, so the same commits are never scanned or credited twice.

## Entry

```markdown
### <Short feature title> (YYYY-MM)
- id: acme-insights-2025-09-live-progress
- status: approved                    # approved | draft
- source: commits                     # commits | imported resume | manual
- problem: <the pain, and who felt it>
- action: <what you built or changed: the Z>
- result: <the outcome: the Y> | source: <how you know: dashboard, ticket, measurement, user's own statement>
- evidence: <repo>, commits <short hashes>, key files, tests added
- tags: roles=[backend, fullstack], keywords=[Server-Sent Events, Redis, Django]
- bullet: <full XYZ bullet, at most about 2 resume lines>
- bullet_short: <one-line version>
- interview: <how to explain it in 2 sentences, and the follow-up question you should expect>
```

### Field rules

- **status:** `draft` entries are never used by tailor-resume until the user approves them. Imported entries start as `draft`.
- **result:** if there is no number with a known source, write a qualitative outcome ("eliminated manual re-runs"). Never make up a number. "unknown" is acceptable.
- **evidence:** only commits whose author email is listed in `profile.md`. Shared work is credited for the author's part only.
- **tags.roles:** helps tailoring pick bullets. Use a small, consistent vocabulary: `ai`, `ml`, `backend`, `frontend`, `fullstack`, `data`, `devops`, `security`, `leadership`, `testing`.
- **tags.keywords:** the exact spellings a job description would use, including the full form plus the acronym where common, e.g. `Retrieval-Augmented Generation (RAG)`.
