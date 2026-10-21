#!/usr/bin/env bash
# Compile a resume .tex and run ATS sanity checks.
#
# usage: build_check.sh <resume.tex> [page_limit=1]
#
# Prints PAGES, WARN lines, and the path to the extracted text (<name>.txt)
# that an ATS would see. Exit 0 = within page limit and no blocking warnings,
# 1 = compile failed, 4 = over the page limit, 5 = template placeholders left. Cleans LaTeX aux files.
set -uo pipefail

tex="${1:?usage: build_check.sh <resume.tex> [page_limit]}"
limit="${2:-1}"
dir="$(cd "$(dirname "$tex")" && pwd)"
base="$(basename "$tex" .tex)"

for bin in pdflatex pdfinfo pdftotext; do
  command -v "$bin" >/dev/null || { echo "MISSING: $bin (install TeX Live and poppler-utils)"; exit 1; }
done

cd "$dir"
if ! pdflatex -interaction=nonstopmode -halt-on-error "$base.tex" > "$base.build.log" 2>&1; then
  echo "COMPILE_FAILED: see $dir/$base.build.log"
  grep -m5 -A2 '^!' "$base.build.log"
  exit 1
fi

pages=$(pdfinfo "$base.pdf" | awk '/^Pages:/ {print $2}')
pages="${pages:-0}"
echo "PDF: $dir/$base.pdf"
echo "PAGES: $pages (limit $limit)"

pdftotext -layout "$base.pdf" "$base.txt"
echo "TEXT: $dir/$base.txt"

status=0
[[ "$pages" -gt "$limit" ]] && { echo "WARN over_page_limit: $pages > $limit"; status=4; }

overfull=$(grep -c '^Overfull \\hbox' "$base.build.log" || true)
[[ "$overfull" -gt 0 ]] && echo "WARN overfull_lines: $overfull (text running into the margin)"

info="$(pdfinfo "$base.pdf")"
# No grep -q here: exiting early would SIGPIPE cat and, with pipefail, hide the match
{ cat "$base.txt"; echo "$info"; } | grep -E '\?\?|BODY START|Your Name|you@example\.com|Accomplished \\?X' >/dev/null \
  && { echo "WARN leftover_placeholder: template text still present (page or PDF metadata)"; [[ $status -eq 0 ]] && status=5; }
grep -qE '^Title:[[:space:]]*$' <<< "$info" \
  && echo "INFO pdf_metadata: no PDF title; set \\hypersetup{pdftitle=..., pdfauthor=...}"

# Bullet continuation lines (indented past the "•" or "–" marker) that hold only 1-2 words
orphans=$(awk '
  /^[[:space:]]*(•|–)[[:space:]]/ { match($0, /[^[:space:]]/); marker = RSTART; next }
  NF == 0 { next }
  { match($0, /[^[:space:]]/) }
  marker && RSTART > marker { if (NF <= 2) c++; next }
  { marker = 0 }
  END { print c+0 }' "$base.txt")
[[ "$orphans" -gt 0 ]] && echo "INFO short_wraps: $orphans bullet(s) wrap for only 1-2 words; tighten them to save lines"

rm -f "$base.aux" "$base.out" "$base.log"
exit $status
