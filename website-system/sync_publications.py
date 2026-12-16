"""Build Jekyll publication data from public member ORCIDs. Run from the site root."""
from datetime import date
import html
import json
from pathlib import Path
import re
import time
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen

import yaml

OUTPUT = Path("_data/member_articles.json")
START = f"{date.today().year - 2}-01-01"


def members():
    ids = {}
    for path in sorted(Path("_people").glob("[!_]*.md")):
        profile = yaml.safe_load(path.read_text(encoding="utf-8-sig").split("---", 2)[1])
        if profile.get("published") is False:
            continue
        oid = (profile.get("orcid") or "").strip().rstrip("/").split("/")[-1].upper()
        if not oid:
            print("No ORCID:", path.stem)
            continue
        if not re.fullmatch(r"(?:\d{4}-){3}\d{3}[\dX]", oid):
            raise ValueError(f"Bad ORCID in {path}")
        total = 0
        for digit in oid.replace("-", "")[:-1]:
            total = (total + int(digit)) * 2
        if oid[-1] != "0123456789X"[(12 - total % 11) % 11] or oid in ids:
            raise ValueError(f"Invalid or duplicate ORCID in {path}")
        ids[oid] = profile["slug"]
    return ids


def fetch(oid):
    offset = 0
    while True:
        params = dict(filter=f"orcid:{oid},type:journal-article,from-pub-date:{START},until-pub-date:{date.today()}",
                      rows=100, offset=offset, select="DOI,title,author,container-title,published,type")
        url = "https://api.crossref.org/works?" + urlencode(params)
        for attempt in range(3):
            try:
                time.sleep(1 + attempt * 5)
                req = Request(url, headers={"User-Agent": "CARISMA/1.0 (https://iusspavia-carisma.github.io/)"})
                with urlopen(req, timeout=30) as response:
                    page = json.load(response)["message"]
                break
            except (OSError, ValueError):
                if attempt == 2:
                    raise
        yield from page["items"]
        offset += len(page["items"])
        if offset >= page["total-results"]:
            break
        if not page["items"]:
            raise RuntimeError("Incomplete Crossref response")


def clean(value):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", "", value)).split())


def article(item, ids):
    doi = item.get("DOI", "").strip().lower()
    if item.get("type") != "journal-article" or not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        return
    authors, slugs = [], []
    for person in item.get("author", []):
        oid = person.get("ORCID", "").rstrip("/").split("/")[-1].upper()
        if oid in ids:
            slugs.append(ids[oid])
        name = clean(person.get("name") or (person.get("given", "") + " " + person.get("family", "")))
        if name:
            authors.append(name)
    title = clean((item.get("title") or [""])[0])
    if not slugs or not title or not authors:
        return
    parts = item["published"]["date-parts"][0]
    published = date(*(parts + [1, 1])[:3]).isoformat()
    if not START <= published <= date.today().isoformat():
        return
    return dict(key=doi, doi="https://doi.org/" + quote(doi, safe="/:;()"), title=title,
                journal=clean((item.get("container-title") or [""])[0]),
                authors=", ".join(authors[:8]) + (", et al." if len(authors)>8 else ""),
                members=sorted(set(slugs)), year=parts[0], published=published)


def main():
    ids = members()
    records = {}
    for oid, slug in ids.items():
        found = set()
        for item in fetch(oid):
            row = article(item, ids)
            if row and slug in row["members"]:
                records[row["key"]] = row
                found.add(row["key"])
        print(slug, len(found), flush=True)
    if ids and not records:
        raise RuntimeError("Empty feed. Keeping previous snapshot.")
    # Keep the original citations that lacked a matching author identifier.
    for row in json.loads(Path(__file__).with_name("original_articles.json").read_text(encoding="utf8")):
        if START <= row["published"] <= date.today().isoformat():
            records.setdefault(row["key"], row)
    rows = sorted(records.values(), key=lambda r: (r["published"],r["key"]), reverse=True)
    print(len(rows), "unique articles since", START)
    OUTPUT.parent.mkdir(exist_ok=True)
    temp = OUTPUT.with_suffix(".tmp")
    temp.write_text(json.dumps(rows, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    temp.replace(OUTPUT)


if __name__ == "__main__":
    main()
