#!/usr/bin/env bash
# List the user's commits in a repo that are newer than the last logged hash.
#
# usage: new_commits.sh --authors "a@x.com,b@y.com" [--since <hash>] [--repo <path>] [--max 50]
#
# Output sections: HEAD, RANGE, TRUNCATED (only if more than --max commits), COMMITS
# (hash date subject), STAT (files changed, aggregated), TESTS (test files touched).
# Read-only: never modifies the repo.
set -euo pipefail

authors="" since="" repo="." max=50
while [[ $# -gt 0 ]]; do
  case "$1" in
    --authors) authors="$2"; shift 2 ;;
    --since) since="$2"; shift 2 ;;
    --repo) repo="$2"; shift 2 ;;
    --max) max="$2"; shift 2 ;;
    *) echo "unknown arg: $1" >&2; exit 1 ;;
  esac
done
[[ -n "$authors" ]] || { echo "--authors is required" >&2; exit 1; }

cd "$repo"
git rev-parse --git-dir >/dev/null 2>&1 || { echo "not a git repo: $repo" >&2; exit 1; }

# Match "<email>" literally and case-insensitively, so a@x.com never matches ba@x.com
author_args=(--fixed-strings --regexp-ignore-case)
IFS=',' read -ra list <<< "$authors"
for a in "${list[@]}"; do
  a="$(echo "$a" | xargs)"
  [[ -n "$a" ]] && author_args+=(--author="<$a>")
done
[[ ${#author_args[@]} -gt 2 ]] || { echo "--authors has no emails" >&2; exit 1; }

range="HEAD"
if [[ -n "$since" ]]; then
  if git cat-file -e "${since}^{commit}" 2>/dev/null && git merge-base --is-ancestor "$since" HEAD 2>/dev/null; then
    range="${since}..HEAD"
  else
    echo "WARNING: last_logged $since is not an ancestor of HEAD (rebased or other branch); showing the latest $max commits instead" >&2
  fi
fi

total=$(git rev-list --count "$range" "${author_args[@]}" --no-merges)

echo "HEAD: $(git rev-parse --short HEAD)"
echo "RANGE: $range"
if [[ "$total" -gt "$max" ]]; then
  echo "TRUNCATED: $total commits in range, showing the newest $max; rerun with --max $total before updating last_logged"
fi
echo "COMMITS:"
git log "$range" "${author_args[@]}" --no-merges -n "$max" --date=short --format='  %h %ad %s'

hashes=$(git log "$range" "${author_args[@]}" --no-merges -n "$max" --format='%H')
if [[ -z "$hashes" ]]; then
  echo "NONE: no new commits by these authors"
  exit 0
fi

echo "STAT:"
git log "$range" "${author_args[@]}" --no-merges -n "$max" --format= --numstat \
  | awk '{add[$3]+=$1; del[$3]+=$2} END {for (f in add) printf "  +%-6s -%-6s %s\n", add[f], del[f], f}' \
  | sort -t+ -k2 -rn | head -40

echo "TESTS:"
git log "$range" "${author_args[@]}" --no-merges -n "$max" --format= --name-only \
  | grep -Ei '(^|/)(tests?|__tests__|spec)/|(_test|\.test|\.spec|test_)[^/]*$' | sort -u | sed 's/^/  /' || echo "  (none)"
