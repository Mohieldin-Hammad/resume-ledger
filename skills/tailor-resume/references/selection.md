# Choosing what goes on the page

A tailored resume is a selection, not a rewrite. Every bullet comes from an approved ledger entry, and the job is to pick and order them so the job description's must-haves are visibly proven.

## 1. Read the job description

Extract and write down (these go into the match report):

- **Target title**: the exact wording, e.g. "AI Engineer", "Backend Engineer II".
- **Must-haves**: required skills, years of experience, degree, location or work authorization.
- **Nice-to-haves**: "preferred", "bonus", "plus".
- **Keywords**: the job description's exact spellings, including acronyms ("LLM", "CI/CD", "Kubernetes", "RAG"). An ATS often matches literally.
- **Seniority signals**: years required, "lead", "mentor", "own".
- **Domain**: e.g. fintech, security, healthcare. A domain match is a tiebreaker.

## 2. Score each approved entry

Give rough points. The reasoning matters more than the arithmetic.

| Signal | Points |
|---|---|
| Each must-have keyword the entry genuinely demonstrates (in `tags.keywords`, `action` or `bullet`) | +3 |
| Each nice-to-have keyword demonstrated | +1 |
| `tags.roles` matches the role family (ai, backend, …) | +2 |
| Strength of the result: quantified with a source | +2 |
| Strength of the result: qualitative | +1 |
| Strength of the result: none | 0 |
| From the last 2 years | +1 |
| Domain match | +1 |
| Duplicates a stronger selected entry | −3 |

**"Genuinely demonstrates"** means the entry shows the person *using* the skill. A keyword that appears only in the stack list counts at half value.

## 3. Fill the page

- Keep **every role** from `profile.md`. Dropping a role creates an unexplained gap. A weak or old role can shrink to 1 bullet.
- Typical one-page budget: 9–13 bullets in total, with the most recent role carrying the most.
- Inside a role with several streams, group the bullets under short theme labels (`\resumeGroup`), ordered by relevance to the job description.
- Order bullets within a role or group by score, with the strongest first.
- Prefer `bullet` (the full XYZ version). Fall back to `bullet_short` when space is tight.
- No more than two bullets on the page should open with the same verb. Swap in another strong verb when the fact stays the same.
- **Projects** (if `section_names` includes it, or the user asked for it for this resume): use entries from `personal`, `open-source` or `academic` project files that no role lists. They matter most for early-career profiles; for experienced ones, include them only when they cover a must-have the roles don't. If `section_names` has no Projects but such an entry would cover a must-have, say so under "Gaps worth closing" in the match report, with the one-line `section_names` change.
- The **Summary** names the target title (only if it's honest for the person), the strongest proof in 2–3 lines, and up to 3 must-have keywords the selected bullets back up. No buzzwords ("passionate", "results-driven").
- Reorder the **Skills** lines so the job's family comes first. Inside each line, put the job-description keywords the person has first.
  - Remove skills that are unrelated to this job only if space is needed.
  - Never add a skill the ledger and profile don't support.

## 4. Honesty checks (they go in the match report)

- **Years of experience:** compute it from the profile dates, and separate full-time from part-time. If the job asks for more, say so plainly. Never stretch it.
- **Location and work authorization:** compare the job's requirements with the profile's `location` and `work_authorization`. Report any mismatch; recruiters often screen on this first.
- **Keywords:** every job-description keyword placed on the page must trace to an entry or a profile skill. List the missing must-haves instead of inventing coverage.
- **The user's rules:** re-check `rules.md` on the final text (forbidden names, R&D vs production, fixed wordings).
- **Draft entries:** entries with `status: draft` are excluded. If an important one is still a draft, mention it in the report.
