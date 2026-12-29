#!/usr/bin/env bash
# =============================================================================
# Trawl :: make-master.sh
# Builds ONE deduped master dictionary from the Trawl base list + every
# wordlist bundled in Kali live-everything. Run this INSIDE Kali (booted
# from the stick). Authorized auditing use only.
#
#   bash make-master.sh
#
# Output: trawl-master.txt, written next to this script on the stick.
# Dedupe is order-preserving (awk '!seen'), so the highest-value entries
# (your curated base, then rockyou) stay at the top.
# =============================================================================
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/trawl-master.txt"

emit() {
  # 1) curated base first (highest hit-rate)
  [ -f "$HERE/trawl-base.txt" ] && cat "$HERE/trawl-base.txt"
  # 2) rockyou (ships gzipped in Kali)
  if   [ -f /usr/share/wordlists/rockyou.txt ];    then cat  /usr/share/wordlists/rockyou.txt
  elif [ -f /usr/share/wordlists/rockyou.txt.gz ]; then zcat /usr/share/wordlists/rockyou.txt.gz
  fi
  # 3) SecLists heavy hitters (skip any that aren't present)
  for f in \
    /usr/share/seclists/Passwords/xato-net-10-million-passwords.txt \
    /usr/share/seclists/Passwords/Common-Credentials/10-million-password-list-top-1000000.txt \
    /usr/share/seclists/Passwords/Common-Credentials/best1050.txt \
    /usr/share/seclists/Passwords/darkweb2017-top10000.txt ; do
    [ -f "$f" ] && cat "$f"
  done
}

echo "[trawl] building master dictionary (base-first, dedupe)..."
echo "[trawl] note: dedupe holds the unique set in RAM (~2-3 GB for ~20M lines)."
emit | LC_ALL=C awk '!seen[$0]++' > "$OUT"
echo "[trawl] done -> $OUT"
echo "[trawl] $(wc -l < "$OUT") unique entries, $(du -h "$OUT" | cut -f1)"
echo "[trawl] use it:  hashcat -m <mode> -a 0 hashes.txt \"$OUT\" -r /usr/share/hashcat/rules/best64.rule"
