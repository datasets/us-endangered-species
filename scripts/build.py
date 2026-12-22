"""Build US Endangered Species Act listings from the US Fish and Wildlife Service ECOS species report.

Queries the ECOS pull-report export (no key) for every species entity with its ESA status, listing
date, species group and whether it is a US (domestic) or foreign species, and writes:
  data/species.csv            listed (Endangered, Threatened) and delisted (Recovery, Extinction) entities
  data/listings-by-year.csv   currently listed entities by year of their listing date, US and foreign

Standard library only. Run: python3 scripts/build.py
"""
import csv
import io
import sys
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
URL = "https://ecos.fws.gov/ecp/pullreports/catalog/species/report/species/export?" + urllib.parse.urlencode({
    "format": "csv", "distinct": "true", "columns": "/species@cn,sn,status,listing_date,desc,gn,country",
    "sort": "/species@sn asc"})
KEEP = {"Endangered": "endangered", "Threatened": "threatened", "Recovery": "delisted-recovered", "Extinction": "delisted-extinct"}


def fetch():
    """The whole report. Since December 2026 the export returns at most 500 rows a request, so page with
    `offset` until a page comes back empty; a repeated row means the server ignored the offset or reordered."""
    raw, seen = [], set()
    while True:
        req = urllib.request.Request(f"{URL}&offset={len(raw)}", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=300) as r:
            page = list(csv.DictReader(io.StringIO(r.read().decode("utf-8-sig"))))
        if not page:
            return raw
        for row in page:
            key = tuple(row.values())
            if key in seen:
                sys.exit(f"repeated row at offset {len(raw)}: {key[:3]}; paging is not working")
            seen.add(key)
        raw += page


def main():
    raw = fetch()
    need = {"Common Name", "Scientific Name", "Scientific Name_url", "ESA Listing Status", "ESA Listing Date", "Entity Description", "Species Group", "Foreign or Domestic"}
    if len(raw) < 9000 or not need <= set(raw[0]):
        sys.exit(f"unexpected response: {len(raw)} rows, columns {list(raw[0]) if raw else None}")
    rows = []
    for r in raw:
        st = r["ESA Listing Status"].strip()
        if st not in KEEP:
            continue
        d = r["ESA Listing Date"].strip()
        iso = f"{d[6:10]}-{d[0:2]}-{d[3:5]}" if len(d) == 10 else ""
        rows.append([r["Common Name"].strip(), r["Scientific Name"].strip(), KEEP[st], iso, r["Entity Description"].strip(),
                     r["Species Group"].strip(), r["Foreign or Domestic"].strip().lower(), r["Scientific Name_url"].strip()])
    rows.sort(key=lambda x: (x[3] or "9999", x[1], x[4]))
    listed = [x for x in rows if x[2] in ("endangered", "threatened")]
    if len(listed) < 2000:
        sys.exit(f"only {len(listed)} listed entities")
    with open(ROOT / "data" / "species.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["common_name", "scientific_name", "status", "listing_date", "entity", "species_group", "range", "ecos_url"])
        w.writerows(rows)
    c = Counter((x[3][:4], x[6]) for x in listed if x[3])
    years = sorted({y for y, _ in c})
    with open(ROOT / "data" / "listings-by-year.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["year", "us_species", "foreign_species", "total"])
        for y in range(int(years[0]), int(years[-1]) + 1):
            # "both domestic and foreign" entities occur in the US, so they count as US species
            us, fo = c[(str(y), "domestic")] + c[(str(y), "both domestic and foreign")], c[(str(y), "foreign")]
            w.writerow([y, us, fo, us + fo])
    print(f"{len(rows)} entities ({len(listed)} listed), listing years {years[0]}-{years[-1]}")


if __name__ == "__main__":
    main()
