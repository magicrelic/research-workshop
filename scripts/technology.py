"""Build the two-level strategy reader from complete source documents."""
from html import escape
from pathlib import Path
import hashlib
import json
import re
import shutil
import struct
import xml.etree.ElementTree as ET


SOURCE = Path(__file__).resolve().parents[1] / 'content/technology'
CONFIG = json.loads((SOURCE / 'reader.json').read_text(encoding='utf-8'))
GROUPS = CONFIG['groups']
STATIC = ('reader.css', 'reader.js')
ALIASES = {'index': 'evolution-history', 'evolution-framework': 'evolution-history'}


def versioned(name):
    path = SOURCE / name
    return str(Path(name).with_name(path.stem + '.' + hashlib.sha256(path.read_bytes()).hexdigest()[:12] + path.suffix))


IMAGES = tuple(str(p.relative_to(SOURCE)) for p in sorted((SOURCE / 'images').iterdir())
               if p.suffix in {'.png', '.svg'})
ASSETS = {name: versioned(name) for name in (*STATIC, *IMAGES)}
SUPPORT = tuple(str(p.relative_to(SOURCE)) for p in sorted((SOURCE / 'tables').rglob('*'))
                if p.is_file() and p.suffix in {'.png', '.svg', '.html', '.md'})
SUPPORT += ('sources/前期交运融合架构.webp',)
ASSETS.update({name: name for name in SUPPORT})
OUTPUT_FILES = ({page['slug'] + '.html' for group in GROUPS for page in group['pages']}
                | {slug + '.html' for slug in ALIASES} | set(ASSETS.values()))


def navigation(current):
    groups = []
    for group in GROUPS:
        if group.get('hidden'):
            continue
        active = any(page['slug'] == current for page in group['pages'])
        children = []
        for page in group['pages']:
            selected = ' aria-current="page"' if page['slug'] == current else ''
            children.append(f'<li><a href="{page["slug"]}.html"{selected}>{escape(page["label"])}</a></li>')
        nested = '<ul class="children">' + ''.join(children) + '</ul>' if children else ''
        if group['pages']:
            heading = f'<a class="group{" selected" if active else ""}" href="{group["pages"][0]["slug"]}.html">{escape(group["label"])}</a>'
        else:
            heading = f'<span class="group">{escape(group["label"])}</span>'
        groups.append(f'<li>{heading}{nested}</li>')
    return '<ul class="groups">' + ''.join(groups) + '</ul>'


def markdown_sections(text):
    boundaries = list(re.finditer(r'^## (.+)$', text, re.M))
    sections = {}
    for i, match in enumerate(boundaries):
        stop = boundaries[i + 1].start() if i + 1 < len(boundaries) else len(text)
        sections[match[1]] = text[match.start():stop]
    return text[:boundaries[0].start()], sections


def scene_data(stem):
    return json.loads((SOURCE/'scene-data'/(stem+'.json')).read_text(encoding='utf-8'))

def scene_technology(item,stem):
    attributes={
        'data-tech-id':stem+'-'+item['code'],
        'data-tech-code':item['code'],
        'data-tech-category':item['category'],
        'data-tech-conditions':' '.join(item['conditions']),
        'data-original-title':item['title'],
        'data-explanation':'\n'.join(item['paragraphs']),
        'aria-label':item['code']+' '+item['title']+'；'+'、'.join(item['conditions'])}
    attrs=' '.join(key+'="'+escape(value,quote=True).replace('\n','&#10;')+'"' for key,value in attributes.items())
    tags=''.join('<span class="tech-condition-tag" data-condition="'+escape(tag)+'">'+escape(tag)+'</span>' for tag in item['conditions'])
    return ('<button type="button" class="scene-tech" '+attrs+'>'
            '<span class="scene-tech-code" aria-hidden="true">'+escape(item['code'])+'</span>'
            '<span class="scene-tech-copy"><span class="scene-tech-name">'+escape(item['title'])+'</span>'
            '<span class="scene-tech-conditions">'+tags+'</span></span></button>')

def scene_links(stem):
    return '<div class="scene-technologies">'+''.join(scene_technology(item,stem) for item in scene_data(stem)['technologies'])+'</div>'

def scene_overall(stem):
    data=scene_data(stem)
    return ('<div class="scene-wide-technologies"><div><p class="scene-tech-group">共性支撑</p>'+scene_technology(data['common'],stem)+'</div>'
            '<div><p class="scene-tech-group">整体运行</p>'+scene_technology(data['overall'],stem)+'</div></div>')


