#!/usr/bin/env python3
"""
Trawl :: make_probable.py
Author ~1000 high-probability passwords (breach-informed + human-habit based)
that are NOT already in trawl-base.txt, ordered most-probable first.
Output: probable-1k.txt  (consumed by generate_base.py and the master build).

Authorized auditing use only.
"""
from __future__ import annotations
import os, itertools

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "trawl-base.txt")
OUT = os.path.join(HERE, "probable-10k.txt")
TARGET = 10000

# --- Tier 1: specific real high-frequency passwords (verbatim, most probable)
# These recur at the top of virtually every public breach frequency analysis.
TIER1 = [
    "iloveyou1", "iloveyou2", "princess1", "babygirl", "babygirl1", "lovely",
    "trustno1", "whatever1", "letmein1", "letmein123", "changeme1", "welcome1",
    "welcome123", "password12", "password1234", "passw0rd1", "p@ssword1",
    "p@ssw0rd1", "qwerty1", "qwerty12", "qwerty1234", "1qaz2wsx3edc",
    "zaq12wsx", "qazwsxedc", "1q2w3e4r5t", "1q2w3e4r5t6y", "qwertyui",
    "asdfghjk", "asdf1234", "qwer1234", "zxcvbnm1", "zxcvbnm123", "1234qwer",
    "a1b2c3d4", "abcd1234", "abc12345", "123abc", "696969", "666666",
    "777777", "888888", "7777777", "111222", "123321", "112233", "121314",
    "11223344", "12341234", "147258369", "159357", "741852963", "963852741",
    "fuckyou1", "fuckyou2", "fuckoff1", "fuckme1", "bullshit1", "asshole1",
    "bitch1", "sexy123", "hotstuff", "blowme1", "pussy123", "dickhead1",
    "jesus1", "jesus123", "christ1", "godislove", "heaven1", "angel123",
    "faith1", "grace1", "blessed1", "amen123",
]

# --- Tier 2: common base tokens x common human suffixes -----------------------
# Names, pop culture, sports, cars, animals, food, places — the roots people
# actually build passwords from. Mutated below with realistic tails.
NAMES = [
    "aaron","adam","adrian","alex","alexis","alicia","amanda","amber","andrea",
    "andrew","angela","anthony","antonio","ashley","austin","barbara","ben",
    "bianca","brandon","brenda","brian","brittany","brooke","bryan","caleb",
    "cameron","carlos","carmen","carol","carolina","chad","charlie","chloe",
    "chris","christian","christina","cindy","claire","cody","connor","courtney",
    "crystal","daniel","danielle","david","dawn","deborah","denise","dennis",
    "derek","destiny","diana","diego","dominic","donna","dylan","edward",
    "elena","elijah","elizabeth","emily","emma","eric","erica","erin","ethan",
    "eva","evan","faith","felix","fernando","frank","gabriel","gabriela",
    "gavin","george","gina","grace","hannah","harry","heather","hector",
    "henry","holly","hunter","ian","isaac","isabel","isabella","ivan","jack",
    "jackson","jacob","jade","jaime","jake","james","jamie","jared","jasmine",
    "jason","javier","jay","jayden","jenna","jennifer","jeremy","jesse",
    "jessica","jesus","joanna","joe","joel","john","johnny","jonathan","jordan",
    "jorge","jose","joseph","joshua","juan","julia","julian","julie","justin",
    "kaitlyn","karen","katie","kayla","keith","kelly","kevin","kim","kimberly",
    "kyle","larry","laura","lauren","leah","leo","leslie","liam","lily","linda",
    "lisa","logan","lucas","lucy","luis","luke","madison","manuel","marco",
    "marcus","maria","mariah","mario","mark","marry","martha","martin","mary",
    "mason","matt","matthew","megan","melanie","melissa","mia","michael",
    "michelle","miguel","mike","molly","monica","morgan","nancy","natalie",
    "nathan","nelson","nicholas","nicole","noah","nora","oliver","olivia",
    "omar","oscar","pablo","paige","pamela","patricia","patrick","paul","paula",
    "pedro","peter","rachel","ramon","raul","raymond","rebecca","ricardo",
    "richard","riley","robert","roberto","robin","ronald","rosa","ruby","ryan",
    "sabrina","samantha","samuel","sandra","sara","sarah","scott","sean",
    "sebastian","sergio","seth","shannon","sharon","shawn","sofia","sophia",
    "stephanie","steve","steven","summer","susan","sydney","tammy","tanya",
    "taylor","teresa","thomas","tiffany","timothy","tina","tony","travis",
    "trevor","tyler","valeria","vanessa","veronica","victor","victoria",
    "vincent","walter","wayne","wendy","william","wyatt","xavier","zachary","zoe",
]
POPCULTURE = [
    "pokemon","pikachu","naruto","sasuke","goku","vegeta","zelda","mario",
    "sonic","minecraft","fortnite","roblox","starwars","yoda","vader","skywalker",
    "harrypotter","hogwarts","gryffindor","hermione","gandalf","frodo","batman",
    "superman","spiderman","ironman","hulk","thor","wolverine","deadpool",
    "joker","gotham","avengers","marvel","transformers","gundam","halo",
    "callofduty","warcraft","diablo","overwatch","metallica","nirvana","slipknot",
    "greenday","blink182","linkinpark","eminem","beyonce","rihanna","drake",
    "taylorswift","nickelback","acdc","ledzeppelin","pinkfloyd","queen","gorillaz",
    "disney","mickey","simba","elsa","frozen","shrek","gameofthrones","walkingdead",
    "breakingbad","stranger","friends","seinfeld","southpark","familyguy",
]
SPORTS = [
    "cowboys","steelers","packers","patriots","eagles","giants","raiders",
    "broncos","chiefs","49ers","seahawks","vikings","bears","dolphins","saints",
    "lakers","celtics","bulls","warriors","heat","knicks","spurs","rockets",
    "yankees","redsox","cubs","dodgers","braves","mets","liverpool","chelsea",
    "arsenal","manutd","mancity","barcelona","realmadrid","juventus","acmilan",
    "bayern","psg","tottenham","everton","football","baseball","basketball",
    "soccer","hockey","tennis","golf","boxing","wrestling","nascar","ufc",
    "messi","ronaldo","lebron","jordan23","kobe24","brady12","gretzky",
]
THINGS = [
    "ferrari","lamborghini","porsche","corvette","mustang","camaro","bugatti",
    "harley","ducati","yamaha","honda","toyota","nissan","subaru","mercedes",
    "whiskey","vodka","tequila","corona","budweiser","guinness","margarita",
    "pizza","tacos","burger","nachos","coffee","chocolate","cookies","cupcake",
    "dolphin","tiger","lion","panda","eagle","falcon","wolf","dragon","phoenix",
    "cobra","viper","scorpion","spider","monkey","panther","jaguar","mustang",
    "diamond","emerald","sapphire","ruby","crystal","silver","golden","platinum",
    "rainbow","thunder","lightning","storm","ocean","sunset","moonlight","star",
    "money","dollar","cash","rich","boss","king","queen","prince","legend",
]
ENDEAR = [
    "sweetie","honey","darling","cutie","angel","babe","baby","lover","sunshine",
    "sweetheart","boobear","babyboy","mylove","myboo","bestie","shorty",
]
PLACES = [
    "california","florida","texas","newyork","chicago","vegas","miami","boston",
    "atlanta","houston","dallas","seattle","london","paris","tokyo","mexico",
    "canada","brazil","jamaica","africa","chattanooga","tennessee","nashville",
]

