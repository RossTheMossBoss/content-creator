"""memory.py: what this skill has learned about the person using it.

Everything lives on this computer in ~/.content-creator (or $CONTENT_CREATOR_HOME), never inside the skill folder:
updating the skill keeps it, and sharing the skill never shares it.

    python -I memory.py brief [--brand B] [--style S]      read this at the start of EVERY job
    python -I memory.py set KEY VALUE                      a fact about the user (language, platforms, makes, level...)
    python -I memory.py job "TITLE" [--brand B] [--style S] [--file F] [--choices "music=lo-fi; hook=question"]
    python -I memory.py react JOB approved|changes|rejected ["THEIR WORDS"]
    python -I memory.py learn do|avoid "RULE" [--scope general|brand:B|style:S] [--quote "THEIR WORDS"]
                                              [--guess] [--job JOB] [--replaces ID]
    python -I memory.py confirm ID [--quote "..."] [--job JOB]     the same thing came up again
    python -I memory.py forget ID|JOB|KEY                  delete a rule, a job or a fact, and the words saved with it
    python -I memory.py brand NAME                         create a brand profile to fill in; prints its path
    python -I memory.py adapt styles NAME                  copy a style card to the user's memory, to change its numbers
    python -I memory.py cards                              every style, brand, reference and creator available
    python -I memory.py show                               everything remembered, for the user to read

A rule is CONFIRMED when the user said it, or when a guess came up in two different jobs. A guess (--guess) stays
TENTATIVE: try it, don't insist on it.
"""
import argparse, datetime, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "library")
HOME = os.path.abspath(os.path.expanduser(os.environ.get("CONTENT_CREATOR_HOME") or os.path.join("~", ".content-creator")))
STORE = os.path.join(HOME, "memory.json")
KINDS = ("styles", "brands", "references", "creators", "looks")


def slug(s):
    out = re.sub(r"[^\w]+", "-", s.lower()).strip("-_")[:60]
    if not out:
        sys.exit(f"not a usable name: {s!r}")
    return out


def card(kind, name):
    """Path of a card: the user's own version first, then the one that ships with the skill. None if neither exists."""
    for root in (HOME, LIB):
        for n in (name, slug(name)):
            p = os.path.join(root, kind, os.path.basename(n) + ".md")
            if os.path.exists(p):
                return p
    return None


def load():
    if not os.path.exists(STORE):
        return {"version": 1, "profile": {}, "rules": [], "jobs": [], "next_rule": 1, "next_job": 1}
    try:
        with open(STORE, encoding="utf-8") as f:
            return json.load(f)
    except ValueError as e:
        sys.exit(f"{STORE} is damaged ({e}). The version before the last change is in {STORE}.bak: nothing was overwritten.")


def save(m):
    os.makedirs(HOME, mode=0o700, exist_ok=True)                  # readable only by this user on Mac and Linux
    tmp = STORE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1)
    if os.path.exists(STORE):
        shutil.copyfile(STORE, STORE + ".bak")
    os.replace(tmp, STORE)


def flat(s):
    """One line only: a title or quote can't fake an extra rule in the brief."""
    return " ".join("".join(c if c.isprintable() else " " for c in s).split())[:500] if isinstance(s, str) else s


def today():
    return datetime.date.today().isoformat()


def get(items, id_, what):
    for x in items:
        if x["id"] == id_.upper():
            return x
    sys.exit(f"no {what} {id_}")


def confirmed(r):
    if any(e["said"] for e in r["evidence"]):
        return True
    return len({e["job"] for e in r["evidence"] if e["job"]}) >= 2


def norm_scope(s):
    if s == "general":
        return s
    kind, _, name = s.partition(":")
    if kind not in ("brand", "style") or not name:
        sys.exit("--scope must be general, brand:NAME or style:NAME")
    return f"{kind}:{slug(name)}"


def line(r):
    said = [e["quote"] for e in r["evidence"] if e.get("quote")]
    q = f'  ("{said[-1]}")' if said else ""
    return f"  {r['id']} {'DO   ' if r['kind'] == 'do' else 'AVOID'} {r['text']}{q}  [{r['scope']}, {r['evidence'][-1]['date']}]"


