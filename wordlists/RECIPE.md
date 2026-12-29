# Trawl :: Wordlist & Cracking Recipe

Authorized auditing only — your own systems or engagements with written
authorization.

The power is **base words + rules at crack time**, not one giant file. Run the
curated base first (fast, high hit-rate), then the merged corpus, then rules.

---

## 1. Build the dictionaries

```bash
# Curated base (ships in repo; regenerate any time)
python3 generate_base.py                 # general use
python3 generate_base.py --min-len 8     # WPA/WPA2 (8-char minimum)

# Pull breach-scale corpora onto this machine, then merge base-first
./fetch-wordlists.sh                      # -> ./corpora
./merge.sh                                # -> trawl-merged.txt
```

## 2. Target-specific list (highest yield in a real engagement)

CeWL scrapes a target's own site for its jargon, names, and product terms —
these crack far more than any generic list.

```bash
cewl -d 2 -m 5 -w target-words.txt https://TARGET-YOU-ARE-AUTHORIZED-TO-TEST
# then mutate with rules (below), or:
hashcat --stdout target-words.txt -r /usr/share/hashcat/rules/best64.rule > target-mutated.txt
```

## 3. Rules — where the real gains are

Hashcat rule files live in `/usr/share/hashcat/rules/`. Order of aggression:

| Rule file | What it does | When |
|---|---|---|
| `best64.rule` | 64 highest-value transforms | first pass, always |
| `rockyou-30000.rule` | broad real-world mutations | second pass |
| `dive.rule` | very aggressive, large | overnight / GPU |
| `OneRuleToRuleThemAll` | community "one rule" (grab from NSAKEY repo) | strong all-rounder |

```bash
# Straight dictionary
hashcat -m <hash-mode> -a 0 hashes.txt trawl-merged.txt

# Dictionary + rules (the workhorse)
hashcat -m <hash-mode> -a 0 hashes.txt trawl-merged.txt -r /usr/share/hashcat/rules/best64.rule
```

Common `-m` modes: `0` MD5 · `100` SHA1 · `1000` NTLM · `1800` sha512crypt ·
`22000` WPA-PBKDF2/PMKID · `3200` bcrypt. (`hashcat --help | grep -i <type>`.)

## 4. Masks with crunch (known patterns)

When you know the policy (e.g. 8 chars, upper+lower+digit), brute the pattern
space instead of guessing words.

```bash
# crunch: generate exactly 8-char lower+digit
crunch 8 8 abcdefghijklmnopqrstuvwxyz0123456789 -o mask8.txt

# hashcat mask attack (no file needed): ?u upper ?l lower ?d digit ?s symbol
hashcat -m 1000 -a 3 hashes.txt '?u?l?l?l?l?d?d?d?d'
```

## 5. John the Ripper (the other workhorse)

Great for format auto-detect, CPU cracking, and odd hash types.

```bash
# Auto-detect + wordlist + mangling rules
john --wordlist=trawl-merged.txt --rules hashes.txt
john --show hashes.txt                    # reveal cracked

# Extract hashes from common targets with the *2john helpers:
zip2john secret.zip > zip.hash
ssh2john id_rsa  > ssh.hash
# (also: rar2john, pdf2john, keepass2john, etc. — all ship with John)
```

For WiFi, convert the capture then crack:
```bash
hcxpcapngtool -o hash.22000 capture.pcapng     # hcxtools
hashcat -m 22000 hash.22000 trawl-merged.txt -r /usr/share/hashcat/rules/best64.rule
aircrack-ng -w trawl-merged.txt capture.cap    # alternative
```

## 6. Rainbow tables — the unsalted-only shortcut

Rainbow tables are precomputed hash->plaintext lookups. **They only help
against UNSALTED hashes** (Windows LM/NTLM, unsalted MD5/SHA1). Any salted
modern hash defeats them — there, use sections 3–5 (GPU dictionary + rules).

| Tool | Use |
|---|---|
| **Ophcrack** (`apt install ophcrack`) | Windows LM/NTLM from a SAM; free XP/Vista/NTLM tables (all free since 2019) — download from the official ophcrack site, not random mirrors |
| **RainbowCrack** (`rtgen`/`rcrack`) | generate or use custom tables for MD5/SHA1/NTLM |
| **rainbowcrackalack** | free NTLM 8-/9-char tables (BitTorrent); GPU table gen |

```bash
# Ophcrack CLI against a dumped SAM, using free tables
ophcrack-cli -d /path/to/tables -t vista_free -f pwdump.txt

# RainbowCrack lookup of NTLM hashes
rcrack /path/to/ntlm_tables -l hashes.txt
```

Dump Windows hashes first (authorized hosts only): `samdump2`, `secretsdump.py`
(impacket), or Ophcrack's live/SAM loader.

---

### Quick decision guide
- **WiFi (WPA2)** → capture handshake/PMKID → `hashcat -m 22000` + merged list + rules
- **Salted Linux/web hash** → `hashcat`/`john` + merged list + rules (rainbow tables won't help)
- **Windows LM/NTLM, unsalted** → Ophcrack / RainbowCrack
- **Known password policy** → crunch / hashcat mask (`-a 3`)
- **Real engagement** → CeWL the target first, mutate with rules
