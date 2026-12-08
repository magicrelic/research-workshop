#!/usr/bin/env python3
"""Sync selected research deliverables, then build a portable static site."""
import argparse
import csv
from datetime import date
import hashlib
import json
import re
import shutil
from collections import Counter
from html import escape, unescape
from pathlib import Path
from urllib.parse import unquote, urlsplit

import markdown

from site_data import build_site_data, compact
from technology import build_technology

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"


AWARD_PUBLIC_COLUMNS = ['序号', '奖种', '评审组参考名（2023）', '最新编号检索归类（分析）', '奖励年度', '等级', '原始获奖编号', '正式项目名称', '领域分类', '完整主要完成人（顺序）', '完整单位名单', '单位口径', '技术创新点（来源归纳）', '应用及科学影响（公开披露）', '技术应用资料发布主体', '技术应用资料日期', '技术应用资料类型', '历史名称说明', '正式目录', '技术应用来源']


def read_awards(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [{key: row[key] for key in AWARD_PUBLIC_COLUMNS} for row in csv.DictReader(f)]


def sync_awards(source):
    rows = read_awards(source)
    with (CONTENT / "awards.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=AWARD_PUBLIC_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def catalog_records(items):
    for item in items:
        yield item
        yield from catalog_records(item.get("members", []))


def plain(html):
    return unescape(re.sub(r"<[^>]+>", "", html)).strip()


def sections(html, level):
    headings = list(re.finditer(rf"<h([1-{level}])>(.*?)</h\1>", html, re.S))
    return [
        {"title": plain(h[2]), "html": html[h.end():headings[i + 1].start() if i + 1 < len(headings) else len(html)].strip()}
        for i, h in enumerate(headings) if int(h[1]) == level
    ]


PROCESS_COPY = re.compile(
    r"资料(?:截至|更新)|公开资料截至|阅读范围[：:]|期刊题录核对|正式年份核对|"
    r"未取得正文|尚未取得全文|当前取得|当前阅读范围|当前登记|待精读|后续重点追踪|本次整理|本次引用|"
    r"资料尚未收录|逐项列示|非全名单|完整批次表|单体资料收录|存档底本|所存公开稿|"
    r"\[存档\]|>\s*存档\s*</a>|(?:^|\n)更新[：:]\s*\d{4}", re.M
)


def validate_public_copy(name, text):
    match = PROCESS_COPY.search(text)
    if match:
        raise ValueError(f"Public copy contains an internal note in {name}: {match[0]}")


def public_catalogs(catalogs):
    for items in catalogs.values():
        for item in catalog_records(items):
            for field in ["note", "unit_basis", "responsibility_note", "year_basis", "old_ids", "download"]:
                item.pop(field, None)
            for evidence in item["evidence"]:
                for field in ["archive", "sha256"]:
                    evidence.pop(field, None)
    return catalogs


def research_graph(graph, sources):
    labels = {column["id"]: column["label"] for column in graph["columns"]}
    if list(labels) != ["direction", "bottleneck", "question"]:
        raise ValueError("Research graph needs three ordered peer columns")
    nodes = {node["id"]: node for node in graph["nodes"]}
    if len(nodes) != len(graph["nodes"]):
        raise ValueError("Duplicate research node")
    used_sources = set()
    for node in nodes.values():
        if node["column"] not in labels or not node["title"] or not node["sections"] or not node["sources"]:
            raise ValueError(f"Incomplete research node: {node['id']}")
        if not set(node["sources"]).issubset(sources):
            raise ValueError(f"Unknown frontier source: {node['id']}")
        if node["column"] == "question" and node["status"] != "待验证":
            raise ValueError(f"Research question needs its evidence status: {node['id']}")
        used_sources.update(node["sources"])
        node["type"] = labels[node["column"]]
        node["html"] = "".join(
            f"<section class='detail-section'><h3>{escape(section['title'])}</h3><p>{escape(section['text'])}</p></section>"
            for section in node["sections"]
        )
    pairs = set()
    connected = set()
    for edge in graph["edges"]:
        start, end = edge["from"], edge["to"]
        if start not in nodes or end not in nodes:
            raise ValueError("Research relation has a missing endpoint")
        if (nodes[start]["column"], nodes[end]["column"]) not in {("direction", "bottleneck"), ("bottleneck", "question")}:
            raise ValueError(f"Invalid research relation: {start} / {end}")
        if (start, end) in pairs or not edge["reason"] or not edge["sources"] or not set(edge["sources"]).issubset(sources):
            raise ValueError(f"Incomplete or duplicate research relation: {start} / {end}")
        pairs.add((start, end))
        connected.update([start, end])
    if connected != set(nodes):
        raise ValueError("Research graph must connect every node")
    return graph


def source_items(items, html):
    parts = sections(html, 3)
    groups = sections(html, 2)
    result = []
    for item in items:
        matched = [s for s in parts if item["url"] in unescape(s["html"])]
        if len(matched) != 1:
            raise ValueError(f"Source needs one matching report section: {item['id']}")
        part = matched[0]
        content = part["html"]
        related = [r for r in items if r["url"] in unescape(content)]
        if len(related) > 1:
            content = "\n".join(p for p in re.findall(r"<p>.*?</p>", content, re.S) if item["url"] in unescape(p))
        group = next(g["title"] for g in groups if item["url"] in unescape(g["html"]))
        summary = item["summary"] if "summary" in item else plain(re.search(r"<p>(.*?)</p>", content, re.S)[1])
        result.append(item | {"category": group, "summary": summary, "html": content})
    return result


def industry_items(records, html):
    fields = ["id", "title", "date", "url", "domains", "region", "locations", "organization", "operators", "stage", "summary",
              "application_scope", "application_period", "benefits_summary"]
    parts = sections(html, 3)
    by_title = {part["title"]: part["html"] for part in parts}
    if len(by_title) != len(parts):
        raise ValueError("Duplicate industry report heading")
    result = []
    for item in records:
        if item["title"] not in by_title:
            raise ValueError(f"Missing industry report section: {item['id']}")
        content = by_title[item["title"]]
        if item["url"] not in unescape(content):
            raise ValueError(f"Industry section lacks its primary source: {item['id']}")
        result.append({key: item[key] for key in fields} | {"category": item["domains"][0], "html": content})
    return result


def progress_items(records, domains):
    if len({item["id"] for item in records}) != len(records):
        raise ValueError("Duplicate frontier progress")
    for item in records:
        if not all(item.get(key) for key in ["title", "summary", "date", "domains", "organizations", "sections", "references"]):
            raise ValueError(f"Incomplete frontier progress: {item['id']}")
        if not set(item["domains"]).issubset(domains) or len(item["domains"]) != len(set(item["domains"])):
            raise ValueError(f"Invalid frontier direction: {item['id']}")
        if not isinstance(item["organizations"], list) or len(item["organizations"]) != len(set(item["organizations"])) or any(not isinstance(name, str) or not name.strip() for name in item["organizations"]):
            raise ValueError(f"Invalid frontier organizations: {item['id']}")
        if not re.fullmatch(r"20[0-9]{2}(?:-[0-9]{2}(?:-[0-9]{2})?)?", item["date"]):
            raise ValueError(f"Invalid frontier date: {item['id']}")
        date.fromisoformat((item["date"] + "-01-01")[:10])
        references = item["references"]
        if len({ref["url"] for ref in references}) != len(references) or any(not ref.get("title") or not ref.get("id") or not ref.get("year") or urlsplit(ref["url"]).scheme != "https" for ref in references):
            raise ValueError(f"Invalid frontier references: {item['id']}")
        item["html"] = "<section><h3>突破进展</h3><p>" + escape(item["summary"]) + "</p></section>"
        for section in item["sections"]:
            item["html"] += "<section><h3>" + escape(section["title"]) + "</h3><p>" + escape(section["text"]) + "</p></section>"
        item["html"] += "<section><h3>参考文献与来源</h3><ol>"
        for ref in references:
            item["html"] += '<li><a href="' + escape(ref["url"], quote=True) + '" target="_blank" rel="noopener noreferrer">' + escape(ref["title"]) + '</a>，' + escape(ref["venue"]) + '，' + str(ref["year"]) + '。'
            if ref.get("pdf"):
                if urlsplit(ref["pdf"]).scheme != "https":
                    raise ValueError(f"Invalid frontier PDF: {item['id']}")
                item["html"] += ' <a href="' + escape(ref["pdf"], quote=True) + '" target="_blank" rel="noopener noreferrer">' + escape(ref["pdf_label"]) + '</a>。'
            item["html"] += '</li>'
        item["html"] += "</ol></section>"
        validate_public_copy(item["id"], item["title"] + item["html"])
    return records


def application_region_tree(rows, items):
    locations = {value for item in items for value in item["locations"]}
    if len({row["value"] for row in rows}) != len(rows) or {row["value"] for row in rows} != locations:
        raise ValueError("Application region paths must cover each location once")
    roots = []
    for row in rows:
        if not isinstance(row["path"], list) or not 1 <= len(row["path"]) <= 2 or any(not isinstance(label, str) or not label.strip() or "/" in label for label in row["path"]):
            raise ValueError(f"Invalid application region path: {row['value']}")
        children = roots
        path = []
        for label in row["path"]:
            path.append(label)
            node = next((node for node in children if node["label"] == label), None)
            if node is None:
                node = {"id": "/".join(path), "label": label, "values": [], "children": []}
                children.append(node)
            children = node["children"]
        node["values"].append(row["value"])
    return roots


def render_markdown(text):
    html = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    return re.sub(r'<a href="(https?://[^"]+)"', r'<a target="_blank" rel="noopener noreferrer" href="\1"', html)


def rewrite_links(path, targets):
    def rewrite(match):
        label, url = match.group(1), match.group(2)
        if urlsplit(url).scheme or url.startswith("#"):
            return match.group(0)
        target = (path.parent / unquote(url.split("#", 1)[0])).resolve()
        if target not in targets:
            raise ValueError(f"Unmapped research link in {path.name}: {url}")
        return f"[{label}]({targets[target]})" if targets[target] else label
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", rewrite, path.read_text(encoding="utf-8"))


def sync(source):
    frontier = source / "前沿研究"
    applications = source / "产业与工程应用"
    awards = source / "国奖调研"
    papers = read_json(frontier / "数据/文献登记.json")
    write_json(CONTENT / "progress.json", read_json(frontier / "数据/前沿进展登记.json"))
    write_json(CONTENT / "research.json", read_json(frontier / "数据/前沿问题图谱.json"))
    application_papers = read_json(applications / "数据/文献登记.json")
    source_sets = {
        "breakthroughs": read_json(frontier / "数据/企业技术突破登记.json"),
        "applications": read_json(applications / "数据/应用来源登记.json"),
    }
    docs = {}
    reports = {
        "breakthroughs": frontier / "企业技术突破/企业技术突破比较.md",
        "applications": applications / "应用与运营资料.md",
    }
    strategy = source / "部委战略方向"
    strategy_data = read_json(strategy / "数据/在线条目.json")
    strategy_data["carriers"] = read_json(strategy / "数据/科研载体业务方向.json")
    projects = read_json(strategy / "数据/国家科研项目清单.json")
    strategy_data["programmes"] = read_json(strategy / "数据/重点专项指南与通知.json") + [
        item for item in projects if item.get("category") == "项目"
        and item.get("programme") == "国家重点研发计划"
        and re.fullmatch(r"20\d{2}YF[A-Z]\d{5,6}00", item.get("code", ""))
        and not item.get("parent_code") and not item.get("task_structure")]
    strategy_data["engineering"] = read_json(strategy / "数据/工程示范官方条目.json")
    write_json(CONTENT / "strategy.json", strategy_data)
    targets = {}
    for path in [*sorted((strategy / "资料包").glob("*.zip")), *sorted(strategy.glob("*.csv"))]:
        targets[path.resolve()] = None
    for p, owner in [(p, frontier) for p in papers] + [(p, applications) for p in application_papers]:
        if p["note"]:
            docs[p["id"].lower()] = owner / "精读" / p["note"]
        paper_dir = owner / "来源/论文" / p["id"]
        for original in paper_dir.rglob("*"):
            if original.is_file() and original.suffix.lower() in {".txt", ".xml", ".html", ".pdf"}:
                targets[original.resolve()] = p["url"]
        manifest = paper_dir / "manifest.json"
        if manifest.is_file():
            for result in read_json(manifest).get("results", []):
                origin = result.get("source", "")
                if result.get("file") and isinstance(origin, str) and origin.startswith("https://"):
                    targets[(paper_dir / "PDFs" / Path(result["file"]).name).resolve()] = origin
    for dataset, owner in [("breakthroughs", frontier), ("applications", applications)]:
        for item in source_sets[dataset]:
            for archive in item["archives"]:
                targets[(owner / archive["path"]).resolve()] = item["url"]
    targets.update({path.resolve(): "#doc/" + key for key, path in docs.items()})
    targets.update({path.resolve(): "#" + key for key, path in reports.items()})
    targets[(frontier / "README.md").resolve()] = "#progress"
    targets[(applications / "README.md").resolve()] = "#applications"
    targets[(frontier / "文献与来源总表.md").resolve()] = "#progress"
    targets[(frontier / "前沿问题.md").resolve()] = "#research"
    targets[(frontier / "跨领域前沿研究综述.md").resolve()] = "#research"
    for key, path in docs.items():
        text = rewrite_links(path, targets)
        dest = CONTENT / "documents" / (key + ".md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    write_json(CONTENT / "papers.json", [
        {k: p[k] for k in ["id", "title", "year", "venue", "type", "doi", "url", "topic", "reading"]}
        | {"note": p["id"].lower() if p["note"] else ""} for p in papers
    ])
    for dataset, items in source_sets.items():
        html = render_markdown(rewrite_links(reports[dataset], targets))
        if dataset == "applications":
            records = industry_items(items, html)
        else:
            fields = ["id", "title", "date", "evidence_type", "url", "reading"]
            records = source_items([{key: item[key] for key in fields} for item in items], html)
        write_json(CONTENT / (dataset + ".json"), records)
    CONTENT.mkdir(parents=True, exist_ok=True)
    sync_awards(awards / "三大奖专题项目详表-20261205.csv")
    shutil.copyfile(awards / "数据/两级领域分类-20261205.json", CONTENT / "award-fields.json")
    shutil.copyfile(applications / "数据/应用地区分类.json", CONTENT / "application-regions.json")


def build():
    config = read_json(ROOT / "site.config.json")
    papers = read_json(CONTENT / "papers.json")
    source_sets = {
        name: read_json(CONTENT / (name + ".json"))
        for name in ["breakthroughs", "applications", "progress"]
    }
    application_regions = application_region_tree(read_json(CONTENT / "application-regions.json"), source_sets["applications"])
    catalogs = read_json(CONTENT / "strategy.json")
    for name, items in catalogs.items():
        records = list(catalog_records(items))
        if len({item["id"] for item in records}) != len(records):
            raise ValueError(f"Duplicate catalog item: {name}")
        for item in records:
            item.pop("download", None)
            item.pop("document", None)
            if not item["title"] or not item["evidence"]:
                raise ValueError(f"Missing catalog evidence: {item['id']}")
    project_records = [item for item in catalogs["programmes"] if item.get("record_kind") == "projects"]
    project_codes = {item["code"]: item for item in project_records if item.get("code")}
    if len(project_codes) != sum(bool(item.get("code")) for item in project_records):
        raise ValueError("Duplicate project code")
    for item in catalogs["programmes"]:
        for evidence in item["evidence"]:
            if not all(evidence.get(key) for key in ["source_type", "publisher", "content_type", "access"]):
                raise ValueError(f"Missing programme source classification: {item['id']}")
        if item.get("record_kind") == "guides" and item.get("category") == "指南发布通知":
            if item.get("guide_access") not in {"公开附件", "需登录国科管系统查看"}:
                raise ValueError(f"Missing guideline access: {item['id']}")
            if item["guide_access"] == "需登录国科管系统查看" and not item.get("guide_attachments"):
                raise ValueError(f"Missing restricted guideline annex names: {item['id']}")
        if item.get("record_kind") == "guides":
            if item.get("category") not in {"指南方向", "指南发布通知"} or item.get("members"):
                raise ValueError(f"Invalid official guideline record: {item['id']}")
            if not all(item.get(key) for key in ["department", "year", "specialty", "date", "evidence"]):
                raise ValueError(f"Missing official guideline fields: {item['id']}")
            for evidence in item["evidence"]:
                host = urlsplit(evidence["url"]).hostname or ""
                if not host.endswith(".gov.cn"):
                    raise ValueError(f"Non-government guideline source: {item['id']} {host}")
            continue
        if item.get("record_kind") != "projects":
            raise ValueError(f"Missing programme record kind: {item['id']}")
        if item.get("members") or item.get("category") != "项目":
            raise ValueError(f"Invalid project record: {item['id']}")
        if (item.get("programme") != "国家重点研发计划"
                or not re.fullmatch(r"20\d{2}YF[A-Z]\d{5,6}00", item.get("code", ""))
                or item.get("parent_code") or item.get("task_structure")):
            raise ValueError(f"Not a National Key R&D project: {item['id']}")
        if not all(item.get(key) for key in ["year", "programme", "status", "organizations"]) or not isinstance(item.get("department"), str):
            raise ValueError(f"Missing project fields: {item['id']}")
        organizations = item["organizations"]
        if [org["order"] for org in organizations] != list(range(1, len(organizations) + 1)) or len({org["name"] for org in organizations}) != len(organizations):
            raise ValueError(f"Invalid project organization order: {item['id']}")
        official_hosts = {"www.cae.cn", "www.nbsdc.cn", "www.nstrs.cn", "www.nmdc.ac.cn", "www.forestdata.cn", "nmdc.cn"}
        def public_supplement(evidence):
            source = urlsplit(evidence["url"])
            kinds = {"法定信息披露": "法定披露文件", "科研年报": "科研年度报告",
                     "科研年度项目目录": "年度项目目录", "单位公开信息": "项目公开信息",
                     "媒体报道": "新闻报道", "学术论文": "论文基金标注", "公开项目清单": "项目清单"}
            return (source.scheme in {"http", "https"} and bool(source.hostname)
                    and evidence["source_type"] in kinds
                    and evidence["content_type"] == kinds[evidence["source_type"]])
        if not any((urlsplit(e["url"]).hostname or "").endswith(".gov.cn")
                   or urlsplit(e["url"]).hostname in official_hosts or public_supplement(e) for e in item["evidence"]):
            raise ValueError(f"Project lacks a traceable public source: {item['id']}")
        for evidence in item["evidence"]:
            host = urlsplit(evidence["url"]).hostname or ""
            if not host.endswith(".gov.cn") and host not in official_hosts | {"www.nsfc.gov.cn", "static.cninfo.com.cn"} and not public_supplement(evidence):
                raise ValueError(f"Invalid project source: {item['id']} {host}")
            if host == "www.nmdc.ac.cn" and (evidence["source_type"] != "国家项目登记"
                    or evidence["content_type"] != "项目登记"
                    or not urlsplit(evidence["url"]).path.startswith("/dcs/front/project/view")):
                raise ValueError(f"Invalid metrology project register source: {item['id']}")
            if host == "www.forestdata.cn" and (evidence["source_type"] != "国家项目登记"
                    or evidence["content_type"] != "项目登记" or urlsplit(evidence["url"]).path != "/dataSubmission"
                    or "projectId=" not in urlsplit(evidence["url"]).query):
                raise ValueError(f"Invalid forestry project register source: {item['id']}")
            if host == "nmdc.cn" and (evidence["source_type"] != "国家项目登记"
                    or evidence["content_type"] != "项目登记" or urlsplit(evidence["url"]).path != "/prodata/project"
                    or "projectno=" not in urlsplit(evidence["url"]).query):
                raise ValueError(f"Invalid microbiology project register source: {item['id']}")
    engineering_ids = []
    for item in catalogs["engineering"]:
        if not all(item.get(key) for key in ["title", "summary", "issuers", "records", "batches", "aliases", "evidence"]):
            raise ValueError(f"Incomplete engineering programme: {item['id']}")
        if item.get("years") != sorted({record["year"] for record in item["records"].values()}, reverse=True):
            raise ValueError(f"Invalid engineering years: {item['id']}")
        used = []
        for batch in item["batches"]:
            if not all(batch.get(key) for key in ["id", "label", "year", "published", "stages"]):
                raise ValueError(f"Incomplete engineering batch: {batch['id']}")
            used.extend(batch["notices"])
            for table in batch["tables"]:
                if not table["columns"] or not table["record_ids"]:
                    raise ValueError(f"Empty engineering roster: {table['id']}")
                used.extend(table["record_ids"])
        for evaluation in item["evaluations"]:
            for rating in evaluation["ratings"]:
                used.extend(rating["record_ids"])
        if len(used) != len(set(used)) or set(used) != set(item["records"]):
            raise ValueError(f"Unassigned or duplicate engineering objects: {item['id']}")
        for record in item["records"].values():
            if not record["evidence"] or any(not unit.get("name") or not unit.get("role") for unit in record["organizations"]):
                raise ValueError(f"Invalid engineering object: {record['id']}")
        for listing in item.get("listings", []):
            if (not all(listing.get(key) for key in ["id", "title", "programme_group", "record_ids", "years"])
                    or listing["kind"] not in {"direction", "record", "task"}
                    or not set(listing["record_ids"]) <= item["records"].keys()
                    or listing["years"] != sorted({item["records"][i]["year"] for i in listing["record_ids"]}, reverse=True)
                    or (listing["kind"] == "record" and len(listing["record_ids"]) != 1)):
                raise ValueError(f"Invalid official engineering listing: {listing['id']}")
        engineering_ids.extend([entry["id"] for entry in item["listings"]] if item.get("listings") else [item["id"]])
        sources = [*item["evidence"], *(s for r in item["records"].values() for s in r["evidence"]),
                   *(s for listing in item.get("listings", []) for s in listing.get("evidence", []))]
        if any(not (urlsplit(source["url"]).hostname or "").endswith(".gov.cn") for source in sources):
            raise ValueError(f"Non-government engineering source: {item['id']}")
    if len(set(engineering_ids)) != len(engineering_ids):
        raise ValueError("Duplicate engineering listing identifier")
    for item in catalogs["carriers"]:
        if not all(item.get(key) for key in ["department", "year", "years", "carrier_type", "history", "title"]):
            raise ValueError(f"Incomplete official carrier row: {item['id']}")
        if item["years"] != sorted(set(item["years"]), reverse=True) or item["year"] != item["years"][0] or any(not re.fullmatch(r"20\d{2}", year) for year in item["years"]):
            raise ValueError(f"Invalid carrier years: {item['id']}")
        if not isinstance(item["units"], list) or len(item["units"]) != len(set(item["units"])) or any(not name for name in item["units"]):
            raise ValueError(f"Invalid carrier units: {item['id']}")
        if set(item["years"]) != {entry["year"] for entry in item["history"]}:
            raise ValueError(f"Inconsistent carrier history years: {item['id']}")
        for entry in item["history"]:
            if not entry["batch"] or not entry["stage"] or not entry["evidence"] or not isinstance(entry["unit_groups"], list) or any(not group.get("units") for group in entry["unit_groups"]):
                raise ValueError(f"Incomplete carrier history: {item['id']}")
        if any(key in item for key in ["summary", "batches", "batch_summary", "carrier_types", "unit_groups", "batch"]):
            raise ValueError(f"Obsolete carrier presentation fields: {item['id']}")
    for item in catalog_records(catalogs["policies"]):
        if not item["issuers"] or any(not isinstance(name, str) or not name for name in item["issuers"]):
            raise ValueError(f"Missing policy publishers: {item['id']}")
    for name in ["breakthroughs", "applications"]:
        for item in source_sets[name]:
            if not item["category"] or not item["summary"] or not item["html"]:
                raise ValueError(f"Missing standalone source content: {name}/{item['id']}")
    awards = read_awards(CONTENT / "awards.csv")
    award_fields = read_json(CONTENT / "award-fields.json")
    industry_fields = {field["name"] for award in award_fields for field in award["fields"]}
    for item in catalogs["carriers"]:
        if not isinstance(item.get("domains"), list) or not item["domains"] or any(not isinstance(name, str) or name not in industry_fields for name in item["domains"]) or len(item["domains"]) != len(set(item["domains"])):
            raise ValueError(f"Invalid carrier domains: {item['id']}")
    for item in source_sets["applications"]:
        if not item["domains"] or not set(item["domains"]).issubset(industry_fields):
            raise ValueError(f"Unknown industry domain: {item['id']}")
        if item["region"] not in {"中国", "国际"} or item["stage"] not in {"研发验证", "推广应用", "规模应用"}:
            raise ValueError(f"Missing industry progress: {item['id']}")
        if not isinstance(item["locations"], list) or not isinstance(item["operators"], list):
            raise ValueError(f"Invalid industry application metadata: {item['id']}")
        if not isinstance(item["application_scope"], list) or any(not isinstance(value, str) or not value.strip() for value in item["application_scope"]):
            raise ValueError(f"Invalid industry application scope: {item['id']}")
        if any(not isinstance(item[key], str) for key in ["application_period", "benefits_summary"]):
            raise ValueError(f"Invalid industry outcome fields: {item['id']}")
        validate_public_copy(item["id"], item["html"] + item["summary"] + " ".join(item["application_scope"]) + item["application_period"] + item["benefits_summary"])
        if not 15 <= len(item["summary"]) <= 90 or item["summary"] in plain(item["html"]):
            raise ValueError(f"Industry conclusion needs independent synthesis: {item['id']}")
        if any(label in item["html"] for label in ["企业与地区", "行业变化", "技术推进", "适用说明"]):
            raise ValueError(f"Obsolete industry field: {item['id']}")
    field_lookup = {(award["name"], field["referenceName"]): field
                    for award in award_fields for field in award["fields"]}
    for item in awards:
        pair = item["奖种"], item["评审组参考名（2023）"]
        if pair not in field_lookup:
            raise ValueError(f"Unknown award field: {item['序号']} {pair}")
        if item["领域分类"] != field_lookup[pair]["id"]:
            raise ValueError(f"Award classification path mismatch: {item['序号']}")
        codes = item["最新编号检索归类（分析）"].split("／")
        if not set(codes).issubset(field_lookup[pair]["codes"]):
            raise ValueError(f"Award code/name mismatch: {item['序号']} {codes} {pair}")
        for field in ["技术创新点（来源归纳）", "应用及科学影响（公开披露）"]:
            validate_public_copy(f"awards/{item['序号']}/{field}", item[field])
    documents = {}
    for path in sorted((CONTENT / "documents").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        validate_public_copy(path.name, text)
        title = re.search(r"^# (.+)$", text, re.M)
        if not title:
            raise ValueError(f"Document needs a title: {path}")
        html = render_markdown(text)
        documents[path.stem] = {"title": title[1], "html": html, "sections": sections(html, 2)}
    for item in papers + [item for items in source_sets.values() for item in items]:
        item.pop("reading", None)
    catalogs = public_catalogs(catalogs)
    progress_view = next(view for tab in config["tabs"] for view in [tab, *tab.get("children", [])] if view["id"] == "progress")
    source_sets["progress"] = progress_items(source_sets["progress"], progress_view["domainOrder"])
    references = [reference for item in source_sets["progress"] for reference in item["references"]]
    frontier_sources = {item["id"]: item for item in [*papers, *source_sets["breakthroughs"], *references]}
    research = research_graph(read_json(CONTENT / "research.json"), frontier_sources)
    for node in research["nodes"]:
        validate_public_copy(node["id"], node["html"])
    for dataset, items in catalogs.items():
        for item in catalog_records(items):
            for key in ["title", "summary", "status", "unit", "coverage", "conditions", "supervising_unit"]:
                validate_public_copy(f"{dataset}/{item['id']}/{key}", item.get(key, ""))
    app = (ROOT / "assets/app.js").read_text(encoding="utf-8")
    if re.search(r'class=["\'][^"\']*\b(?:scope-note|subtitle)\b', app):
        raise ValueError("Public UI must not render note banners or subtitle annotations")
    tabs = [view for tab in config["tabs"] for view in [tab, *tab.get("children", [])]]
    ids = [tab["id"] for tab in tabs]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate tab id")
    for tab in tabs:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", tab["id"]):
            raise ValueError(f"Invalid tab id: {tab['id']}")
        if tab["kind"] not in {"awards", "research", "article", "sources", "catalog"}:
            raise ValueError(f"Unknown tab kind: {tab['kind']}")
        if tab["kind"] == "sources" and tab["dataset"] not in source_sets:
            raise ValueError(f"Missing source dataset: {tab['dataset']}")
        if tab["kind"] == "catalog" and tab["dataset"] not in catalogs:
            raise ValueError(f"Missing catalog: {tab['dataset']}")
        if tab.get("document") and tab["document"] not in documents:
            raise ValueError(f"Missing document for tab {tab['id']}")
        for related in tab.get("relatedDocuments", []):
            if related not in documents:
                raise ValueError(f"Missing related document for tab {tab['id']}: {related}")
    required_documents = {identifier for tab in tabs for identifier in [tab.get("document"), *tab.get("relatedDocuments", [])] if identifier}
    documents = {identifier: document for identifier, document in documents.items() if identifier in required_documents}
    for doc in documents.values():
        for target in re.findall(r'''(?:href|src)=["']([^"']+)["']''', doc["html"]):
            if not target.startswith(("https://", "http://", "#")):
                raise ValueError(f"Public document contains a local or unsupported link: {target}")
        for route in re.findall(r'href="#doc/([^"#?]+)', doc["html"]):
            if route not in documents:
                raise ValueError(f"Broken document route: {route}")
    for items in catalogs.values():
        for item in catalog_records(items):
            if item.get("document") and item["document"] not in documents:
                raise ValueError(f"Missing catalog document: {item['id']}")
    out = ROOT / "public"
    if out.is_symlink():
        raise ValueError("Output directory cannot be a symlink")
    if out.exists():
        shutil.rmtree(out)
    (out / "assets").mkdir(parents=True)
    asset_names = ["app.js", "style.css", "brand.svg"]
    asset_versions = {}
    for name in asset_names:
        content = (ROOT / "assets" / name).read_bytes()
        version = hashlib.sha256(content).hexdigest()[:12]
        stem, extension = name.rsplit(".", 1)
        asset_versions[name] = f"{stem}.{version}.{extension}"
        (out / "assets" / asset_versions[name]).write_bytes(content)
    bootstrap = build_site_data(out, config, awards, award_fields, application_regions,
                                research, papers, source_sets, documents, catalogs, plain)
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    revision = hashlib.sha256((compact(bootstrap) + compact(asset_versions) + index).encode()).hexdigest()[:12]
    bootstrap["revision"] = revision
    write_json(out / "assets/version.json", {"revision": revision})
    # Old open pages request mutable v2 paths. Migrate those requests to the current page,
    # rather than supplying a different schema to their already-loaded scripts.
    redirect = "(()=>{const u=new URL(location.href);u.searchParams.set('v'," + compact(revision) + ");location.replace(u.href);})();\n"
    (out / "assets/app.js").write_text(redirect, encoding="utf-8")
    legacy_resources = set(bootstrap["resources"]) | {f"detail-engineering-{bucket}" for bucket in range(64)}
    for name in sorted(legacy_resources):
        (out / bootstrap["dataPath"] / (name + ".js")).write_text(redirect, encoding="utf-8")
    for name in ["style.css", "brand.svg"]:
        shutil.copyfile(ROOT / "assets" / name, out / "assets" / name)
    # Inline metadata only; preload the current route's list without requesting other tabs.
    index = index.replace("/* SITE_BOOTSTRAP */", "window.RESEARCH_DATA=" + compact(bootstrap).replace("<", "\\u003c") + ";")
    for asset, filename in asset_versions.items():
        index = index.replace(f"assets/{asset}", f"assets/{filename}")
    (out / "index.html").write_text(index, encoding="utf-8")
    build_technology(ROOT, out)
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    print(json.dumps({"awards": len(awards), "papers": len(papers), "notes": sum(bool(p["note"]) for p in papers), "sources": {name: len(items) for name, items in source_sets.items()}, "domains": dict(Counter(r["领域分类"] for r in awards)), "output": str(out)}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sync", action="store_true", help="Refresh curated snapshots from the research directory")
    parser.add_argument("--source", type=Path, default=ROOT.parent)
    args = parser.parse_args()
    if args.sync:
        sync(args.source.resolve())
    build()
