#!/usr/bin/env bash
# =============================================================================
# Trawl :: build.sh  —  build a standalone trawl.iso
#
# Overlays Trawl's customizations (package list, baked-in wordlists + scripts,
# boot splash, chroot hook) onto Kali's OFFICIAL live-build-config, then runs
# the build. Produces a self-contained, bootable, isolated Kali-based ISO.
#
# RUN ON: a Kali or Debian host (or Kali in WSL) with:
#   - root (sudo)                      - live-build installed (apt install live-build)
#   - internet access to Kali mirrors  - ~25 GB free scratch space
#   - git, debootstrap
#
# Usage (from the repo's iso/ directory):
#   sudo ./build.sh
#
# Output: ./kali-live-build/images/*.iso  -> copied to ./trawl.iso
# Authorized auditing use only.
# =============================================================================
set -euo pipefail

ISO_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$ISO_DIR/.." && pwd)"
WORK="$ISO_DIR/kali-live-build"
VARIANT="${TRAWL_VARIANT:-default}"
LB_CONFIG_REPO="https://gitlab.com/kalilinux/build-scripts/live-build-config.git"

echo "[trawl] repo root : $REPO_ROOT"
echo "[trawl] work dir  : $WORK"
echo "[trawl] variant   : $VARIANT"

# 0) sanity
command -v lb >/dev/null 2>&1 || { echo "[trawl] ERROR: live-build not installed (apt install live-build)"; exit 1; }
[ "$(id -u)" -eq 0 ] || { echo "[trawl] ERROR: run as root (sudo ./build.sh)"; exit 1; }

# 1) fetch Kali's official live-build-config
if [ ! -d "$WORK/.git" ]; then
  echo "[trawl] cloning Kali live-build-config..."
  git clone --depth 1 "$LB_CONFIG_REPO" "$WORK"
fi

CFG="$WORK/kali-config"
COMMON="$CFG/common"
VAR="$CFG/variant-$VARIANT"
mkdir -p "$VAR/package-lists" "$COMMON/hooks/live" \
         "$COMMON/includes.chroot/usr/share/trawl/wordlists"

# 2) package list -> this variant
echo "[trawl] applying package list..."
cp "$ISO_DIR/overlay/package-lists/trawl.list.chroot" "$VAR/package-lists/"

# 3) chroot hook
echo "[trawl] applying chroot hook..."
cp "$ISO_DIR/overlay/hooks/live/9000-trawl.hook.chroot" "$COMMON/hooks/live/"
chmod +x "$COMMON/hooks/live/9000-trawl.hook.chroot"

# 4) bake in the wordlists + builder scripts (includes.chroot -> live FS)
echo "[trawl] baking in wordlists + scripts..."
DEST="$COMMON/includes.chroot/usr/share/trawl/wordlists"
cp "$REPO_ROOT/wordlists/trawl-base.txt"     "$DEST/"
cp "$REPO_ROOT/wordlists/probable-10k.txt"   "$DEST/"
cp "$REPO_ROOT/wordlists/generate_base.py"   "$DEST/"
cp "$REPO_ROOT/wordlists/make_probable.py"   "$DEST/"
cp "$REPO_ROOT/wordlists/make-master.sh"     "$DEST/"
cp "$REPO_ROOT/wordlists/merge.sh"           "$DEST/"
cp "$REPO_ROOT/wordlists/fetch-wordlists.sh" "$DEST/"
cp "$REPO_ROOT/wordlists/RECIPE.md"          "$DEST/"

# 5) boot splash (best-effort: drop into the bootloader themes if present)
echo "[trawl] applying boot splash..."
SPLASH="$REPO_ROOT/branding/trawl-splash.png"
if [ -f "$SPLASH" ]; then
  for d in "$COMMON/bootloaders/grub-pc" "$COMMON/bootloaders/isolinux"; do
    [ -d "$d" ] && cp "$SPLASH" "$d/splash.png" || true
  done
fi

# 5b) Seine — build its .deb from its own repo (source of truth) and drop it
#     into packages.chroot so live-build installs it + its wireless deps.
#     Installed ALONGSIDE airgeddon/wifite, not replacing them.
echo "[trawl] building Seine .deb from project635/seine..."
SEINE_SRC="$ISO_DIR/seine-src"
SEINE_REPO="${SEINE_REPO:-https://github.com/project635/seine}"
if [ ! -d "$SEINE_SRC/.git" ]; then
  git clone --depth 1 "$SEINE_REPO" "$SEINE_SRC"
else
  git -C "$SEINE_SRC" pull --ff-only || true
fi
( cd "$SEINE_SRC" && bash packaging/deb/build-deb.sh )
mkdir -p "$COMMON/packages.chroot"
cp "$SEINE_SRC"/packaging/deb/seine_*.deb "$COMMON/packages.chroot/"
echo "[trawl] Seine .deb staged into packages.chroot (installs alongside the rest)."

# 6) build
echo "[trawl] starting live-build (this takes a while)..."
cd "$WORK"
./build.sh --variant "$VARIANT" --verbose

# 7) collect
OUT="$(ls -1 "$WORK"/images/*.iso 2>/dev/null | head -1 || true)"
if [ -n "$OUT" ]; then
  cp "$OUT" "$ISO_DIR/trawl.iso"
  echo "[trawl] DONE -> $ISO_DIR/trawl.iso"
  sha256sum "$ISO_DIR/trawl.iso"
else
  echo "[trawl] build finished but no ISO found under $WORK/images/ — check the log above."
  exit 1
fi
