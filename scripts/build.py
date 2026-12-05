#!/usr/bin/env python3
"""Sync selected research deliverables, then build a portable static site."""
import argparse
import csv
import json
import re
import shutil
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

import markdown

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sync(source):
    frontier = source / "06-前沿研究"
    awards = source / "05-国奖调研"
    papers = read_json(frontier / "数据/文献登记.json")
    industry = read_json(frontier / "数据/产业来源登记.json")
    docs = {
        "research": frontier / "跨领域前沿研究与产业观察.md",
        "industry": frontier / "产业/产业技术与运营证据比较.md",
    }
    targets = {}
    for p in papers:
        if p["note"]:
            docs[p["id"].lower()] = frontier / "精读" / p["note"]
        paper_dir = frontier / "来源/论文" / p["id"]
        for original in paper_dir.rglob("*"):
            if original.is_file() and original.suffix.lower() in {".txt", ".xml", ".html", ".pdf"}:
                targets[original.resolve()] = p["url"]
        manifest = paper_dir / "manifest.json"
        if manifest.is_file():
            for result in read_json(manifest).get("results", []):
                origin = result.get("source", "")
                if result.get("file") and isinstance(origin, str) and origin.startswith("https://"):
                    targets[(paper_dir / "PDFs" / Path(result["file"]).name).resolve()] = origin
    for item in industry:
        for a in item["archives"]:
            targets[(frontier / a["path"]).resolve()] = item["url"]
    targets.update({path.resolve(): "#doc/" + key for key, path in docs.items()})
    targets[(frontier / "文献与来源总表.md").resolve()] = "#papers"
    targets[(frontier / "产业/产业技术与运营证据比较.md").resolve()] = "#industry"
    for key, path in docs.items():
        def rewrite(match):
            label, url = match.group(1), match.group(2)
            if urlsplit(url).scheme or url.startswith("#"):
                return match.group(0)
            target = (path.parent / unquote(url.split("#", 1)[0])).resolve()
            if target not in targets:
                raise ValueError(f"Unmapped research link in {path.name}: {url}")
            return f"[{label}]({targets[target]})"
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", rewrite, path.read_text(encoding="utf-8"))
        dest = CONTENT / "documents" / (key + ".md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    write_json(CONTENT / "papers.json", [
        {k: p[k] for k in ["id", "title", "year", "venue", "type", "doi", "url", "topic", "reading"]}
        | {"note": p["id"].lower() if p["note"] else ""} for p in papers
    ])
    write_json(CONTENT / "industry.json", [
        {k: item[k] for k in ["id", "title", "date", "evidence_type", "url", "reading"]}
        for item in industry
    ])
    CONTENT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(awards / "跨领域历年国家科技奖励清单-20261204.csv", CONTENT / "awards.csv")
    downloads = CONTENT / "downloads"
    downloads.mkdir(exist_ok=True)
    shutil.copyfile(awards / "跨领域历年国家科技奖励清单-20261204.xlsx", downloads / "awards.xlsx")


def build():
    config = read_json(ROOT / "site.config.json")
    papers = read_json(CONTENT / "papers.json")
    industry = read_json(CONTENT / "industry.json")
    with (CONTENT / "awards.csv").open(encoding="utf-8-sig", newline="") as f:
        awards = list(csv.DictReader(f))
    documents = {}
    for path in sorted((CONTENT / "documents").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = re.search(r"^# (.+)$", text, re.M)
        if not title:
            raise ValueError(f"Document needs a title: {path}")
        html = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
        html = re.sub(r'<a href="(https?://[^"]+)"', r'<a target="_blank" rel="noopener noreferrer" href="\1"', html)
        documents[path.stem] = {"title": title[1], "html": html}
    ids = [tab["id"] for tab in config["tabs"]]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate tab id")
    for tab in config["tabs"]:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", tab["id"]):
            raise ValueError(f"Invalid tab id: {tab['id']}")
        if tab["kind"] not in {"overview", "awards", "article", "papers", "industry"}:
            raise ValueError(f"Unknown tab kind: {tab['kind']}")
        if tab["kind"] == "article" and tab["document"] not in documents:
            raise ValueError(f"Missing document for tab {tab['id']}")
    for p in papers:
        if p["note"] and p["note"] not in documents:
            raise ValueError(f"Missing paper note: {p['id']}")
    for doc in documents.values():
        for route in re.findall(r'href="#doc/([^"#?]+)', doc["html"]):
            if route not in documents:
                raise ValueError(f"Broken document route: {route}")
    out = ROOT / "public"
    if out.is_symlink():
        raise ValueError("Output directory cannot be a symlink")
    if out.exists():
        shutil.rmtree(out)
    (out / "assets").mkdir(parents=True)
    shutil.copyfile(ROOT / "index.html", out / "index.html")
    for name in ["style.css", "app.js"]:
        shutil.copyfile(ROOT / "assets" / name, out / "assets" / name)
    shutil.copytree(CONTENT / "downloads", out / "downloads")
    shutil.copyfile(CONTENT / "awards.csv", out / "downloads/awards.csv")
    payload = {"config": config, "awards": awards, "papers": papers, "industry": industry, "documents": documents}
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    (out / "assets/data.js").write_text("window.RESEARCH_DATA=" + data + ";\n", encoding="utf-8")
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    print(json.dumps({"awards": len(awards), "papers": len(papers), "notes": sum(bool(p["note"]) for p in papers), "industry": len(industry), "themes": dict(Counter(r["主题组（分析）"] for r in awards)), "output": str(out)}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sync", action="store_true", help="Refresh curated snapshots from the research directory")
    parser.add_argument("--source", type=Path, default=ROOT.parent)
    args = parser.parse_args()
    if args.sync:
        sync(args.source.resolve())
    build()
