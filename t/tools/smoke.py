"""Crawl every screen in English and Danish at 412 px against the mock db (seeded account)."""
import sys, argparse
from mfkit import *

ap = argparse.ArgumentParser()
ap.add_argument("html")
ap.add_argument("--shots", help="save a full-page screenshot per state here")
ap.add_argument("--local", action="store_true", help="local mode (no db, empty data)")
a = ap.parse_args()

bad = 0
with sync_playwright() as pw:
    br = launch(pw)
    res = {}
    for lang in ("en", "da"):
        store = None if a.local else Store(seed_docs())
        ctx, page, errs = open_device(br, a.html, store, lang=lang)
        res[lang] = crawl(page, a.shots, tag=lang + "-")
        for name, ov, _ in res[lang]:
            if ov > 0:
                bad += 1; print("OVERFLOW %s %s: %d px" % (lang, name, ov))
        for e in errs:
            bad += 1; print("ERROR %s: %s" % (lang, e))
        print("%s: %d states crawled" % (lang, len(res[lang])))
        ctx.close()
    for name, same in compare_langs(res["en"], res["da"]):
        print("SAME IN EN+DA [%s]: %s" % (name, " | ".join(same[:25])))
    print("(exercise names, user-typed names and numbers are expected to be the same)")
    br.close()
print("OK" if not bad else "%d problem(s)" % bad)
sys.exit(1 if bad else 0)
