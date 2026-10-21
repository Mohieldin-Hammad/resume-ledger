# Acme Insights (analytics SaaS)

- slug: acme-insights
- employer: Acme Analytics
- type: production
- public_name: "Acme Insights"
- period: 2024-03 – present
- stack: Python, Django, PostgreSQL, Redis, Celery, React
- repos:
  - path: ~/code/insights-api
    last_logged: c07dcb1
- confidentiality: no customer names

## Entries

### LLM incident summaries with an evaluation suite (2025-05)
- id: acme-insights-2025-05-llm-summaries
- status: approved
- source: commits
- problem: on-call analysts read hundreds of raw alert lines per incident before they understood what broke
- action: built LLM-generated incident summaries with retrieval over past incident notes, plus an evaluation suite that scores them against analyst-written summaries
- result: median triage time fell from ~25 to ~10 minutes | source: on-call team's before/after review, Q2 2025
- evidence: insights-api, commits 9c1e2aa..41bd7f0, summaries/, eval/; 38 tests
- tags: roles=[ai, backend], keywords=[Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), LLM Evaluation, Embeddings, Python, Celery]
- bullet: Cut median incident triage time from **~25 to ~10 minutes** by adding LLM-generated incident summaries grounded in past incident notes (RAG), validated by an evaluation suite against analyst-written summaries.
- bullet_short: Cut incident triage time **from ~25 to ~10 minutes** with RAG-grounded LLM incident summaries.
- interview: retrieval over embedded past notes, a prompt that cites sources, and a 120-case golden set scored on factuality. Expect: "How did you stop hallucinations?" → citations plus a factuality check in the evals.

### Faster scheduled reports (2024-11)
- id: acme-insights-2024-11-report-speed
- status: approved
- source: commits
- problem: scheduled customer reports took 40+ seconds to generate and often timed out at month end
- action: rewrote the slowest ORM queries, added composite indexes, and cached aggregates in Redis
- result: p95 report generation went from 40s to 4s; month-end timeouts went to zero | source: APM dashboard
- evidence: insights-api, commits 77ab310..c2f9e04, reports/queries.py; 12 tests
- tags: roles=[backend], keywords=[PostgreSQL, Redis, Django, Performance Optimization, SQL]
- bullet: Sped up p95 report generation from **40s to 4s** and eliminated month-end timeouts by rewriting slow queries, adding composite indexes and caching aggregates in Redis.
- bullet_short: Sped up p95 report generation **from 40s to 4s** with query rewrites, indexes and Redis caching.
- interview: EXPLAIN ANALYZE showed nested loops on an unindexed join; caching is invalidated on ingest. Expect: "How did you handle cache staleness?"

### Role-based access control (2024-07)
- id: acme-insights-2024-07-rbac
- status: approved
- source: commits
- problem: every user could see every workspace's dashboards, which blocked two enterprise deals
- action: designed role-based access control with 4 roles, enforced in the API and the UI
- result: unblocked enterprise onboarding (sales confirmed it removed the blocker) | source: sales lead's statement
- evidence: insights-api, commits 1a2b3c4..5d6e7f8; 30 tests
- tags: roles=[backend, security], keywords=[RBAC, Django, REST APIs, Authorization]
- bullet: Unblocked **two stalled enterprise deals** by designing role-based access control with 4 roles enforced across the API and UI.
- bullet_short: Unblocked **two enterprise deals** by adding role-based access control across API and UI.
- interview: permission checks in one decorator layer plus object-level filters. Expect: "How did you test that nothing leaked?"
