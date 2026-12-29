#!/usr/bin/env bash
# =============================================================================
# Trawl :: fetch-wordlists.sh
# Pulls the big public password corpora onto THIS machine. Run it once on your
# Kali box / persistence partition — not committed to the repo (these are
# multi-GB). Authorized auditing use only.
#
# Usage:  ./fetch-wordlists.sh [dest_dir]        (default: ./corpora)
# Needs:  git, curl, 7z (p7zip-full), xz, torrent client for HIBP ordered set
# =============================================================================
set -euo pipefail

DEST="${1:-./corpora}"
mkdir -p "$DEST"
cd "$DEST"
echo "[trawl] fetching into: $(pwd)"

# --- 1) SecLists -------------------------------------------------------------
# The de-facto standard collection (passwords, usernames, fuzzing, etc.).
# On Kali it may already be at /usr/share/seclists (apt install seclists).
if [ ! -d SecLists ]; then
  echo "[trawl] cloning SecLists (shallow)..."
  git clone --depth 1 https://github.com/danielmiessler/SecLists.git
else
  echo "[trawl] SecLists present, skipping."
fi

# --- 2) rockyou --------------------------------------------------------------
# The classic breach-derived list. Ships with Kali at
# /usr/share/wordlists/rockyou.txt.gz — decompress it rather than re-download.
if [ -f /usr/share/wordlists/rockyou.txt.gz ] && [ ! -f rockyou.txt ]; then
  echo "[trawl] extracting Kali's rockyou..."
  gunzip -c /usr/share/wordlists/rockyou.txt.gz > rockyou.txt
fi

# --- 3) piotrcki wordlist ----------------------------------------------------
# Large, well-curated real-password set (xz-compressed on releases).
if [ ! -f piotrcki-wordlist.txt ]; then
  echo "[trawl] fetching piotrcki-wordlist..."
  curl -fL -o piotrcki-wordlist.txt.xz \
    "https://github.com/piotrcki/wordlist/releases/latest/download/piotrcki-wordlist.txt.xz" \
    && xz -dk piotrcki-wordlist.txt.xz || echo "[trawl] piotrcki fetch failed (check release asset name)"
fi

# --- 4) HIBP cracking resources (denji/hibp-578m) ----------------------------
# Pre-filtered wordlists, rules and masks derived from cracking >500M HIBP
# passwords — excellent high-yield dictionaries that meet complexity rules.
if [ ! -d hibp-578m ]; then
  echo "[trawl] cloning denji/hibp-578m (wordlists + rules + masks)..."
  git clone --depth 1 https://github.com/denji/hibp-578m.git
fi

# --- 5) HIBP Pwned Passwords (optional, very large) --------------------------
# The full breach hash corpus ordered by prevalence. Two ways to get it:
#   (a) Official downloader (hashes, SHA-1 or NTLM; ~arrives sorted):
#         dotnet tool install --global haveibeenpwned-downloader
#         haveibeenpwned-downloader pwnedpasswords        # SHA-1
#         haveibeenpwned-downloader -n pwnedpasswords_ntlm # NTLM
#   (b) Ordered-by-count archive (~11 GB 7z) via torrent from the HIBP
#       Passwords page / Academic Torrents. These are HASHES, not plaintext —
#       useful for checking exposure and for NTLM rainbow/lookup workflows,
#       not as a plaintext dictionary.
echo "[trawl] HIBP Pwned Passwords is optional + large — see comments above to pull it."

echo "[trawl] done. Next: ./merge.sh  (builds trawl-merged.txt, base-first)"
