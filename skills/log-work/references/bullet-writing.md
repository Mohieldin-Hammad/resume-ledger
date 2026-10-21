# Writing resume bullets

These are the default rules. The user's `rules.md` overrides any of them. Read it first and follow it when the two disagree.

## The XYZ formula

> Accomplished **[X]** as measured by **[Y]**, by doing **[Z]**.

- **X**, the achievement: what changed for the business or the users. Start with a strong past-tense verb.
- **Y**, the measurement: a number with a known source, or a concrete qualitative outcome.
- **Z**, the method: how you did it. Name the key technology only when it helps the reader.

The order can flex ("Cut X from A to B by doing Z" is still XYZ), but all three parts should be there whenever honestly possible.

## Write for the recruiter first

A technical recruiter reads the bullet before an engineer does. So lead with the problem solved and who benefited, in plain words. Keep tool names light in the bullet, because the tech line and the skills section carry the rest.

| Weak (activity) | Strong (outcome) |
|---|---|
| Built an SSE endpoint with Redis pub/sub and tests | Gave support agents live ticket updates with **zero missed messages**, by replacing 5-second polling with server-sent events |
| Wrote 40 unit tests | Cut checkout regressions reaching production to **zero over 6 releases** by adding 40 automated tests to the payment flow |
| Worked on the deployment scripts | Turned a **2-hour manual release into one command** by scripting the deployment |

## Rules and why they matter

- **One achievement per bullet.** Recruiters skim, and two features in one bullet hide both.
- **Never make up a number.** An interviewer will ask "how did you measure that?" If there's no source, use a qualitative Y ("eliminated full re-runs after crashes"). A number from the user's memory is fine if the entry says so in `result | source`.
- **Don't force numbers.** If the user rejects a metric as trivial or misleading (for example a tiny volume), use the rate or the qualitative outcome instead.
- **A count of what you built is not a result.** "15 API routes" or "6 dashboards" describes scope, not impact. Keep scope numbers only when they support a real outcome.
- **Bold only the Y.** Bold on labels or scope numbers dilutes the result.
- **Vary the opening verb.** Five bullets that all start with "Cut" read as a template. Before saving, check the other entries in the same project and pick a different strong verb when one fits.
- **Keep it to about 2 resume lines.** Longer bullets get skipped.
- **Every bullet must make sense alone.** Don't start one with "It…" or "Its…" that depends on the bullet above, because ATS snippets and skimmers read bullets one at a time.
- **No internal names or jargon.** Use project, repo and codename names only if the profile or rules allow them. Otherwise describe it ("a retail client's inventory system").
- **Don't overclaim.** Write "Led" only for real leadership. Don't call internal R&D "production", don't claim a team's work as your own, and don't call a method something it isn't. If you're unsure, ask the user.
- **Interview test:** if the user can't explain the bullet for two minutes, cut it or rewrite it.

## Strong verbs

Cut, reduced, eliminated, replaced, restored, delivered, shipped, launched, built, designed, led, migrated, automated, scaled, secured, unblocked, accelerated, improved, simplified, sped up.

Avoid: "worked on", "helped with", "was responsible for", "participated in", and buzzwords such as "passionate", "results-driven" or "synergy".

## Asking for business context

Commits show *what* changed, not *why*. When the why or the result is missing, ask, but never more than three short questions, and skip any the commits or the user already answered:

1. What was painful or slow before this, and for whom?
2. Who uses it now (internal team, customers, a client)?
3. Is there a result you can point to (time saved, errors cut, rate changed, a user or manager's reaction)? "No number" is a fine answer.
