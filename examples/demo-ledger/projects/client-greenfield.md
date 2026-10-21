# Logistics client tracking pipeline (client name withheld)

- slug: client-greenfield
- employer: Acme Analytics
- type: client
- public_name: none
- period: 2024-08 – 2024-12
- stack: Python, Kafka, FastAPI, Docker
- repos:
  - path: ~/code/greenfield-pipeline
    last_logged: 0f9e8d7
- confidentiality: never name the client

## Entries

### Real-time shipment tracking (2024-10)
- id: client-greenfield-2024-10-tracking
- status: approved
- source: commits
- problem: the client's dispatchers learned about delayed trucks from phone calls, hours late
- action: built a Kafka pipeline that ingests GPS events and flags late shipments, served through a FastAPI service
- result: delay alerts arrive within a minute instead of hours | source: client acceptance test
- evidence: greenfield-pipeline, commits 3c4d5e6..9a8b7c6
- tags: roles=[backend, data], keywords=[Kafka, FastAPI, Python, Streaming, Docker]
- bullet: Delivered shipment-delay alerts to a logistics client in **under a minute instead of hours** by building a Kafka pipeline that ingests GPS events and flags late trucks through a FastAPI service.
- bullet_short: Delivered delay alerts **in under a minute instead of hours** with a Kafka GPS-event pipeline.
- interview: consumer groups per region; late = ETA drift over a threshold. Expect: "How did you handle out-of-order events?"

### One-command deployment (2024-12)
- id: client-greenfield-2024-12-deploy
- status: approved
- source: commits
- problem: the client's IT team needed a day of manual steps to install each release
- action: packaged the stack with Docker Compose and wrote installer scripts with health checks
- result: install went from about a day to one command | source: client IT handover sign-off
- evidence: greenfield-pipeline, commits 7e6..0e8d7
- tags: roles=[devops], keywords=[Docker, Docker Compose, Bash, Automation]
- bullet: Automated client installs, turning **about a day of manual steps into one command**, by packaging the stack with Docker Compose and scripted health checks.
- bullet_short: Automated installs, **from a day to one command**, with Docker Compose and installer scripts.
- interview: idempotent scripts; health checks gate each stage. Expect: "What happens if a step fails halfway?"
