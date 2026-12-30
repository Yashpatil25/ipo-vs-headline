"""Opens every source and checks that the numbers each row relies on are still there."""
import html, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from functools import lru_cache
from data import CLAIMS, IPO, OTHER, ROWS

@lru_cache(None)
def text(url):
    req = urllib.request.Request(urllib.parse.quote(url, safe=":/$,!%?=&"), headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/140 Safari/537.36"})
    for wait in (4, 10, 0):
        try:
            page = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
            break
        except (TimeoutError, urllib.error.HTTPError) as e:
            if not wait or getattr(e, "code", 429) != 429: raise
            time.sleep(wait)
    page = re.sub(r"(?is)<(script|style).*?</\1>", " ", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page))).replace("’", "'").lower()

def rupees(x):
    whole, cents = f"{x:.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    return ",".join(([head[:-2]] if head[:-2] else []) + [head[-2:]] * bool(head) + [tail]) + "." + cents

def check(job):
    name, (_, url, phrases) = job
    try:
        t = text(url)
        return name, url, [p for p in phrases if p.lower() not in t]
    except Exception as e:
        return name, url, [repr(e)]

def listing(r):
    d = date.fromisoformat(r[7])
    return "Chittorgarh", IPO.format(r[5], r[6]), [f"₹{rupees(r[9])} cr", f"₹{r[8]} per share", f"{d:%b} {d.day}, {d.year}"]

if __name__ == "__main__":
    assert rupees(139378.84) == "1,39,378.84" and rupees(4817.81) == "4,817.81" and rupees(59623.37) == "59,623.37"
    jobs = [(r[0], r[4]) for r in ROWS] + [(r[0] + " IPO", listing(r)) for r in ROWS] + [(c[0], c[i]) for c in CLAIMS for i in (3, 6)] + OTHER
    bad = [x for x in ThreadPoolExecutor(8).map(check, jobs) if x[2]]
    for name, url, missing in bad:
        print(name, url, missing, sep="\n  ")
    print(len(jobs) - len(bad), "of", len(jobs), "sources agree")
    sys.exit(bool(bad))
