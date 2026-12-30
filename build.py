"""Builds docs/index.html from data.py and fx.json. Every number quoted in the text is checked here first."""
import json
from datetime import date
from html import escape as e
from statistics import median
from check_sources import rupees
from data import CHECKED, CLAIMS, IPO, ROWS
from fx import full

fx = json.load(open("fx.json"))
day = date.fromisoformat
usd = lambda r: r[9] / fx[r[7]] / 100                                  # IPO value, $ billion
gap = lambda r: (usd(r) / r[1] - 1) * 100
gap_inr = lambda r: (r[9] / (r[1] * 100 * fx[full(r[2])]) - 1) * 100   # private price turned into rupees at the time
year = lambda r: int(r[7][:4])
age = lambda r: (day(r[7]) - day(full(r[2]))).days
mid = lambda f, rows: round(median(map(f, rows)))
GROUPS = [("2021 to 2023", (2021, 2022, 2023)), ("2024", (2024,)), ("2025", (2025,)), ("2026", (2026,))]
groups = [(t, sorted((r for r in ROWS if year(r) in ys), key=gap)) for t, ys in GROUPS]
below = lambda rows: sum(gap(r) < 0 for r in rows)
fresh, old = [r for r in ROWS if age(r) < 365], [r for r in ROWS if age(r) >= 365]

# Claims made in template.html
assert len(ROWS) == 27 == len({r[0] for r in ROWS}) and all(full(r[2]) < r[7] <= CHECKED and r[1] >= 1 for r in ROWS)
assert below(ROWS) == 18 and mid(gap, ROWS) == -18
assert [(below(g), len(g)) for _, g in groups] == [(0, 6), (6, 6), (4, 7), (8, 8)]
assert mid(gap, groups[3][1]) == -36
assert (len(fresh), mid(gap, fresh), len(old), mid(gap, old)) == (11, 0, 16, -30)
assert (round(sum(r[1] for r in ROWS)), round(sum(map(usd, ROWS)))) == (106, 107)
assert sum(gap_inr(r) < 0 for r in ROWS) == 15 and mid(gap_inr, ROWS) == -17
assert 5.9 < usd(ROWS[1]) / ROWS[1][1] < 6 and ROWS[1][0] == "Nykaa"

LOW, HIGH, CUT = -100, 235, 160
pos = lambda v: (v - LOW) / (HIGH - LOW) * 100
sign = lambda v: f"{'+' if round(v) > 0 else '−' if round(v) < 0 else ''}{abs(round(v))}%"
def bar(r):
    g = gap(r); end = min(g, CUT)
    a, b = sorted((0, end))
    cls = "dn" if g < 0 else "up off" if g > CUT else "up"
    tip = f"{r[0]}: ${r[1]:g} billion private, ${usd(r):.2f} billion at IPO"
    return f'<div class="row" title="{e(tip)}"><span>{e(r[0])}</span><div class="track"><b class="{cls}" style="left:{pos(a):.1f}%;width:{pos(b) - pos(a):.1f}%"></b><em style="left:{pos(max(end, 0)):.1f}%">{sign(g)}</em></div></div>'
head = lambda t, g: f'<p class="gh"><b>Listed in {t}:</b> {below(g) or "none"} of {len(g)} below, the middle one at {sign(median(map(gap, g)))}</p>'
axis = '<div class="row axis"><span></span><div class="track">' + "".join(f'<u{" class=\"far\"" if v in (-50, 50, 150) else ""} style="left:{pos(v):.1f}%">{sign(v) if v else "Same"}</u>' for v in (-100, -50, 0, 50, 100, 150)) + "</div></div>"
chart = f'<div style="--zero:{pos(0):.2f}%">' + "".join(head(t, g) + "".join(map(bar, g)) for t, g in groups) + axis + "</div>"

link = lambda s: f'<a href="{e(s[1])}">{e(s[0])}</a>'
when = lambda d: d if len(d) == 4 else f"{day(full(d)):%b %Y}"
def tr(r):
    note = f"<small>{e(r[10])}</small>" if r[10] else ""
    d = day(r[7])
    return (f'<tr><th scope="row">{e(r[0])}{note}</th><td data-h="Last private price"><b>${r[1]:g} billion</b><small>{r[3]}, {when(r[2])}, {link(r[4])}</small></td>'
            f'<td data-h="Value at IPO price"><b>${usd(r):.2f} billion</b><small>{cr(r[9])}, {d.day} {d:%b %Y}, {link(("Chittorgarh", IPO.format(r[5], r[6])))}</small></td><td class="num" data-h="Gap"><b>{sign(gap(r))}</b></td></tr>')
cr = lambda v: f"₹{rupees(round(v))[:-3]} crore"
def claim(c):
    return (f'<tr><th scope="row">{e(c[0])}<small>{e(c[7])}</small></th><td data-h="What was said"><b>{cr(c[2])}</b><small>{e(c[1])}, {link(c[3])}</small></td>'
            f'<td data-h="What the accounts show"><b>{cr(c[5])}</b><small>{e(c[4])}, {link(c[6])}</small></td></tr>')
page = open("template.html", encoding="utf-8").read()
for key, value in (("{{CHART}}", chart), ("{{CLAIMS}}", "\n".join(map(claim, CLAIMS))), ("{{ROWS}}", "\n".join(tr(r) for r in sorted(ROWS, key=lambda r: r[7])))):
    assert page.count(key) == 1
    page = page.replace(key, value)
open("docs/index.html", "w", encoding="utf-8", newline="\n").write(page)
with open("docs/data.csv", "w", encoding="utf-8", newline="\n") as f:
    f.write("company,private_usd_bn,private_date,deal,private_source,listed,ipo_inr_crore,inr_per_usd,ipo_usd_bn,gap_pct,ipo_source\n")
    for r in ROWS:
        f.write(f"{r[0]},{r[1]},{r[2]},{r[3]},{r[4][1]},{r[7]},{r[9]},{fx[r[7]]},{usd(r):.3f},{gap(r):.1f},{IPO.format(r[5], r[6])}\n")
print("ok", [(t, below(g), len(g), mid(gap, g)) for t, g in groups])