# number / symbol tails
_NUM_SUF = ["", "1", "2", "3", "4", "5", "7", "8", "12", "13", "21", "22", "23",
            "69", "77", "88", "99", "00", "11", "101", "123", "321", "420",
            "007", "143", "666", "777", "1234", "12345", "123456", "111", "000"]
# birth-year tails (people append the year they were born) — high probability
_YEAR_SUF = [str(y) for y in range(1970, 2013)] + ["2019", "2020", "2021",
             "2022", "2023", "2024", "2025", "2026"]
# symbol tails (policy-driven)
_SYM_SUF = ["!", "!!", "1!", "123!", "@123", "#1", "$", ".", "*", "@1"]
SUFFIXES = _NUM_SUF + _YEAR_SUF + _SYM_SUF

CAP_SUFFIX = ["", "1", "12", "123", "!", "1!", "01", "2024", "2025", "2026",
              "99", "007", "123!"]  # for Capitalized forms

# light leet map for a realistic leet pass
_LEET = {"a": "@", "e": "3", "i": "1", "o": "0", "s": "$"}


def _leet(word: str) -> str:
    return "".join(_LEET.get(c, c) for c in word)


def load_base() -> set[str]:
    seen = set()
    if os.path.exists(BASE):
        with open(BASE, encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                seen.add(line.rstrip("\n"))
    return seen


def main() -> None:
    have = load_base()
    out: list[str] = []
    added: set[str] = set()

    def push(pw: str) -> None:
        if not pw or len(pw) > 63:
            return
        if pw in have or pw in added:
            return
        added.add(pw)
        out.append(pw)

    # Tier 1 verbatim first (most probable)
    for pw in TIER1:
        push(pw)

    # Tier 2: tokens x suffixes, interleaved by category so variety stays high
    buckets = [NAMES, POPCULTURE, SPORTS, THINGS, ENDEAR, PLACES]
    # lowercase + suffix
    for suf in SUFFIXES:
        for bucket in buckets:
            for tok in bucket:
                push(tok + suf)
                if len(out) >= TARGET:
                    break
            if len(out) >= TARGET:
                break
        if len(out) >= TARGET:
            break

    # If still short, add Capitalized forms (realistic policy-driven variants)
    if len(out) < TARGET:
        for suf in CAP_SUFFIX:
            for bucket in buckets:
                for tok in bucket:
                    push(tok.capitalize() + suf)
                    if len(out) >= TARGET:
                        break
                if len(out) >= TARGET:
                    break
            if len(out) >= TARGET:
                break

    # Still short? add realistic leet variants of the word tokens + light tails.
    if len(out) < TARGET:
        leet_tails = ["", "1", "123", "!", "2024", "2025"]
        for suf in leet_tails:
            for bucket in buckets:
                for tok in bucket:
                    lt = _leet(tok)
                    if lt != tok:
                        push(lt + suf)
                    if len(out) >= TARGET:
                        break
                if len(out) >= TARGET:
                    break
            if len(out) >= TARGET:
                break

    out = out[:TARGET]
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    print(f"[trawl] wrote {len(out)} probable passwords -> {OUT} "
          f"(all new vs trawl-base.txt)")


if __name__ == "__main__":
    main()
