# Headline valuation against IPO value

27 Indian unicorns that listed in India from 2021 to 2026. For each one: the last private valuation reported in the press, the value at the IPO price, and a source for both.

Page: https://yashpatil25.github.io/ipo-vs-headline/ · Data: [docs/data.csv](docs/data.csv)

- `data.py` holds the numbers, the links, and the exact words each link must contain.
- `python fx.py` fetches exchange rates (European Central Bank, through frankfurter.app).
- `python build.py` checks every number quoted on the page, then builds it.
- `python check_sources.py` opens every source and looks for those words.

IPO values come from Chittorgarh and have not been checked against the offer documents on SEBI's site.
