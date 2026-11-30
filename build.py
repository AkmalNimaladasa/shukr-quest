#!/usr/bin/env python3
"""Build index.html: lessons from the study-guide markdown + questions.json -> one self-contained game page."""
import json, re, pathlib, markdown
ROOT = pathlib.Path(__file__).parent
GUIDE = ROOT / 'lessons'
qs = json.loads((ROOT / 'questions.json').read_text())
meta = {
 '01-big-picture': ('The Big Picture', 'map'), '02-tech-stack': ('The Tech Stack', 'stack'),
 '03-backend': ('The Server', 'server'), '04-frontend': ('The Phone Side', 'phone'),
 '05-walkthroughs': ('Follow the Data', 'route'), '06-build-test-deploy': ('Build & Ship', 'rocket'),
 '07-pwa-vs-native': ('PWA vs App Store', 'store'), '08-mobile-app-roadmap': ('Road to the Stores', 'flag'),
 '11-launch-day': ('Launch Day', 'rocket'),
}
md = lambda t: markdown.markdown(t, extensions=['tables', 'fenced_code'])
levels = []
for key, (title, icon) in meta.items():
    src = (GUIDE / f'{key}.md').read_text()
    src = re.sub(r'^# .*\n', '', src, count=1)
    parts = re.split(r'(?m)^(?=## )', src)
    intro, secs = parts[0].strip(), parts[1:]
    pages = []
    for i, sec in enumerate(secs):
        h = md(sec)
        if i == 0 and intro: h = md(intro) + h
        pages.append(h)
    if not pages: pages = [md(src)]
    levels.append({'id': key, 'title': title, 'icon': icon, 'pages': pages, 'qs': qs[key]})
# glossary -> flashcards
gl = []
for line in (GUIDE / '09-glossary.md').read_text().splitlines():
    m = re.match(r'\|\s*\*\*(.+?)\*\*\s*\|\s*(.+?)\s*\|\s*$', line)
    if m: gl.append([m.group(1), re.sub(r'`([^`]*)`', r'\1', m.group(2))])
data = json.dumps({'levels': levels, 'glossary': gl}, ensure_ascii=False).replace('</', '<\\/')
tpl = (ROOT / 'template.html').read_text()
(ROOT / 'index.html').write_text(tpl.replace('/*__DATA__*/null', data))
print('levels', len(levels), 'questions', sum(len(l['qs']) for l in levels), 'flashcards', len(gl))
import hashlib
ver = hashlib.sha256((ROOT / 'index.html').read_bytes()).hexdigest()[:10]
(ROOT / 'sw.js').write_text((ROOT / 'sw.template.js').read_text().replace('__VERSION__', ver))
print('sw version', ver)