def brief(m, brand=None, style=None):
    out = []
    if m["profile"]:
        out.append("USER: " + "; ".join(f"{k} = {v}" for k, v in m["profile"].items()))
    else:
        out.append("NEW USER: nothing known yet. Follow 'First time' in SKILL.md.")
    scopes = ["general"] + ([f"style:{slug(style)}"] if style else []) + ([f"brand:{slug(brand)}"] if brand else [])
    rules = [r for r in m["rules"] if r["scope"] in scopes]
    rules.sort(key=lambda r: -scopes.index(r["scope"]))          # most specific first: it wins a conflict
    for title, pick in (("CONFIRMED RULES (follow them; the most specific scope wins):", True),
                        ("TENTATIVE (guesses: lean this way, and watch the reaction):", False)):
        sel = [r for r in rules if confirmed(r) == pick]
        if sel:
            out += [title] + [line(r) for r in sel]
    for kind, name in (("styles", style), ("brands", brand)):
        if name:
            out.append(f"{kind[:-1].upper()} CARD: " + (card(kind, name) or f"none called '{name}' yet"))
    jobs = m["jobs"]
    if jobs:
        out.append("LAST JOBS (don't repeat the same choices by habit):")
        for j in jobs[-6:]:
            out.append(f"  {j['id']} {j['date']} {j['title']} | {j.get('style') or '-'} | {j['verdict'] or 'no reaction yet'}"
                       + (f" | {j['choices']}" if j.get("choices") else ""))
        done = [j for j in jobs if j["verdict"]]
        if len(done) >= 4:
            h = len(done) // 2
            pct = lambda js: round(100 * sum(j["first"] == "approved" for j in js) / len(js))
            out.append(f"APPROVED FIRST TIME: {pct(done[:h])} % of the first {h} jobs, {pct(done[h:])} % of the last {len(done) - h}")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    def cmd(name, *pos, **opts):
        p = sp.add_parser(name)
        for x in pos:
            p.add_argument(x)
        for o in opts:
            p.add_argument("--" + o, **({"action": "store_true"} if opts[o] is True else {"default": opts[o]}))
        return p
    cmd("brief", brand=None, style=None)
    cmd("set", "key", "value")
    cmd("job", "title", brand=None, style=None, file=None, choices=None)
    p = cmd("react", "job")
    p.add_argument("verdict", choices=["approved", "changes", "rejected"]); p.add_argument("quote", nargs="?", default="")
    p = sp.add_parser("learn")
    p.add_argument("kind", choices=["do", "avoid"]); p.add_argument("text")
    p.add_argument("--scope", default="general"); p.add_argument("--quote", default=""); p.add_argument("--job")
    p.add_argument("--replaces"); p.add_argument("--guess", action="store_true")
    cmd("confirm", "id", quote="", job=None)
    cmd("forget", "id")
    cmd("brand", "name")
    p = sp.add_parser("adapt"); p.add_argument("kind", choices=KINDS); p.add_argument("name")
    cmd("cards"); cmd("show")
    a = ap.parse_args()
    for k in ("value", "title", "choices", "quote", "text"):
        if hasattr(a, k):
            setattr(a, k, flat(getattr(a, k)))
    m = load()

    if getattr(a, "job", None) and a.cmd in ("learn", "confirm"):
        a.job = get(m["jobs"], a.job, "job")["id"]

    if a.cmd == "brief":
        print(brief(m, a.brand, a.style))
    elif a.cmd == "set":
        m["profile"][slug(a.key)] = a.value; save(m); print("remembered")
    elif a.cmd == "job":
        j = {"id": f"J{m['next_job']}", "date": today(), "title": a.title, "brand": a.brand and slug(a.brand),
             "style": a.style and slug(a.style), "file": a.file and os.path.abspath(a.file), "choices": a.choices,
             "verdict": None, "first": None, "reactions": []}
        m["next_job"] += 1; m["jobs"].append(j); save(m); print(j["id"])
    elif a.cmd == "react":
        j = get(m["jobs"], a.job, "job")
        j["verdict"] = a.verdict; j["first"] = j["first"] or a.verdict
        j["reactions"].append({"date": today(), "verdict": a.verdict, "quote": a.quote}); save(m)
        print(f"{j['id']}: {a.verdict}. Now turn the reason into a rule with learn (or confirm ID if the rule exists).")
    elif a.cmd == "learn":
        scope = norm_scope(a.scope)
        same = [r for r in m["rules"] if r["scope"] == scope and r["text"].strip().lower() == a.text.strip().lower()]
        if same and same[0]["kind"] != a.kind and not a.replaces:
            sys.exit(f"{same[0]['id']} says the opposite. If the user changed their mind, add --replaces {same[0]['id']}")
        if a.replaces:
            old = get(m["rules"], a.replaces, "rule"); m["rules"].remove(old); same = []
        ev = {"date": today(), "said": not a.guess, "quote": a.quote, "job": a.job}
        if same:
            r = same[0]; r["evidence"].append(ev)
        else:
            r = {"id": f"R{m['next_rule']}", "kind": a.kind, "text": a.text, "scope": scope, "evidence": [ev]}
            m["next_rule"] += 1; m["rules"].append(r)
        save(m); print(line(r).strip(), "-", "confirmed" if confirmed(r) else "tentative")
    elif a.cmd == "confirm":
        r = get(m["rules"], a.id, "rule")
        r["evidence"].append({"date": today(), "said": bool(a.quote), "quote": a.quote, "job": a.job}); save(m)
        print(line(r).strip(), "-", "confirmed" if confirmed(r) else "still tentative")
    elif a.cmd == "forget":
        if slug(a.id) in m["profile"]:
            gone = f"{slug(a.id)} = {m['profile'].pop(slug(a.id))}"
        elif a.id.upper().startswith("J"):
            j = get(m["jobs"], a.id, "job"); m["jobs"].remove(j); gone = j["title"]
            for r in m["rules"]:                                  # the rule stays, without that job's words
                for e in r["evidence"]:
                    if e["job"] == j["id"]:
                        e["job"], e["quote"] = None, ""
        else:
            r = get(m["rules"], a.id, "rule"); m["rules"].remove(r); gone = r["text"]
            said = {e["quote"] for e in r["evidence"] if e.get("quote")}
            for j in m["jobs"]:                                   # their words go too, not only the rule
                for x in j["reactions"]:
                    if x["quote"] in said:
                        x["quote"] = ""
        save(m)
        if os.path.exists(STORE + ".bak"):
            os.remove(STORE + ".bak")                             # forgetting means no copy stays behind
        print("forgotten:", gone)
    elif a.cmd in ("brand", "adapt"):
        kind, name = ("brands", a.name) if a.cmd == "brand" else (a.kind, a.name)
        dst = os.path.join(HOME, kind, slug(name) + ".md")
        if not os.path.exists(dst):
            src = os.path.join(LIB, "brands", "_template.md") if a.cmd == "brand" else card(kind, name)
            if not src:
                sys.exit(f"no {kind} card called {name}")
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            s = open(src, encoding="utf-8").read()
            if a.cmd == "brand":
                s = s.replace("<kebab-name>", slug(name)).replace("<name>", name).replace("YYYY-MM-DD", today())
            else:                                                  # keep the card's links working from its new place
                d = os.path.dirname(src)
                s = re.sub(r"\]\((\.\.?/[^)\s]+)\)", lambda l: "](<" + os.path.abspath(os.path.join(d, l[1])).replace("\\", "/") + ">)", s)
            with open(dst, "w", encoding="utf-8") as f:
                f.write(s)
        print(dst)
    elif a.cmd == "cards":
        for kind in KINDS:
            names = {}
            for root, tag in ((LIB, ""), (HOME, " (yours)")):
                d = os.path.join(root, kind)
                for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                    if f.endswith(".md") and not f.startswith("_"):
                        names[f[:-3]] = tag
            print(f"{kind}: " + (", ".join(n + t for n, t in names.items()) or "none yet"))
        print("your cards live in", HOME)
    elif a.cmd == "show":
        print(f"Stored only on this computer, in {HOME}\n")
        print("ABOUT YOU\n" + ("\n".join(f"  {k}: {v}" for k, v in m["profile"].items()) or "  nothing yet"))
        print("\nRULES\n" + ("\n".join(line(r) + ("" if confirmed(r) else "  (a guess)") for r in m["rules"]) or "  none yet"))
        print("\nJOBS\n" + ("\n".join(f"  {j['id']} {j['date']} {j['title']}: {j['verdict'] or 'no reaction yet'}" for j in m["jobs"]) or "  none yet"))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # accents and emoji on a Windows console
    main()
