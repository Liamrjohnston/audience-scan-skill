# Counts an audience scan: buyer share overall and per post, who showed up instead, and the best post. Standard library only.
import argparse
import csv
import json
import sys
from collections import Counter, OrderedDict

GROUPS = ["Match", "Close", "Not your buyer", "Can't tell"]
ALIASES = {
    "match": "Match",
    "close": "Close",
    "not your buyer": "Not your buyer",
    "not buyer": "Not your buyer",
    "can't tell": "Can't tell",
    "cant tell": "Can't tell",
    "can’t tell": "Can't tell",
}
SORTED_COLS = ["person", "post_id", "group", "label", "reason"]
POSTS_COLS = ["post_id", "link", "date", "caption"]


def fail(msg, code):
    print(msg, file=sys.stderr)
    sys.exit(code)


def pct(n, d):
    return round(100 * n / d) if d else 0


def read_csv(path, cols):
    try:
        f = open(path, newline="", encoding="utf-8-sig")
    except OSError:
        fail(f"Can't open {path}. Check the path.", 1)
    with f:
        reader = csv.DictReader(f)
        header = [h.strip() for h in (reader.fieldnames or [])]
        missing = [c for c in cols if c not in header]
        if missing:
            fail(f"{path} is missing the column(s): {', '.join(missing)}. Expected: {','.join(cols)}", 1)
        return [{k.strip(): (v or "").strip() for k, v in row.items() if k} for row in reader]


def post_label(p):
    words = p.get("caption", "").split()
    first = " ".join(words[:6]) + ("..." if len(words) > 6 else "")
    parts = [x for x in (p.get("date", ""), first) if x]
    return " ".join(parts) if parts else p["post_id"]


def tally(rows, posts, small):
    warnings = []
    norm = []
    for i, r in enumerate(rows, start=2):
        g = ALIASES.get(r["group"].lower())
        if not g:
            fail(f"Row {i}: unknown group '{r['group']}'. Use one of: {', '.join(GROUPS)}", 2)
        norm.append({"person": r["person"], "post_id": r["post_id"], "group": g, "label": r.get("label", "")})

    # Overall: each person once, using their first row.
    first = OrderedDict()
    for r in norm:
        if r["person"] not in first:
            first[r["person"]] = r
        elif first[r["person"]]["group"] != r["group"]:
            warnings.append("A person was sorted into different groups on different posts; their first group was used overall.")
    people = len(first)
    overall = {g: {"count": 0, "pct": 0} for g in GROUPS}
    for r in first.values():
        overall[r["group"]]["count"] += 1
    for g in GROUPS:
        overall[g]["pct"] = pct(overall[g]["count"], people)

    # Per post: each person once per post.
    meta = OrderedDict((p["post_id"], p) for p in posts)
    per = OrderedDict((pid, {}) for pid in meta)
    for r in norm:
        per.setdefault(r["post_id"], {}).setdefault(r["person"], r["group"])
    table = []
    for pid, who in per.items():
        n = len(who)
        c = Counter(who.values())
        m = meta.get(pid, {"post_id": pid})
        table.append({
            "post_id": pid,
            "post": post_label(m) if pid in meta else pid,
            "date": m.get("date", ""),
            "people": n,
            "match_pct": pct(c["Match"], n),
            "match_close_pct": pct(c["Match"] + c["Close"], n),
            "small_sample": n < small,
        })
    table.sort(key=lambda t: t["date"], reverse=True)
    table.sort(key=lambda t: t["match_pct"], reverse=True)

    not_buyer = [r for r in first.values() if r["group"] == "Not your buyer"]
    labels = Counter(r["label"] or "no label" for r in not_buyer)
    instead = [{"label": l, "count": n, "pct": pct(n, people)} for l, n in labels.most_common(3)]

    big = [t for t in table if not t["small_sample"]]
    best = big[0] if big else None
    return {
        "people": people,
        "overall": overall,
        "posts": table,
        "instead": instead,
        "best_post": best,
        "warnings": sorted(set(warnings)),
    }


def to_markdown(d, small):
    out = ["## Overall", f"Unique public people: {d['people']}", ""]
    for g in GROUPS:
        out.append(f"- {g}: {d['overall'][g]['count']} ({d['overall'][g]['pct']}%)")
    out += ["", "## Every post", "| Post | People | Match | Match + Close | Note |", "|---|---|---|---|---|"]
    for t in d["posts"]:
        note = "small sample" if t["small_sample"] else ""
        out.append(f"| {t['post']} | {t['people']} | {t['match_pct']}% | {t['match_close_pct']}% | {note} |")
    out += ["", "## Who's showing up instead"]
    if d["instead"]:
        out += [f"- {i['label']}: {i['count']} ({i['pct']}%)" for i in d["instead"]]
    else:
        out.append("- Nobody sorted as Not your buyer.")
    out += ["", "## Best post for buyers"]
    if d["best_post"]:
        b = d["best_post"]
        out.append(f"{b['post']}: {b['match_pct']}% Match ({b['people']} people)")
    else:
        out.append("No post has enough commenters to call a best post.")
    if d["warnings"]:
        out += ["", "## Warnings"] + [f"- {w}" for w in d["warnings"]]
    out.append(f"\nSmall sample means fewer than {small} public commenters.")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tally an audience scan from sorted.csv.")
    ap.add_argument("sorted_csv", help="sorted.csv with columns person,post_id,group,label,reason")
    ap.add_argument("--posts", help="posts.csv with columns post_id,link,date,caption")
    ap.add_argument("--small", type=int, default=15, help="posts with fewer public commenters are marked small sample (default 15)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of markdown")
    a = ap.parse_args(argv)
    rows = read_csv(a.sorted_csv, SORTED_COLS)
    posts = read_csv(a.posts, POSTS_COLS) if a.posts else []
    d = tally(rows, posts, a.small)
    print(json.dumps(d, indent=2) if a.json else to_markdown(d, a.small))


if __name__ == "__main__":
    main()
