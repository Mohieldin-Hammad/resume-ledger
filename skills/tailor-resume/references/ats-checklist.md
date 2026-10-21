# ATS checklist

Applicant tracking systems turn the PDF into plain text and then match keywords. A resume that looks fine can still parse badly. Check the `pdftotext` output from `build_check.sh`, not just the rendered page.

## Layout
- Use one column. No tables or text boxes around the content (the template's heading tabular is fine).
- No icons, images, or contact details in headers or footers.
- Use standard section names: Summary, Work Experience (or Experience), Technical Skills (or Skills), Education. Optional: Projects, Awards.
- Date format: "Mon YYYY – Mon YYYY" or "– Present", the same everywhere.

## Text that parses well
- In the text dump, every bullet reads in order, and the dates sit on the same line as the title.
- **No merged terms.** Labels need separators. "React Languages:" in the dump means two items ran together. Use `$|$` or a line break.
- Spell out an acronym once with its full form where common: "Large Language Models (LLMs)", "Retrieval-Augmented Generation (RAG)", "CI/CD".
- Include both spellings when job descriptions vary: "Django" as well as "Django REST Framework"; "ELK Stack" alongside "Elastic Stack".
- Hyphenation is off in the template, so keywords never split across lines. Keep it that way.
- Escape LaTeX special characters in the content: `& % $ # _ { } ~ ^ \`, e.g. `\&`, `\%`, `\$`, `\#`, `\_`, `\textasciitilde{}`.

## Content
- Use the job title from the job description in the headline or Summary only if the person honestly holds or fits it.
- Each bullet: 1–2 lines, starts with a verb, bold only on the result.
- Use the page limit from the profile (default 1). If the text overflows, cut the lowest-scoring bullet. Don't shrink the font below the template default or squeeze the margins further.
- The file name must not be "main.pdf" or "resume.pdf": send `Firstname_Lastname_<Role>_Resume.pdf`.
- The PDF title and author are set (`\hypersetup`). Some ATS and inboxes show the title instead of the file name.
- Spoken languages go on a "Spoken Languages" line, not "Languages", which an ATS may read as programming languages.
