# Trawl

**Personal pentesting / security USB toolkit — bootable + live, 64 GB.**
Ventoy multiboot · Kali Linux (everything) · airgeddon-centered wireless ·
curated breach-informed wordlists · full password-cracking kit.

---

> ### Authorized use only
> Trawl is for systems and networks **you own or are explicitly authorized to
> test** in writing. WiFi capture/cracking against a network you don't control
> is unauthorized access and illegal in most places. Practice on your **own
> access point** and your own hosts. This toolkit is built for auditing, not
> intrusion.

---

## 1. What Trawl is

A single 64 GB USB that boots a full penetration-testing environment and also
carries your wordlists, captures, and loot. It's designed to cover the common
pentester situations end-to-end: recon, scanning, traffic analysis, web-app
testing, exploitation, wireless auditing, and password/hash cracking.

It sits alongside the rest of the Ventoy toolkit family (Panacea, Fathom,
Dredge, PWRico) — same multiboot stick concept, security-focused payload.

## 2. Hardware you need first

**The one true gate is the WiFi adapter.** Monitor mode + packet injection are
hard requirements for the wireless half, and most built-in laptop cards don't
do injection reliably even when they claim monitor mode. Use an external USB
adapter with a known-good chipset. See **`docs/adapter-notes.md`** for specific
picks; the short version is an **Alfa AWUS036ACM (MediaTek MT7612U)** for
dual-band or an **Alfa AWUS036NHA (Atheros AR9271)** for the most beginner-proof
2.4 GHz injection.

Also: a USB 3.0 port (the stick does a lot of reading), and a host machine
whose BIOS/UEFI lets you pick a boot device.

## 3. Boot architecture — why Ventoy

You don't have to choose "bootable" vs "live." Ventoy lets you drop multiple
ISOs on one stick and pick at boot, with a persistence blob so your work
survives reboots.

### 64 GB sizing (important)

`kali-linux-everything` is **~34–36 GB installed**. That fits, but you must
plan the partitions — you can't just toss everything on casually:

| Slice | Size | Purpose |
|---|---|---|
| Ventoy + Kali Live ISO | ~5–6 GB | the bootable base |
| Persistence partition | ~40 GB | where `kali-linux-everything` installs + settles |
| exFAT data partition | ~15 GB | wordlists, captures, loot, reports, extra ISOs |

That leaves everything fitting with a little headroom. If you also want **Kali
Purple** (the defensive/blue-team metapackages — IDS, SIEM, DFIR), it's extra
weight on top of `everything`; on a 64 GB stick you'd trim the data partition
or skip Purple. My recommendation: ship `everything` now, add Purple later on a
larger stick if you find you want the blue-team side. I'll flag that as a
scope-vs-space tradeoff rather than forcing it onto 64 GB.

### Setup steps

1. **Install Ventoy to the stick.** Download Ventoy, run `Ventoy2Disk` (Windows)
   or `sh Ventoy2Disk.sh -i /dev/sdX` (Linux). *This reformats the whole USB —
   back up anything on it first.*
