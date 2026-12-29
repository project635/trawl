#!/usr/bin/env python3
"""
Trawl :: curated base wordlist generator
=========================================
Builds `trawl-base.txt` — a high-probability, breach-informed starter
dictionary for authorized password auditing.

Design intent
-------------
Effectiveness in password cracking comes from LAYERING (base words) +
RULES (mutation at crack time), not from one giant flat file. This
generator produces the *base layer*: the highest-yield candidates that
appear over and over in public breach corpora, plus the human patterns
those corpora reveal (word+year, word+symbol, seasons, keyboard walks,
light leet). The breach-scale corpora (HIBP, SecLists, rockyou, Weakpass)
are pulled separately by fetch-wordlists.sh and merged by merge.sh.

The result is deliberately curated (tens of thousands of entries), not
multi-GB — it is meant to be run FIRST (fast, high hit-rate) before the
big lists, and to be expanded by hashcat rules (see RECIPE.md).

Authorized use only: your own systems or engagements with written
authorization.

Usage:
    python3 generate_base.py                 # -> trawl-base.txt
    python3 generate_base.py --min-len 8     # WPA/WPA2 (8-char minimum)
    python3 generate_base.py -o custom.txt
"""

from __future__ import annotations
import argparse
import itertools
import os

# --- Seed 1: the perennial top-of-breach passwords -------------------------
# These top virtually every public breach frequency analysis (RockYou,
# HIBP, annual "worst passwords" reports). They crack a surprising share
# of weak accounts on their own, so they lead the file.
TOP_COMMON = [
    "123456", "123456789", "12345678", "1234567890", "1234567", "12345",
    "password", "password1", "password123", "qwerty", "qwerty123",
    "abc123", "111111", "000000", "123123", "654321", "666666", "121212",
    "iloveyou", "admin", "welcome", "monkey", "dragon", "letmein",
    "football", "baseball", "superman", "batman", "trustno1", "sunshine",
    "princess", "master", "shadow", "michael", "jordan", "hunter",
    "qwertyuiop", "asdfghjkl", "zxcvbnm", "1q2w3e4r", "1qaz2wsx",
    "q1w2e3r4", "passw0rd", "p@ssw0rd", "whatever", "changeme",
    "login", "starwars", "hello", "freedom", "ninja", "mustang",
    "access", "flower", "secret", "summer", "winter", "spring",
]

# --- Seed 2: high-frequency base words -------------------------------------
# Common roots people build passwords from. Mutated below with the rule
# engine. Kept generic/non-targeted; for a specific engagement, add the
# target's own terms (or let CeWL scrape them) — see RECIPE.md.
BASE_WORDS = [
    "password", "welcome", "admin", "login", "root", "user", "guest",
    "love", "money", "secret", "master", "super", "ninja", "hunter",
    "dragon", "angel", "shadow", "sunshine", "flower", "freedom",
    "football", "baseball", "basketball", "soccer", "hockey", "tennis",
    "summer", "winter", "spring", "autumn", "january", "february",
    "march", "april", "june", "july", "august", "september", "october",
    "november", "december", "monday", "friday", "weekend",
    "computer", "internet", "website", "server", "network", "system",
    "company", "business", "office", "work", "home", "house", "family",
    "michael", "jennifer", "jessica", "ashley", "david", "daniel",
    "james", "robert", "john", "william", "chris", "matthew",
    "coffee", "chocolate", "cookie", "pizza", "whiskey", "beer",
    "guitar", "music", "gamer", "player", "cheese", "orange", "purple",
    "liverpool", "chelsea", "arsenal", "cowboys", "lakers", "yankees",
]

# --- Pattern fragments -----------------------------------------------------
YEARS = [str(y) for y in range(1980, 2028)]           # birth / join years
SHORT_YEARS = [f"{y%100:02d}" for y in range(1980, 2028)]
COMMON_NUMS = ["1", "2", "12", "123", "1234", "12345", "007",
               "11", "22", "69", "420", "321", "01", "2024", "2025",
               "2026", "2027"]
