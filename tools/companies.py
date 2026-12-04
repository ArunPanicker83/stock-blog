#!/usr/bin/env python3
"""Helper for assets/companies.json (facts behind the company info bubbles).

  python3 tools/companies.py check            validate the file (run before every push)
  python3 tools/companies.py has "Name" ...    say whether each name is already known (by any alias)
  python3 tools/companies.py add '<json>'     add one entry, e.g.
      '{"n":"Kenvue","a":["Kenvue"],"w":"...","p":"...","hq":"Summit, New Jersey, USA","x":"NYSE: KVUE","wk":"Kenvue","mc":37.1}'

Entry fields: id ("x:<slug>" for companies not in the stock list; "<market>:<ticker>" plus "k" for listed
stocks we track), n name, a aliases (exact spellings used in stories; avoid plain English words),
w what they do (one plain sentence), p products (short, comma-separated), hq "City, Country",
mc market value in US$ billions (only if verified) with mcd its date "YYYY-MM-DD",
x where it is listed (or "Private company (not listed)"), wk English Wikipedia page title.
Missing fields are looked up live on Wikipedia/Wikidata when a reader taps, so a short entry is fine.
"""
import json, os, re, sys

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "companies.json")
BAD_ALIASES = {"Next", "Advance", "Liberty", "Summit", "Continental", "Merck", "Rational", "Target", "Visa", "Strategy Inc"}


def load():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(d):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))


def check(d):
    errs, ids, alias = [], set(), {}
    for e in d.get("c", []):
        i = e.get("id")
        if not i or i in ids:
            errs.append(f"missing or duplicate id: {i}")
        ids.add(i)
        if not e.get("n"):
            errs.append(f"{i}: no name")
        for a in e.get("a") or [e.get("n")]:
            if a in alias and alias[a] != i:
                errs.append(f"alias '{a}' used by {alias[a]} and {i}")
            if a in BAD_ALIASES:
                errs.append(f"{i}: alias '{a}' is too common a word")
            alias[a] = i
        if "mc" in e and not isinstance(e["mc"], (int, float)):
            errs.append(f"{i}: mc must be a number (US$ billions)")
        if re.search(r"claude|\bAI assistant made by\b", json.dumps(e), re.I):
            errs.append(f"{i}: mentions Claude")
    return errs


def main():
    if len(sys.argv) < 2:
        print(__doc__); return 1
    d = load(); cmd = sys.argv[1]
    if cmd == "check":
        errs = check(d)
        print("\n".join(errs) if errs else f"companies.json OK: {len(d['c'])} companies")
        return 1 if errs else 0
    if cmd == "has":
        known = {a.lower(): e["id"] for e in d["c"] for a in (e.get("a") or [e["n"]])}
        for n in sys.argv[2:]:
            print(f"{n}: {known.get(n.lower(), 'NEW')}")
        return 0
    if cmd == "add":
        e = json.loads(sys.argv[2])
        e.setdefault("id", "x:" + re.sub(r"[^a-z0-9]+", "-", e["n"].lower()).strip("-"))
        e.setdefault("a", [e["n"]])
        d["c"] = [x for x in d["c"] if x["id"] != e["id"]] + [e]
        errs = check(d)
        if errs:
            print("\n".join(errs)); return 1
        save(d); print("added", e["id"]); return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main())
