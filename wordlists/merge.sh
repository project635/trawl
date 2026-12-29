#!/usr/bin/env bash
# =============================================================================
# Trawl :: merge.sh
# Builds one deduped attack dictionary, ordered base-first (highest hit-rate
# candidates lead, breach-scale corpora follow). Dedupe PRESERVES first-seen
# order so the curated/common entries stay at the top — unlike `sort -u`,
# which would scramble that priority.
#
# Usage:  ./merge.sh [corpora_dir] [output]
#         corpora_dir default: ./corpora      output default: trawl-merged.txt
# =============================================================================
set -euo pipefail

CORPORA="${1:-./corpora}"
OUT="${2:-trawl-merged.txt}"

# Priority order: curated base, then Kali rockyou, then the big curated sets.
# Add/remove paths here to taste; missing files are skipped silently.
SOURCES=(
  "trawl-base.txt"
  "$CORPORA/rockyou.txt"
  "$CORPORA/SecLists/Passwords/Leaked-Databases/rockyou.txt"
  "$CORPORA/hibp-578m/HIBPv7_100M-min-reqs.txt"
  "$CORPORA/piotrcki-wordlist.txt"
  "$CORPORA/SecLists/Passwords/xato-net-10-million-passwords.txt"
  "$CORPORA/SecLists/Passwords/Common-Credentials/10-million-password-list-top-1000000.txt"
)

present=()
for s in "${SOURCES[@]}"; do
  [ -f "$s" ] && present+=("$s") && echo "[trawl] + $s"
done

if [ "${#present[@]}" -eq 0 ]; then
  echo "[trawl] no source files found — run ./fetch-wordlists.sh first." >&2
  exit 1
fi

echo "[trawl] merging ${#present[@]} source(s), dedupe (first-seen order)..."
# awk '!seen[$0]++' = classic order-preserving unique.
LC_ALL=C cat "${present[@]}" | awk '!seen[$0]++' > "$OUT"

echo "[trawl] wrote $(wc -l < "$OUT") lines -> $OUT ($(du -h "$OUT" | cut -f1))"
echo "[trawl] feed it to hashcat/john with the rules in RECIPE.md"
