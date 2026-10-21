# Profile

The source of truth for facts that must stay the same on every resume. Both skills read this file before writing anything. Keep it accurate. Dates here should match LinkedIn and what a background check would confirm.

## Identity
- name: Your Name
- headline: Software Engineer            # the title line under your name
- email: you@example.com
- phone: +1 555 000 0000
- location: City, Country
- work_authorization: ""                 # e.g. "EU citizen; open to relocation". Shown only if filled
- links:
  - linkedin.com/in/your-handle
  - github.com/your-handle

## Git identity
Emails used as the commit author. log-work credits only commits from these.
- author_emails:
  - you@example.com

## Experience
List every role, newest first. tailor-resume never drops a role, because missing roles create unexplained gaps.

- role: Software Engineer
  employer: Example Corp
  url: example.com
  dates: 2024-06 – present
  type: full-time                       # full-time | part-time | contract | internship
  location: Remote
  note: ""                              # optional line shown under the role, e.g. a part-time period
  projects: [example-project]           # project slugs in projects/

## Education
- degree: B.Sc. Computer Science
  school: Example University
  dates: 2019-09 – 2023-06
  location: City, Country
  gpa: ""                               # leave empty to omit
  extras:                               # e.g. a thesis or capstone line; awards
    - ""

## Skills
Group your skills by heading. Keep only skills you can discuss for 10 minutes in an interview.
- AI / ML: ""
- Backend: ""
- Data & DevOps: ""
- Frontend: ""
- Spoken Languages: ""                  # e.g. "English (Native), German (B2)". Not "Languages": ATS reads that as programming languages

## Other sections (optional)
Anything that is not a role or a project, e.g. certifications or awards. To show one, add its name to `section_names` below.
- Certifications: ""                    # e.g. "AWS Certified Developer – Associate (2025)"
- Awards: ""

## Resume settings
- template: default                     # "default" = bundled Jake template, or a path to your own .tex
- paper: letter                         # letter (US, Canada) | a4 (most other countries)
- page_limit: 1
- section_names: [Summary, Work Experience, Technical Skills, Education]
  # page order. Optional extras: Projects (personal, open-source or academic project files), Certifications, Awards
