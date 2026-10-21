---
name: log-work
description: Capture finished work as verified, recruiter-ready resume bullets in a personal markdown "works ledger", so you never have to dig through old repos again when you need a resume. Use this whenever the user says they finished, shipped, merged or wrapped up a feature, a fix, a project or a client delivery and wants to "log it", "save it for my resume", "add it to my brag doc", "turn my commits into resume bullets" or "update my works ledger". Also use it to set up the ledger for the first time (init), or to import an existing resume (.tex, .md or .pdf) into the ledger. Pairs with tailor-resume, which reads the ledger to build job-specific resumes.
---

# log-work

Turns the work the user just finished into a **ledger entry**: a short, verified record of the problem, what they did, the result and the evidence, plus ready-to-use XYZ resume bullets. Entries accumulate in one markdown file per project inside a folder the user owns. Later, `tailor-resume` picks from them for a specific job description.

The skill repo holds no personal data. Everything about the user (identity, timeline, author emails, confidentiality rules, projects) lives in their ledger folder.

## Modes

Choose from the user's words:

| User says | Mode |
|---|---|
| "set up", "first time", or no ledger is found | **init** |
| "import my resume", or gives a resume file | **import** |
| anything else ("log this feature", "I just shipped X") | **capture** (default) |

Always start by running `scripts/find_ledger.sh`. If it exits non-zero, run **init** first, then continue with what the user asked for.

## Always load the user's rules first

Before drafting anything, read `<ledger>/profile.md` and `<ledger>/rules.md`. Then read `references/bullet-writing.md` for the default style. **The user's rules win any conflict.** They record decisions the user already made: names that must never appear, facts that must stay consistent, wording they rejected. Ignoring them makes the user repeat corrections, which is the very problem this skill exists to remove.

The ledger file layout is in `references/entry-format.md`.

---

## Mode: init

1. Ask where the ledger should live. Suggest `~/resume/ledger` unless the user named a place.
2. Create `<ledger>/projects/` and `<ledger>/applications/`. Copy `assets/templates/profile.example.md` → `profile.md` and `rules.example.md` → `rules.md`. Never overwrite existing files.
3. Write `${XDG_CONFIG_HOME:-~/.config}/resume-ledger/config.yaml` from `assets/templates/config.example.yaml`, with `ledger_dir: <path>`. Tell the user they can use `RESUME_LEDGER_DIR` instead.
4. Prefill `profile.md` with what you can detect, and show it for confirmation:
   - author emails from `git config user.email` (and the global one);
   - name from `git config user.name`, only if it looks like a full name, not a handle such as `jdoe` or `Jane-Doe`.
   If the user will import a resume next, leave the identity fields for import to fill: values you prefilled in this init don't count as "filled by the user".
5. Offer **import**, if the user has an existing resume, so the ledger doesn't start empty.

## Mode: capture (default)

1. **Find the project.** Match the current repo's path or `git remote get-url origin` against the `repos:` lists in `<ledger>/projects/*.md`. If nothing matches, ask which project this belongs to, or create a new project file from `assets/templates/project.example.md`. Ask for the type and whether a public name may be used, because these decide how the bullets may describe the work.
2. **Collect the new work.**
   ```bash
   scripts/new_commits.sh --authors "<author_emails from profile, comma-separated>" --since <last_logged> --repo <path>
   ```
   If the output has a `TRUNCATED` line, rerun with the `--max` it suggests, so no commits are skipped when `last_logged` moves. If the user named a feature or a commit range, focus on that. Read the key diffs for the files with the biggest changes, so you understand what was actually built. Commit messages alone often mislead.
   - Credit only commits from the user's author emails.
   - If a teammate wrote most of an area, say so in `evidence` and keep the claim to the user's own part.
3. **Group the commits into achievements.** One feature, or one problem solved, is one entry. A refactor or a fix usually belongs inside the entry it supported, not in an entry of its own.
4. **Ask for business context**, using at most three short questions (see "Asking for business context" in `references/bullet-writing.md`). Skip any the commits, the user's message or the existing ledger already answer. If the user is in a hurry, draft with a qualitative result and mark it `status: draft`.
5. **Draft the entry**, following `references/entry-format.md`.
   - Fill in `problem`, `action`, `result | source`, `evidence` (short hashes, key files, test count), `tags`, `bullet`, `bullet_short` and `interview`.
   - Write numbers only when they have a source.
   - Check every bullet against `rules.md`: forbidden names, R&D vs production, claims of leadership.
6. **Show the draft and wait for approval.** Present the entry as it will be saved. Apply the user's edits.
7. **Save.** Add the entry under `## Entries`, newest first, with `status: approved`. Set that repo's `last_logged` to the newest commit you covered.
8. **Learn from corrections.** If the user corrected something that will come up again ("never call it X", "that was part-time"), offer to add a line to `rules.md` or `profile.md`, so the correction sticks.

Finish by stating the file you wrote and the entry title, in one or two lines.

## Mode: import

Goal: seed the ledger from a resume the user already has, so tailoring works on day one.

1. Read the file:
   - `.tex` or `.md` directly;
   - `.pdf` with `pdftotext -layout`.
2. Map each role to a profile `Experience` item, and each bullet to a project. Propose the project files (slug, employer, type) and confirm them in one question. When a role has clearly separate streams (say, a mobile app and a data pipeline), use one project per stream.
3. Turn each bullet into an entry with:
   - `status: draft`;
   - `source: imported resume`;
   - the bullet text kept as written;
   - `problem`, `action` and `result` filled only from what the bullet says;
   - `evidence: none yet`.
   Don't add facts the resume doesn't state. The point is to capture, not to improve.
4. Fill in the profile's identity, education, skills and timeline from the resume, where the profile is still empty. Never overwrite fields the user already filled.
5. Show a compact summary (projects, number of entries, profile fields filled) and ask the user to approve the batch. On approval, set the status to `approved`. Leave as `draft` any entries the user flags.
6. Suggest running capture later in each repo, to attach commit evidence.

## Quality bar

The entry should be something the user can defend in an interview. Prefer fewer strong entries to many weak ones. When honesty and impressiveness conflict, choose honesty, and tell the user what evidence would make the bullet stronger.
