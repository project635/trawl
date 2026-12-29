# Trawl :: Standalone ISO (live-build)

Build a self-contained, bootable, isolated `trawl.iso` — a Kali-based live
image with the Trawl wordlists, cracking tooling, and boot splash **baked in**.
This is the alternative to the Ventoy + files layout: one reproducible artifact
that boots identically every time.

> Authorized auditing use only.

## What this produces

A live ISO (Kali under the hood) that already contains:
- the Trawl base wordlist (54,791 entries) + `probable-10k.txt`, at `/usr/share/trawl/wordlists/`
- `make-master.sh`, `generate_base.py`, `make_probable.py`, `merge.sh`, `fetch-wordlists.sh`
- the wireless + cracking loadout (airgeddon, wifite, aircrack-ng, hashcat, John, Ophcrack, hcxtools, reaver, SecLists, rockyou, …) — see `overlay/package-lists/trawl.list.chroot`
- the Trawl boot splash
- rockyou pre-decompressed, and a `~/trawl` shortcut, so `make-master.sh` runs with no setup

## Requirements (the build host)

Live-build needs root, chroot, and Kali's package mirrors, so it must run on a
**Kali or Debian host** (a Kali VM, a Kali WSL distro, or bare metal):

- `sudo apt install live-build git debootstrap`
- internet access to Kali mirrors (`http.kali.org`)
- ~25 GB free scratch space
- 30–90 min depending on the host and the package set

> It will **not** build in a network-restricted container (no access to Kali
> repos). Use a real Kali/Debian host.

## Build

```bash
cd iso
sudo ./build.sh
# -> ./trawl.iso  (+ printed SHA256)
```

Switch the package set with an env var:
```bash
sudo TRAWL_VARIANT=default ./build.sh     # focused loadout (default)
```
To go bigger, edit `overlay/package-lists/trawl.list.chroot` and swap
`kali-linux-default` for `kali-linux-large` (or `-everything`) — expect a much
larger ISO and longer build.

## Use the result

The finished `trawl.iso` is self-contained. You can:
- **drop it onto the existing Ventoy stick** next to the Kali live-everything ISO — Ventoy multiboots, so both appear in the menu; or
- flash it to its own dedicated USB (`dd`, Ventoy, or balenaEtcher).

Nothing here overwrites the current Ventoy setup — this is a separate artifact.

## How this fits the repo

This lives on the **`iso-build`** branch so the (heavier, build-time) config
stays out of `main` until it produces a clean ISO. The build reads the
wordlists from the repo root (`../wordlists/`) rather than duplicating them.
When a build boots clean, merge `iso-build` into `main`.

## Note on first build

Live-build overlays are path-sensitive to the current Kali `live-build-config`
layout. The overlay here follows the standard
`kali-config/variant-<name>/package-lists/` + `kali-config/common/` conventions;
the first real build is where any path specifics get shaken out. Run it verbose
(the script already passes `--verbose`) and the log will pinpoint anything that
needs a nudge.