def scene_visions(scenario):
    descriptions = ''.join(
        f'<p class="scenario-vision" data-phase="{stage["id"]}"'
        + (' hidden' if stage['id'] != 'high' else '') + '>'
        + '<span class="scenario-vision-text">' + escape(scene_data(f'{scenario}-stage-{index}')['vision']) + '</span></p>'
        for index, stage in enumerate(CONFIG['stages'], 1))
    return '<div class="scenario-visions" aria-live="polite" aria-label="场景愿景" tabindex="0">' + descriptions + '</div>'


def decorate(body):
    body=re.sub(r'<div class="scenario-visions" data-scene-visions="([a-z]+)" aria-live="polite"></div>',lambda m:scene_visions(m[1]),body)
    body=re.sub(r'<div class="scene-technologies" data-scene-techs="([a-z]+-stage-[123])"></div>',lambda m:scene_links(m[1]),body)
    body=re.sub(r'<div class="scene-wide-technologies" data-scene-overall="([a-z]+-stage-[123])"></div>',lambda m:scene_overall(m[1]),body)
    if '<!-- TRANSPORT_OUTLOOK -->' in body:
        body = body.replace('<!-- TRANSPORT_OUTLOOK -->', (SOURCE / 'transport-business-outlook.html').read_text(encoding='utf-8'))
    body = re.sub(r'<table(?:\s[^>]*)?>', lambda match: '<div class="table-scroll" role="region" aria-label="表格" tabindex="0">' + match[0], body)
    body = body.replace('</table>', '</table></div>')

    def image(match):
        before, name, after = match.groups()
        asset = ASSETS[name]
        path = SOURCE / name
        if path.suffix == '.png':
            width, height = struct.unpack('>II', path.read_bytes()[16:24])
        else:
            svg = ET.parse(path).getroot()
            width, height = int(svg.attrib['width']), int(svg.attrib['height'])
            if any(element.get('data-tech-id') for element in svg.iter()):
                prefix = path.stem + '-'
                markup = path.read_text(encoding='utf-8')
                markup = re.sub(r'(\sid=")([^"]+)', lambda item: item[1] + prefix + item[2], markup)
                markup = re.sub(r'(\shref="#)([^"]+)', lambda item: item[1] + prefix + item[2], markup)
                markup = re.sub(r'url\(#([^)]+)\)', lambda item: 'url(#' + prefix + item[1] + ')', markup)
                markup = re.sub(r'aria-labelledby="([^"]+)"',
                                lambda item: 'aria-labelledby="' + ' '.join(prefix + key for key in item[1].split()) + '"',
                                markup)
                markup = markup.replace('role="img"', 'role="group"', 1)
                return f'<div class="figure-frame" data-source="{asset}">{markup}</div>'
        return (f'<span class="figure-frame">'
                f'<img{before}src="{asset}"{after} width="{width}" height="{height}" loading="lazy" decoding="async"></span>')

    return re.sub(r'<img([^>]*?)src="([^"]+)"([^>]*?)/?>', image, body)


