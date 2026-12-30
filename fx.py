"""Fetches the exchange rates used in build.py into fx.json."""
import json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from data import FX_URL, ROWS
full = lambda d: d + {4: "-07-01", 7: "-15", 10: ""}[len(d)]
def rate(d):
    req = urllib.request.Request(FX_URL.format(d), headers={"User-Agent": "Mozilla/5.0"})
    return d, json.load(urllib.request.urlopen(req, timeout=20))["rates"]["INR"]
if __name__ == "__main__":
    days = sorted({full(d) for r in ROWS for d in (r[2], r[7])})
    json.dump(dict(ThreadPoolExecutor(6).map(rate, days)), open("fx.json", "w"), indent=1)
