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
                return f'<div class="figure-link" data-source="{asset}">{markup}</div>'
        return (f'<a class="figure-link" href="{asset}" target="_blank" rel="noopener">'
                f'<img{before}src="{asset}"{after} width="{width}" height="{height}" loading="lazy" decoding="async"></a>')

    return re.sub(r'<img([^>]*?)src="([^"]+)"([^>]*?)/?>', image, body)


def scenario_technologies(source):
    data = json.loads((source / 'scenario-technologies.json').read_text(encoding='utf-8'))
    sections = []
    for index, scene in enumerate(data['scenarios']):
        presentation = scene_data(scene['id'] + '-stage-2')['technologies']
        points = scene['points']
        if len(points) != 3 or [(p['code'], p['title']) for p in points] != [(p['code'], p['title']) for p in presentation]:
            raise ValueError('Scene diagram and research technologies must match: ' + scene['id'])
        rows = ''.join(
            '<tr id="tech-' + escape(p['code']) + '"><th scope="row">'
            + escape(p['code'] + ' ' + p['title']) + '</th><td>'
            + escape(p['bottleneck']) + '</td><td>' + escape(p['research'])
            + '</td><td>' + escape(p['product']) + '</td></tr>' for p in points)
        sections.append('<h3>3.1.' + str(index + 1) + ' ' + escape(scene['name']) + '</h3>'
            + '<table class="key-tech-table"><thead><tr><th>关键技术</th><th>能力瓶颈</th>'
            + '<th>重点研究内容</th><th>成果载体</th></tr></thead><tbody>' + rows + '</tbody></table>')
    return ''.join(sections)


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