def scenario_technologies(source):
    """Use each scenario diagram's own identifiers and titles for its research rows."""
    data = json.loads((source / 'scenario-technologies.json').read_text(encoding='utf-8'))
    scenes = data['scenarios']
    if [scene['id'] for scene in scenes] != ['passenger', 'freight', 'traffic', 'infrastructure']:
        raise ValueError('Technology scenes must follow the four scenario pages')
    rows, common_titles = [], set()
    for index, scene in enumerate(scenes):
        key = scene['id']
        identities = {}
        presentation=json.loads((source/'scene-data'/f'{key}-stage-2.json').read_text(encoding='utf-8'))
        for item in [*presentation['technologies'],presentation['common'],presentation['overall']]:
            code=item['code']
            identity=(item['category'],item['title'])
            if code in identities and identities[code]!=identity:
                raise ValueError(f'Conflicting scenario technology: {key}/{code}')
            identities[code]=identity
        expected = {point['code'] for point in scene['points']} | {scene['overall']['code'], 'A'}
        if expected != set(identities) or len(scene['points']) != 3:
            raise ValueError(f'Research rows must match diagram technologies: {key}')
        if [point['code'] for point in scene['points']] != [str(index * 3 + n) for n in (1, 2, 3)]:
            raise ValueError(f'Technology numbering must follow the scenario: {key}')
        if scene['overall']['code'] != f'B{index + 1}':
            raise ValueError(f'Overall technology must follow the scenario: {key}')
        code = scene['overall']['code']
        if identities[code][0] != '整体运行' or identities['A'][0] != '共性支撑':
            raise ValueError(f'Scenario overall and common technologies are required: {key}')
        common_titles.add(identities['A'][1])
        for position, point in enumerate(scene['points']):
            code = point['code']
            category, title = identities[code]
            if category != '环节技术':
                raise ValueError(f'Expected a link technology: {key}/{code}')
            cells = []
            if position == 0:
                cells.append(
                    f'<th rowspan="3" class="kt-scene" id="kt-scene-{key}" headers="kt-h-scene">'
                    f'<a href="{key}-scenarios.html">{escape(scene["name"])}</a>'
                    f'<p>{escape(scene["goal"])}</p></th>')
            cells.append(
                f'<th scope="row" class="kt-stage" id="kt-stage-{code}" '
                f'headers="kt-h-stage kt-scene-{key}">{escape(point["stage"])}</th>')
            cells.append(
                f'<td class="kt-technology" data-tech-code="{code}" '
                f'headers="kt-h-technology kt-scene-{key} kt-stage-{code}">'
                f'<div class="kt-title"><span class="kt-code">{code}</span>'
                f'<strong>{escape(title)}</strong></div>'
                f'<p class="kt-direction">{escape(point["direction"])}</p>'
                f'<details><summary>研究内容</summary><p>{escape(point["research"])}</p></details></td>')
            if position == 0:
                overall = scene['overall']['code']
                cells.append(
                    f'<td rowspan="3" class="kt-scenario-capability" data-tech-code="{overall}" '
                    f'headers="kt-h-scenario-capability kt-scene-{key}">'
                    f'<span class="kt-code">{overall}</span>'
                    f'<strong>{escape(identities[overall][1])}</strong>'
                    f'<p>{escape(scene["overall"]["research"])}</p></td>')
                if index == 0:
                    mechanisms = ''.join(f'<li>{escape(item)}</li>' for item in data['system']['mechanisms'])
                    cells.append(
                        f'<td rowspan="12" class="kt-system-capability" data-tech-code="A" '
                        f'headers="kt-h-system-capability"><div class="kt-system-content">'
                        f'<span class="kt-code">A</span><strong>{escape(identities["A"][1])}</strong>'
                        f'<ul>{mechanisms}</ul></div></td>')
            rows.append(f'<tr{" class=kt-group-start" if position == 0 else ""}>' + ''.join(cells) + '</tr>')
    if len(common_titles) != 1:
        raise ValueError('All four scenarios must share the same system capability')
    headings = [('scene', '场景'), ('stage', '环节'), ('technology', '环节技术需求'),
                ('scenario-capability', '场景需求'), ('system-capability', '系统需求')]
    header = ''.join(f'<th scope="col" id="kt-h-{key}">{label}</th>' for key, label in headings)
    return ('<div class="kt-matrix"><table>'
            '<colgroup><col class="kt-col-scene"><col class="kt-col-stage"><col class="kt-col-technology">'
            '<col class="kt-col-scenario"><col class="kt-col-system"></colgroup>'
            '<thead><tr>' + header + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


def build_technology(root: Path, public: Path):
    import markdown
    from markdown.extensions.toc import slugify_unicode

    source = root / 'content/technology'
    target = public / 'technology'
    target.mkdir(parents=True, exist_ok=True)
    for original, name in ASSETS.items():
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / original, path)
    template = (source / 'reader.template.html').read_text(encoding='utf-8')
    slugs = [p['slug'] for g in GROUPS for p in g['pages']]
    if len(slugs) != len(set(slugs)):
        raise ValueError('Duplicate strategy reader page')
    for group in GROUPS:
        for page in group['pages']:
            document = page.get('document', group['document'])
            preface, sections = markdown_sections((source / document).read_text(encoding='utf-8-sig'))
            text = ((preface if page.get('preface') else '')
                    + (sections[page['section']] if page['section'] is not None else ''))
            if page['slug'] == 'scenario-technologies' and '<!-- SCENARIO_TECHNOLOGIES -->' in text:
                text = text.replace('<!-- SCENARIO_TECHNOLOGIES -->', scenario_technologies(source))
            heading = re.match(r'^#{1,2} (.+)\n', text)
            if heading is None:
                raise ValueError('Source section must start with its original heading')
            title = heading[1]
            body = markdown.markdown(text[heading.end():], extensions=['tables', 'sane_lists', 'toc'],
                                     extension_configs={'toc': {'slugify': slugify_unicode}})
            context = {'page': page['slug'], 'title': escape(title), 'section': escape(group['label']),
                       'site_title': escape(CONFIG['title']), 'nav': navigation(page['slug']),
                       'body': decorate(body), 'layout': page.get('layout', ''),
                       'style': ASSETS['reader.css'], 'script': ASSETS['reader.js']}
            (target / (page['slug'] + '.html')).write_text(template.format_map(context), encoding='utf-8')
    # 首页及既有第一部分入口直达回望历史。
    for old, current in ALIASES.items():
        (target / (old + '.html')).write_text(
            '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
            f'<meta http-equiv="refresh" content="0;url={current}.html">'
            f'<title>{escape(CONFIG["title"])}</title>'
            f'<a href="{current}.html">第一部分　交通系统历史演进与未来发展研判</a></html>',
            encoding='utf-8')