2. **Reserve space for persistence** during Ventoy install (Ventoy's
   `VTOYEFI`/reserve option, or leave unallocated space you'll format next).
3. **Copy the Kali Live ISO** onto the Ventoy partition (just drag it on).
4. **Create the persistence partition** and label it `persistence`, then add a
   `persistence.conf` containing `/ union` — Ventoy's docs cover the exact per-
   ISO persistence step. **Booting the USB requires a reboot of the host
   machine** — save your work before you reboot to test it.
5. **Boot the stick**, choose the Kali ISO → persistence entry in the Ventoy
   menu.
6. **Install the full toolset** into persistence:
   ```bash
   sudo apt update
   sudo apt install -y kali-linux-everything    # ~34–36 GB; slow, let it run
   ```

> **Driver note:** if your WiFi adapter needs a DKMS driver (some Realtek
> RTL8812AU/8814AU builds do), installing it **may require a reboot** before
> monitor mode works. Prefer an in-kernel chipset (MT7612U/mt76, AR9271) to
> avoid this entirely — see adapter notes.

## 4. Tool coverage

Everything below ships in `kali-linux-everything`. Beginner-friendly front-ends
called out where they exist.

| Area | Tools (beginner pick in **bold**) |
|---|---|
| Recon / scanning | **Zenmap** (nmap GUI), nmap, masscan, netdiscover, Amass, theHarvester |
| Traffic analysis | **Wireshark**, tcpdump, Bettercap (web UI) |
| Web app | **OWASP ZAP**, Burp Suite, sqlmap, Nikto, ffuf, Gobuster, wpscan |
| Exploitation | Metasploit Framework, **searchsploit** (Exploit-DB) |
| Wireless | **airgeddon**, **Seine** (project635's own, alongside), Wifite, aircrack-ng suite, Kismet, hcxdumptool/hcxtools, Reaver/Bully |
| Password / hash | **hashcat**, John the Ripper, Hydra, **Ophcrack** (rainbow/LM-NTLM), RainbowCrack |
| Wordlists | **SecLists**, trawl-base (this repo), CeWL, crunch |
| Post-exploitation | CrackMapExec, LinPEAS/WinPEAS, mimikatz, impacket |

## 5. Wireless walkthrough (airgeddon, against your own AP)

airgeddon is menu-driven — it wraps aircrack-ng/hcxtools/hashcat so you pick
numbers instead of memorizing flags. Full cracking detail is in
`wordlists/RECIPE.md`; the flow:

1. Plug in the adapter. Launch: `sudo airgeddon`
2. Let it run its **dependency check**, then **select your adapter**.
3. Choose **"Put interface in monitor mode"** (one menu item — it handles the
   `airmon-ng` steps and kills interfering processes).
4. **Explore targets** → scan. Your hidden SSID shows up here once a client
   associates; airgeddon surfaces it automatically.
5. Select **your own AP**, capture the **handshake** (or PMKID).
6. Hand the capture to the **offline dictionary attack** menu, point it at
   `wordlists/trawl-merged.txt` (+ a hashcat rule). That's the same attack as
   section 3 of the RECIPE.

> Reality check on "brute force": WPA2 keyspace is too large to brute directly.
> Real wireless auditing = capture the handshake, then dictionary + rules
> offline. So the wireless half and the wordlist half are the same job.

**Seine (alongside airgeddon).** Trawl also ships Seine — project635's own
guided WiFi auditor (one-key Auto-Pwn: scan, PMKID, handshake, WPS Pixie-Dust,
cracking handoff, Easy/Pro TUI). It sits next to airgeddon/wifite, not instead
of them. On the stick it's at `seine/seine_0.2.0_all.deb` — install in the live
session with `sudo apt install ./seine_0.2.0_all.deb && seine doctor`. The
standalone `trawl.iso` (see the `iso-build` branch) bakes Seine in from its repo
automatically. Seine's own source lives at `project635/seine`.

## 6. Password cracking

See **`wordlists/RECIPE.md`** for the full playbook. Quick map:

- **WiFi (WPA2)** → `hashcat -m 22000` + `trawl-merged.txt` + rules
- **Salted Linux/web hashes** → hashcat/John + merged list + rules (rainbow
  tables won't help here)
- **Windows LM/NTLM, unsalted** → Ophcrack / RainbowCrack
- **Known policy** → crunch / hashcat mask attack

## 7. Wordlists

- `wordlists/trawl-base.txt` — curated, breach-informed base (~45k high-yield
  candidates). Runs first: fast and high hit-rate.
- `wordlists/generate_base.py` — regenerate it (`--min-len 8` for WPA).
- `wordlists/fetch-wordlists.sh` — pull breach-scale corpora (SecLists,
  rockyou, HIBP, piotrcki, hibp-578m) onto your machine.
- `wordlists/merge.sh` — merge them **base-first, deduped** into
  `trawl-merged.txt`.
- `wordlists/RECIPE.md` — rules, masks, John, rainbow-table workflow.

## 8. Repo layout

```
trawl/
├─ README.(txt|md|pdf)          this guide
├─ wordlists/
│  ├─ generate_base.py          curated base generator (commented)
│  ├─ trawl-base.txt            generated base list (~45k)
│  ├─ fetch-wordlists.sh        pull breach-scale corpora (your machine)
│  ├─ merge.sh                  base-first deduped merge
│  └─ RECIPE.md                 cracking playbook
└─ docs/
   └─ adapter-notes.(txt|md|pdf)  WiFi adapter picks + flashing/driver notes
```

## 9. Practice safely

Stand up a spare/old router as a dedicated practice AP, or use your own home
AP. That keeps you inside authorized scope while you build muscle memory with
airgeddon, hashcat, and John. Keep captures and loot on the exFAT partition,
not in this repo.
