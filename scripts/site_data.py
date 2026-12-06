"""Build independently cached lists and on-demand card bodies for the static site."""
import hashlib
import json
import re
from collections import defaultdict


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def pack(records):
    fields = list(dict.fromkeys(key for record in records for key in record))
    return {"fields": fields, "rows": [[record.get(key) for key in fields] for record in records]}


def build_site_data(out, config, awards, award_fields, application_regions,
                    research, papers, source_sets, documents, catalogs, plain):
    directory = out / "assets/data/v2"
    directory.mkdir(parents=True)
    manifest = {"dataPath": "assets/data/v2", "config": config, "awardFields": award_fields,
                "applicationRegions": application_regions, "views": {}, "resources": {},
                "documentsIndex": {}, "sourceOwners": {}, "routes": {},
                "documents": {}, "sourceSets": {}, "catalogs": {}}

    def write(name, payload):
        registration = "window.RESEARCH_CHUNKS[" + compact(name) + "]="
        if "unitNames" in payload:
            # Expand the shared name table before registering the usual list payload.
            data = "(()=>{const data=" + compact(payload) + ";const i=data.fields.indexOf('organizations');for(const row of data.rows)row[i]=row[i].map(n=>({name:data.unitNames[n]}));delete data.unitNames;" + registration + "data;})();\n"
        else:
            data = registration + compact(payload) + ";\n"
        version = hashlib.sha256(data.encode()).hexdigest()[:12]
        (directory / f"{name}.{version}.js").write_text(data, encoding="utf-8")
        manifest["resources"][name] = version
        return name

    def texts(value):
        if isinstance(value, str):
            return [plain(value)]
        if isinstance(value, dict):
            return [text for item in value.values() for text in texts(item)]
        if isinstance(value, list):
            return [text for item in value for text in texts(item)]
        return [str(value)] if value is not None else []

    def split_records(view, records, fields, buckets=64, search=None, facets=None):
        bodies = defaultdict(dict)
        id_key = "序号" if view["kind"] == "awards" else "id"

        def listing(raw):
            identifier = raw[id_key]
            bucket = int(hashlib.sha256(identifier.encode()).hexdigest()[:8], 16) % buckets
            body = {key: value for key, value in raw.items() if key not in {"members", "aliases"}}
            if "members" in raw:
                body["members"] = raw["members"]
            bodies[bucket][identifier] = body
            item = {key: raw[key] for key in fields if key in raw}
            item["_detail"] = f"detail-{view['id']}-{bucket}"
            if view.get("dataset") == "carriers":
                item["units"] = raw["units"][:2]
                item["_unitsCount"] = len(raw["units"])
            if view["kind"] == "awards":
                extra = [raw.get(key, "") for key in ["技术创新点（来源归纳）", "应用及科学影响（公开披露）"]]
            else:
                extra = list(dict.fromkeys(texts({key: value for key, value in raw.items() if key not in fields and key not in {"members", "aliases"}})))
            if search is None:
                item["_searchExtra"] = " ".join(extra)
            else:
                organization_metadata = [{key: value for key, value in organization.items() if key != "name"} for organization in raw["organizations"]] if view.get("dataset") == "programmes" else []
                search[identifier] = " ".join(dict.fromkeys([*extra, *texts(organization_metadata)]))
                if view.get("dataset") == "programmes":
                    item["organizations"] = [{"name": organization["name"]} for organization in item["organizations"]]
            if facets is not None:
                # Lists need only the visible names and totals; full rosters load with their filters.
                for key, field, limit in [("people", "完整主要完成人（顺序）", 3), ("units", "完整单位名单", 2)]:
                    names = [re.sub(r"^\s*\d+\s*[.、．]\s*", "", line).strip() for line in re.split(r"\r?\n", raw[field])]
                    if key == "people":
                        names = [re.sub(r"[（(][^）)]*[）)]", "", name).strip() for name in names]
                    names = list(dict.fromkeys(name for name in names if name))
                    facets[key][identifier] = names
                    item[field] = "\n".join(names[:limit])
                    item["_" + key + "Count"] = len(names)
                search[identifier] += " " + raw["完整主要完成人（顺序）"] + " " + raw["完整单位名单"]
            if raw.get("members"):
                item["members"] = [listing(child) for child in raw["members"]]
                child_text = " " + " ".join(texts(raw["members"]))
                if search is None:
                    item["_searchExtra"] += child_text
                else:
                    search[identifier] += child_text
            return item

        result = [listing(raw) for raw in records]
        for bucket, body in sorted(bodies.items()):
            write(f"detail-{view['id']}-{bucket}", body)
        return pack(result)

    def engineering_rows(records, payload, search):
        parents = [dict(zip(payload["fields"], values)) for values in payload["rows"]]
        rows = []
        for raw, parent in zip(records, parents):
            listings = raw.get("listings", [])
            if not listings:
                rows.append(parent)
                continue
            rows.append({**parent, "_hidden": True})
            search.pop(raw["id"], None)
            covered = {identifier for listing in listings for identifier in listing["record_ids"]}
            shared = [record for identifier, record in raw["records"].items() if identifier not in covered]
            for listing in listings:
                item = {**parent, **{key: listing[key] for key in ["id", "title", "summary", "years", "programme_group"]},
                        "_parent": raw["id"]}
                if listing["programme_group"] == raw["title"]:
                    item["_group_target"] = raw["id"]
                rows.append(item)
                selected = [raw["records"][identifier] for identifier in listing["record_ids"]]
                search[item["id"]] = " ".join(dict.fromkeys(texts([selected, shared, listing.get("evidence", [])])))
        return pack(rows), sum(not row.get("_hidden", False) for row in rows)

    tabs = [view for tab in config["tabs"] for view in [tab, *tab.get("children", [])]]
    for view in tabs:
        identifier, kind = view["id"], view["kind"]
        manifest["routes"][identifier] = identifier
        if kind == "sources":
            for item in source_sets[view["dataset"]]:
                manifest["sourceOwners"][item["id"]] = identifier
        for document in [view.get("document"), *view.get("relatedDocuments", [])]:
            if document:
                manifest["routes"]["doc/" + document] = identifier
    manifest["routes"].update(config.get("routeAliases", {}))
    for identifier, document in documents.items():
        entry = manifest["documentsIndex"].setdefault(identifier, {})
        entry["resource"] = write("document-" + identifier, document)

    catalog_fields = {
        "policies": ["id", "title", "department", "issuers", "date", "parentId"],
        "programmes": ["id", "title", "department", "year", "specialty", "record_kind", "category", "date", "organizations", "code", "parent_code", "parent_title"],
        "carriers": ["id", "title", "department", "years", "domains", "carrier_type", "units"],
        "engineering": ["id", "title", "years", "summary", "department", "issuers", "programme_group"],
    }
    for view in tabs:
        identifier, kind = view["id"], view["kind"]
        if kind == "catalog" and view["dataset"] == "programmes":
            records = catalogs["programmes"]
            modes = {}
            for mode in ["guides", "projects"]:
                selected = [raw for raw in records if raw["record_kind"] == mode]
                search = {}
                payload = split_records({**view, "id": identifier + "-" + mode}, selected, catalog_fields["programmes"], search=search)
                names, lookup = [], {}
                organization_column = payload["fields"].index("organizations")
                for row in payload["rows"]:
                    indices = []
                    for organization in row[organization_column]:
                        name = organization["name"]
                        if name not in lookup:
                            lookup[name] = len(names)
                            names.append(name)
                        indices.append(lookup[name])
                    row[organization_column] = indices
                if names:
                    payload["unitNames"] = names
                modes[mode] = {"count": len(selected), "resource": write("list-" + identifier + "-" + mode, payload),
                               "search": write("search-" + identifier + "-" + mode, search)}
            manifest["views"][identifier] = {"count": len(records), "resource": modes["guides"]["resource"], "modes": modes,
                                             "index": write("index-" + identifier, {raw["id"]: raw["record_kind"] for raw in records})}
            continue
        search, facet_resources = None, {}
        if kind == "awards":
            records, search, facets = awards, {}, {"people": {}, "units": {}}
            payload = split_records(view, records, ["序号", "正式项目名称", "原始获奖编号", "等级", "奖励年度", "领域分类", "最新编号检索归类（分析）", "完整主要完成人（顺序）", "完整单位名单", "奖种"], search=search, facets=facets)
            facet_resources = {key: write("facet-" + identifier + "-" + key, data) for key, data in facets.items()}
        elif kind == "catalog":
            records = catalogs[view["dataset"]]
            search = {} if view["dataset"] in {"carriers", "engineering"} else None
            payload = split_records(view, records, catalog_fields[view["dataset"]], search=search)
            if view["dataset"] == "engineering":
                payload, engineering_count = engineering_rows(records, payload, search)
        elif kind == "sources":
            records = source_sets[view["dataset"]]
            search = {} if view["dataset"] == "progress" else None
            payload = split_records(view, records, ["id", "title", "domains", "category", "organization", "organizations", "summary", "application_scope", "application_period", "benefits_summary", "stage", "locations", "region", "date", "evidence_type", "url"], buckets=8, search=search)
        elif kind == "research":
            records = research["nodes"]
            references = [reference for item in source_sets["progress"] for reference in item["references"]]
            available = {raw["id"]: raw for raw in [*papers, *source_sets["breakthroughs"], *references]}
            used = set(reference for node in research["nodes"] for reference in node["sources"])
            used.update(reference for edge in research["edges"] for reference in edge["sources"])
            citations = [available[identifier] for identifier in sorted(used)]
            payload = {"graph": research, "citations": [{**{key: raw[key] for key in ["id", "title", "venue", "evidence_type", "year", "date", "url", "pdf", "pdf_label"] if key in raw}, "_searchExtra": " ".join(texts(raw))} for raw in citations]}
        else:
            document = documents[view["document"]]
            records = document["sections"] or [document]
            payload = document
        descriptor = {"count": len(records), "resource": write("list-" + identifier, payload)}
        if kind == "catalog" and view["dataset"] == "engineering":
            descriptor["count"] = engineering_count
            descriptor["index"] = write("index-engineering", {key: target for record in records for key, target in record["aliases"].items()})
        if search is not None:
            descriptor["search"] = write("search-" + identifier, search)
        if facet_resources:
            descriptor["facets"] = facet_resources
        manifest["views"][identifier] = descriptor
    return manifest