SUFFIX_SYMS = ["!", "!!", "@", "#", "$", ".", "*", "?", "1!", "123!",
               "@123", "#1", "$1"]
PREFIX_SYMS = ["!", "@", "#", "$"]

# Keyboard walks — row runs, diagonals, and common adjacency patterns.
KEYBOARD_WALKS = [
    "qwerty", "qwertyuiop", "asdfghjkl", "zxcvbnm", "qwertz", "azerty",
    "1q2w3e", "1q2w3e4r", "1q2w3e4r5t", "1qaz2wsx", "1qaz2wsx3edc",
    "zaq12wsx", "qazwsx", "qazwsxedc", "qweasd", "qweasdzxc",
    "123qwe", "qwe123", "asdf", "asdfasdf", "zxcvbn", "poiuy",
    "mnbvcxz", "0okm9ijn", "4rfv5tgb", "2wsx3edc",
]

# Light leet map — a SMALL set only (the heavy lifting is hashcat rules).
LEET = {"a": "@", "e": "3", "i": "1", "o": "0", "s": "$"}


def cap_variants(word: str) -> set[str]:
    """All-lower, Capitalized, UPPER, and aLtErNaTiNg? -> keep it cheap."""
    out = {word.lower(), word.capitalize(), word.upper()}
    return out


def leet_variants(word: str) -> set[str]:
    """One full-substitution leet form + the original. Kept minimal on
    purpose — exhaustive leet is a rule job, not a base-list job."""
    full = "".join(LEET.get(c, c) for c in word.lower())
    return {word, full} if full != word else {word}


def build(min_len: int) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []

    def add(pw: str) -> None:
        if len(pw) < min_len or len(pw) > 63:   # 63 = WPA2 passphrase max
            return
        if pw not in seen:
            seen.add(pw)
            out.append(pw)

    # 1) Perennials first (highest hit-rate).
    for pw in TOP_COMMON:
        add(pw)

    # 1b) Researched high-probability additions (probable-1k.txt) if present,
    #     placed right after the perennials so they're tried early.
    _probable = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "probable-10k.txt")
    if os.path.exists(_probable):
        with open(_probable, encoding="utf-8", errors="ignore") as _fh:
            for _line in _fh:
                add(_line.rstrip("\n"))

    # 2) Keyboard walks + their capitalized forms.
    for w in KEYBOARD_WALKS:
        for v in cap_variants(w):
            add(v)

    # 3) Base words x (case) x (light leet) x (number / year / symbol tails).
    tails = [""] + COMMON_NUMS + YEARS + SHORT_YEARS + SUFFIX_SYMS
    for word in BASE_WORDS:
        for cased in cap_variants(word):
            for leeted in leet_variants(cased):
                for tail in tails:
                    add(leeted + tail)
                # a few prefixed-symbol forms (less common, so fewer)
                for pre in PREFIX_SYMS:
                    add(pre + leeted)
                    add(pre + leeted + "1")

    # 4) Pure numeric strings people love (dates, repeats, runs).
    for y in YEARS:
        add(y)
        add(y + y[-2:])
    for n in range(0, 10):
        add(str(n) * 6)        # 000000 .. 999999
        add(str(n) * 8)
    for run_len in (4, 6, 8):
        add("".join(str(d % 10) for d in range(1, run_len + 1)))   # 1234...

    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate the Trawl curated base wordlist.")
    ap.add_argument("-o", "--output", default="trawl-base.txt",
                    help="output path (default: trawl-base.txt)")
    ap.add_argument("--min-len", type=int, default=1,
                    help="drop candidates shorter than this (use 8 for WPA/WPA2)")
    args = ap.parse_args()

    words = build(args.min_len)
    with open(args.output, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(words) + "\n")
    print(f"[trawl] wrote {len(words):,} unique candidates -> {args.output} "
          f"(min-len={args.min_len})")


if __name__ == "__main__":
    main()
