# How applicant tracking systems read a resume

Use this to explain findings. Keep claims at this level of confidence: vendors don't publish their parsers, and behaviour differs between products and versions.

## The pipeline

1. **Text extraction.** The ATS turns the upload into plain text. Text inside images, scanned pages and icon fonts is lost or turns into junk. In DOCX files, some parsers skip text boxes, headers and footers.
2. **Parsing.** A resume parser splits the text into sections by their headings and fills profile fields: name, email, phone, location and links; each position (title, employer, start and end date); education (degree, school, dates); skills. Many ATS license a parsing engine (Textkernel, Daxtra and HireAbility are well-known ones), and others build their own. The parsed profile is often what a recruiter sees first, sometimes before the original file.
3. **Screening.** Application forms ask knockout questions (work authorization, years of experience, degree, location), and some ATS reject or tag candidates automatically on the answers. Recruiters then compare the answers with the resume.
4. **Search and ranking.** Recruiters search the candidate pool with keywords and boolean queries ("Python AND (Django OR FastAPI)"), and filter by title, location and years. Some ATS also rank applicants with a match score, increasingly AI-assisted. Matching ranges from literal strings to skill taxonomies with synonyms, so write for the literal case: the posting's exact spelling, at least once.
5. **Human review.** A recruiter skims the profile and the file, usually for well under a minute.

## What this means for the user

- Formatting alone rarely gets a resume auto-rejected. The real risks are a **wrong or empty profile** (no dates means 0 years of experience; a skills sidebar that isn't parsed means those skills never come up in searches) and **knockouts**.
- Keywords count for more inside dated experience bullets than in a skills list alone. Several parsers attach skills to positions to work out "years of experience with X".
- The job title matters: recruiters search and filter by title. If the user honestly holds or fits the posted title, it should appear in the headline or a position title.

## What breaks parsing (codes from `ats_parse.py`)

| Code | Problem | Fix |
|---|---|---|
| `no_text` | Scanned or image-only PDF: the ATS sees an empty resume | Export from the source document as a text PDF |
| `garbled`, `icon_glyphs`, `symbol_icons`, `font_unicode`, `font_not_embedded` | Fonts without a Unicode map, or icon fonts: text extracts as junk | Use standard fonts; replace icons with words ("Email:") or nothing |
| `ligatures` | "ﬁ"/"ﬂ" characters: "certified" doesn't match | In LaTeX, `\input{glyphtounicode}` + `\pdfgentounicode=1`; or another font |
| `multi_column`, `reading_order`, `dates_detached` | Sidebars and columns mix when read straight across | One column; dates on the title's line |
| `tables`, `text_boxes` | DOCX tables and text boxes are read out of order or skipped | Plain paragraphs; tabs for right-aligned dates |
| `contact_in_header`, `header_text`, `repeated_line` | Many parsers ignore headers and footers | Contact details in the body, at the top |
| `unrecognized_heading`, `nonstandard_heading`, `no_*_section`, `education_unsectioned` | Creative headings ("Where I've Been") aren't recognized, so the content lands in the wrong field | Summary, Experience, Education, Skills, Projects, Certifications |
| `section_swallows_role` | A sub-heading inside a role ("Client Projects") is read as a new section, so the roles listed after it are filed there and drop out of experience | Sub-headings that don't end in a section word ("Client Engagements") |
| `letter_spaced`, `merged_words` | "S K I L L S" or words run together match neither a heading nor a keyword | Normal letter spacing and real spaces |
| `hyphenated_breaks` | "statis-tics" split across lines fails a literal search | Turn hyphenation off |
| `no_dates`, `year_only_dates`, `mixed_date_formats`, `date_order`, `date_range_in_text` | Years of experience come out wrong or empty | "Mon YYYY – Mon YYYY" or "– Present", the same everywhere; no ranges inside sentences ("until Feb 2026") |
| `no_name`, `no_email`, `no_phone`, `*_not_at_top` | Blank contact fields in the profile | Name on the first line; email and phone right below |
| `encrypted`, `large_file`, `generic_filename`, `no_title_metadata`, `images` | Upload and display problems | Unencrypted, under 2 MB, `Firstname_Lastname_Role_Resume.pdf`, a title set |
| `skills_only` | A must-have appears only in the skills list | Show it in a dated bullet, if the user really used it |

Photos: common in some countries (parts of Europe and the Middle East), discouraged in others (US, UK, Canada). Either way an ATS reads no text from them.

## Myths to correct

- **"75% of resumes are rejected by ATS before a human sees them."** There is no reliable source for this figure.
- **"ATS can't read PDFs."** Modern ATS read text-based PDFs fine. PDF and DOCX both work when they contain real text. Follow the posting if it asks for one.
- **"Hide keywords in white text."** Hidden text appears in the extracted text and the parsed profile, which recruiters read. It looks like gaming the system.
- **"There is one ATS score."** Each product ranks differently, and many don't rank at all. A score is useful only to compare versions of the same resume against the same posting.

## How this skill scores

- **Parse score:** 100, minus 25 for each `FAIL` and 8 for each `WARN`, minimum 0. `INFO` costs nothing.
- **Keyword score:** must-haves weigh 3 and nice-to-haves weigh 1. Each term earns: exact spelling 1.0; an alternate spelling 0.75 (synonym-aware ATS match it, literal ones don't); a near match differing only in punctuation or spacing, e.g. "NodeJS" for "Node.js", 0.5; missing 0.
- **Overall:** 40% parse + 60% keywords. Knockouts are reported separately, because a failed knockout can end an application no matter the score.

This is this skill's own rubric, not any vendor's. Use it to compare versions of a resume and to rank fixes.
