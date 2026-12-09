"""Build the two-level strategy reader from complete source documents."""
from html import escape
from pathlib import Path
import hashlib
import json
import re
import shutil
import struct


SOURCE = Path(__file__).resolve().parents[1] / 'content/technology'
CONFIG = json.loads((SOURCE / 'reader.json').read_text(encoding='utf-8'))
GROUPS = CONFIG['groups']
STATIC = ('reader.css', 'reader.js')


def versioned(name):
    path = SOURCE / name
    return str(Path(name).with_name(path.stem + '.' + hashlib.sha256(path.read_bytes()).hexdigest()[:12] + path.suffix))


ASSETS = {name: versioned(name) for name in (*STATIC, *(str(p.relative_to(SOURCE)) for p in sorted((SOURCE / 'images').glob('*.png'))))}
OUTPUT_FILES = {page['slug'] + '.html' for group in GROUPS for page in group['pages']} | set(ASSETS.values())


def navigation(current):
    groups = []
    for group in GROUPS:
        active = any(page['slug'] == current for page in group['pages'])
        children = []
        if active:
            for page in group['pages']:
                selected = ' aria-current="page"' if page['slug'] == current else ''
                children.append(f'<li><a href="{page["slug"]}.html"{selected}>{escape(page["label"])}</a></li>')
        nested = '<ul class="children">' + ''.join(children) + '</ul>' if children else ''
        groups.append(f'<li><a class="group{" selected" if active else ""}" href="{group["pages"][0]["slug"]}.html">{escape(group["label"])}</a>{nested}</li>')
    return '<ul class="groups">' + ''.join(groups) + '</ul>'


def markdown_sections(text):
    boundaries = list(re.finditer(r'^## (.+)$', text, re.M))
    sections = {}
    for i, match in enumerate(boundaries):
        stop = boundaries[i + 1].start() if i + 1 < len(boundaries) else len(text)
        sections[match[1]] = text[match.start():stop]
    return text[:boundaries[0].start()], sections


def decorate(body):
    body = body.replace('<table>', '<div class="table-scroll" role="region" aria-label="表格" tabindex="0"><table>')
    body = body.replace('</table>', '</table></div>')

    def image(match):
        before, name, after = match.groups()
        asset = ASSETS[name]
        width, height = struct.unpack('>II', (SOURCE / name).read_bytes()[16:24])
        return (f'<a class="figure-link" href="{asset}" target="_blank" rel="noopener">'
                f'<img{before}src="{asset}"{after} width="{width}" height="{height}" loading="lazy" decoding="async"></a>')

    return re.sub(r'<img([^>]*?)src="([^"]+)"([^>]*?)/?>', image, body)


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
    framework = json.loads((source / 'framework.json').read_text(encoding='utf-8'))
    preface, sections = markdown_sections((source / 'part-one.md').read_text(encoding='utf-8-sig'))
    slugs = [p['slug'] for g in GROUPS for p in g['pages']]
    if len(slugs) != len(set(slugs)):
        raise ValueError('Duplicate strategy reader page')
    for group in GROUPS:
        for page in group['pages']:
            if page['source'] == 'part-one':
                text = (preface if page.get('preface') else '') + sections[page['section']]
                heading = re.match(r'^#{1,2} (.+)\n', text)
                if heading is None:
                    raise ValueError('Source section must start with its original heading')
                title = heading[1]
                body = markdown.markdown(text[heading.end():], extensions=['tables', 'sane_lists', 'toc'],
                                         extension_configs={'toc': {'slugify': slugify_unicode}})
            elif page['source'] == 'framework':
                section = framework['sections'][page['section']]
                title, body = section['title'], section['html']
                if page.get('document_title'):
                    title = framework['title']
                    body = '<h2>' + escape(section['title']) + '</h2>' + body
            else:
                raise ValueError('Unknown strategy reader source')
            context = {'page': page['slug'], 'title': escape(title), 'section': escape(group['label']),
                       'site_title': escape(CONFIG['title']), 'nav': navigation(page['slug']),
                       'body': decorate(body), 'style': ASSETS['reader.css'], 'script': ASSETS['reader.js']}
            (target / (page['slug'] + '.html')).write_text(template.format_map(context), encoding='utf-8')
