#!/usr/bin/env bash
# Print the resume ledger directory, or explain how to create one.
# Order: $RESUME_LEDGER_DIR, then ledger_dir in the config file.
set -euo pipefail

config="${XDG_CONFIG_HOME:-$HOME/.config}/resume-ledger/config.yaml"

dir="${RESUME_LEDGER_DIR:-}"
if [[ -z "$dir" && -f "$config" ]]; then
  # drop a trailing "# comment", trailing spaces and quotes
  dir="$(sed -n 's/^[[:space:]]*ledger_dir:[[:space:]]*//p' "$config" | head -1 \
    | sed 's/[[:space:]]#.*$//; s/[[:space:]]*$//' | tr -d '"'"'")"
fi

if [[ -z "$dir" ]]; then
  echo "NO_LEDGER: set RESUME_LEDGER_DIR or run log-work init (config: $config)" >&2
  exit 2
fi

dir="${dir/#\~/$HOME}"
dir="${dir/#\$HOME/$HOME}"
if [[ ! -f "$dir/profile.md" ]]; then
  echo "NO_PROFILE: $dir has no profile.md; run log-work init" >&2
  echo "$dir"
  exit 3
fi
echo "$dir"
