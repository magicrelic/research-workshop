"""Build the technology reader from the public-facing workshop material."""
from html import escape
from pathlib import Path
import shutil


SCENES = (
    ("passenger", "人员出行"), ("freight", "无人货运"),
    ("traffic", "混合交通与空间"), ("resilience", "设施运维与韧性"),
)
TECHNOLOGIES = ("时空原生表征", "多模态状态重构", "异质行为与交通流", "实际服务能力",
                "专业任务求解", "交互推演", "策略训练与验证", "设施性态与风险")
GROUPS = (
    ("总体研究逻辑", ("index",)),
    ("未来场景", tuple(key for key, label in SCENES)),
    ("关键技术问题", tuple("questions-" + key for key, label in SCENES)),
    ("科研与技术体系", ("research",)),
    ("产业机会与研发布局", ("industry",)),
)
FIGURES = ("scene01_passenger_proactive.svg", "scene02_freight_autonomous.svg", "scene03_traffic_adaptive.svg",
           "scene04_resilience_autonomous.svg", "research_system.png")
STATIC = ("reader.css", "reader.js")
OUTPUT_FILES = ({slug + ".html" for _, slugs in GROUPS for slug in slugs}
                | {"figures/" + f for f in FIGURES} | set(STATIC))


def navigation(page):
    groups = []
    for label, slugs in GROUPS:
        active = page in slugs
        children = []
        if label == "未来场景" or (label == "关键技术问题" and active):
            children = [(key + ".html", name) for key, (_, name) in zip(slugs, SCENES)]
        elif active and page == "research":
            children = [(f"research.html#R{i:02}", f"R{i:02}　{name}") for i, name in enumerate(TECHNOLOGIES, 1)]
        elif active and page == "industry":
            children = [("industry.html#" + anchor, name) for anchor, name in (
                ("opportunities", "场景与产业角色"), ("near", "近期成果"),
                ("long", "长期战略研究"), ("conditions", "条件性布局与评价"))]
        current = ' aria-current="page"' if active and len(slugs) == 1 else ""
        nested = []
        for href, name in children:
            child_current = ' aria-current="page"' if href == page + ".html" else ""
            nested.append(f'<li><a href="{href}"{child_current}>{name}</a></li>')
        inner = '<ul class="children">' + "".join(nested) + '</ul>' if nested else ""
        groups.append(f'<li><a class="group{" selected" if active else ""}" href="{slugs[0]}.html"{current}>{label}</a>{inner}</li>')
    return '<ul class="groups">' + "".join(groups) + '</ul>'


def build_technology(root: Path, public: Path):
    import markdown

    source = root / "content/technology"
    target = public / "technology"
    (target / "figures").mkdir(parents=True, exist_ok=True)
    for name in FIGURES:
        shutil.copyfile(source / "figures" / name, target / "figures" / name)
    for name in STATIC:
        shutil.copyfile(source / name, target / name)
    template = (source / "reader.template.html").read_text(encoding="utf-8")
    for section, slugs in GROUPS:
        for page in slugs:
            text = (source / (page + ".md")).read_text(encoding="utf-8")
            heading, lead, body = text.strip().split("\n\n", 2)
            title = escape(heading.removeprefix("# "))
            def render(value):
                return markdown.markdown(value, extensions=["tables", "attr_list", "sane_lists"])
            context = {"page": page, "title": title, "section": section, "nav": navigation(page),
                       "lead": render(lead), "body": render(body)}
            html = template.format_map(context)
            (target / (page + ".html")).write_text(html, encoding="utf-8")
