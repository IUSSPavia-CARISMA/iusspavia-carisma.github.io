"""Translate editor files into a temporary Jekyll site without modifying the inputs."""
from collections import Counter
from datetime import datetime
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

SYSTEM = Path(__file__).resolve().parent
ROOT = SYSTEM.parent
CONTENT = ROOT / "content"


def read(path):
    try:
        _, header, body = path.read_text(encoding="utf-8-sig").split("---", 2)
        return yaml.safe_load(header), body.strip()
    except (ValueError, yaml.YAMLError) as exc:
        raise ValueError(f"Check the header in {path.name}: {exc}") from exc


def write(path, data, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    header = yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000)
    path.write_text(f"---\n{header}---\n\n{body}\n", encoding="utf8")


def entries(folder):
    for path in sorted((CONTENT / folder).glob("*.md")):
        data, body = read(path)
        if data.get("published") is False:
            continue
        if not data.get("name" if folder == "people" else "title"):
            raise ValueError(f"Missing name or title in {path.name}")
        yield path, data, body


def prepare(dest):
    shutil.copytree(SYSTEM / "site", dest, dirs_exist_ok=True)
    shutil.copytree(ROOT / "images", dest / "assets/img")
    shutil.copytree(CONTENT / "pdf", dest / "assets/pdf")
    countries = Counter()
    former = []
    heads = []
    for path, data, body in entries("people"):
        if data.get("former"):
            former.append(data["name"])
            continue
        if data.get("head"):
            heads.append(path.name)
            if len(heads) > 1:
                raise ValueError(f"Only one profile can have head: true. Check {heads}")
        data["slug"] = path.stem
        data["title"] = data["name"]
        country = (data.get("country") or "").strip()
        if country:
            if not all(c.isalpha() or c in " .-'’()" for c in country):
                raise ValueError(f"Check the country in {path.name}")
            countries[country] += 1
        if data.get("photo"):
            photo = Path(data["photo"]).name
            if not (ROOT / "images/people" / photo).is_file():
                raise ValueError(f"Missing images/people/{photo} in {path.name}")
            data["photo"] = "/assets/img/people/" + photo
        if data.get("orcid"):
            data["orcid"] = "https://orcid.org/" + data["orcid"].strip().rstrip("/").split("/")[-1]
        write(dest / "_people" / path.name, {k:v for k,v in data.items() if v}, body)

    for folder in ("news", "research"):
        for path, data, body in entries(folder):
            if folder == "research":
                data["project"] = True
            write(dest / ("_" + folder) / path.name, data, body)

    for path, data, body in entries("education"):
        try:
            month = datetime.strptime(data["month"], "%B %Y")
        except (KeyError, ValueError) as exc:
            raise ValueError(f"Use a month like March 2027 in {path.name}") from exc
        data.update(layout="syllabus", permalink=f"/education/syllabus/{path.stem}/",
                    course_order=month.strftime("%Y%m") + f"-{data.get('order', 99):04}-{path.stem}")
        write(dest / "education/syllabus" / path.name, data, body)

    events = []
    for path, data, body in entries("outreach"):
        cards = re.split(r"(?m)^- ", body) if body.startswith("- ") else [body]
        events.append(dict(title=data["title"], cards=[x.strip() for x in cards if x.strip()]))
    for key, values in (("events", events), ("countries", countries)):
        (dest / f"_data/{key}.json").write_text(json.dumps(values, ensure_ascii=False), encoding="utf8")

    for path in CONTENT.glob("*.md"):
        if path.stem == "location":
            continue
        data, body = read(path)
        name = "index" if path.stem == "homepage" else path.stem
        data["layout"] = name if (dest / "_layouts" / (name + ".html")).exists() else "page"
        data["permalink"] = "/" if name == "index" else f"/{name}/"
        if name == "index":
            for slide in data["slides"]:
                slide["image"] = "/assets/img/slider/" + slide["image"]
        if name == "about":
            data["location"] = (CONTENT / "location.md").read_text(encoding="utf8")
        if name == "people":
            data["former_members"] = sorted(set(data.get("former_members", []) + former))
        write(dest / (name + ".md"), data, body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--baseurl", default="")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix=".staging-", dir=ROOT) as folder:
        source = Path(folder)
        prepare(source)
        if args.refresh:
            subprocess.run([sys.executable, str(SYSTEM / "sync_publications.py")], cwd=source, check=True)
        subprocess.run(["bundle", "exec", "jekyll", "build", "--source", folder,
                        "--config", str(source / "_config.yml"), "--destination", str(ROOT / "_site"),
                        "--baseurl", args.baseurl], cwd=ROOT, check=True)
