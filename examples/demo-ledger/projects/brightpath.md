# Brightpath Labs internship

- slug: brightpath
- employer: Brightpath Labs
- type: production
- public_name: none
- period: 2023-01 – 2023-08
- stack: Python, Flask, PostgreSQL
- repos: []
- confidentiality: ""

## Entries

### Search speed-up (2023-05)
- id: brightpath-2023-05-search
- status: approved
- source: manual
- problem: product search in the internal catalogue took several seconds
- action: added full-text indexes in PostgreSQL and paginated the API
- result: search went from ~3s to ~300ms | source: own measurement before and after
- evidence: none (repo access ended with the internship)
- tags: roles=[backend], keywords=[PostgreSQL, Full-Text Search, Flask, Python]
- bullet: Reduced catalogue search time from **~3s to ~300ms** by adding PostgreSQL full-text indexes and paginating the API.
- bullet_short: Reduced search time **from ~3s to ~300ms** with PostgreSQL full-text indexes.
- interview: GIN index on a tsvector column. Expect: "Why not Elasticsearch?"

### Onboarding docs (2023-07)
- id: brightpath-2023-07-docs
- status: draft
- source: manual
- problem: new interns took a week to set up the dev environment
- action: wrote a setup script and a guide
- result: unknown | source: none
- evidence: none
- tags: roles=[devops], keywords=[Bash, Documentation]
- bullet: Wrote a setup script and onboarding guide for new interns.
- bullet_short: Wrote intern onboarding script and guide.
- interview: ""
