#!/usr/bin/env python3
"""Build index.html from cards.json (bite-size lesson cards) + questions.json + glossary -> one self-contained game page."""
import json, re, pathlib, hashlib
ROOT = pathlib.Path(__file__).parent
cards = json.loads((ROOT / 'cards.json').read_text())
qs = json.loads((ROOT / 'questions.json').read_text())
levels = [{'id': k, 'title': v['title'], 'icon': v['icon'], 'cards': v['cards'], 'qs': qs[k]} for k, v in cards.items()]
# glossary -> flashcards
gl = []
for line in (ROOT / 'lessons' / '09-glossary.md').read_text().splitlines():
    m = re.match(r'\|\s*\*\*(.+?)\*\*\s*\|\s*(.+?)\s*\|\s*$', line)
    if m: gl.append([m.group(1), re.sub(r'`([^`]*)`', r'\1', m.group(2))])
# Match-up pairs from short tech rows
pairs = []
for l in levels:
    for c in l['cards']:
        if c['t'] == 'tech':
            for name, desc in c['items']:
                if len(name) <= 22 and len(desc) <= 70: pairs.append([name, desc])
data = json.dumps({'levels': levels, 'glossary': gl, 'pairs': pairs}, ensure_ascii=False).replace('</', '<\\/')
tpl = (ROOT / 'template.html').read_text()
(ROOT / 'index.html').write_text(tpl.replace('/*__DATA__*/null', data))
print('levels', len(levels), 'cards', sum(len(l['cards']) for l in levels), 'questions', sum(len(l['qs']) for l in levels), 'flashcards', len(gl), 'pairs', len(pairs))
ver = hashlib.sha256((ROOT / 'index.html').read_bytes()).hexdigest()[:10]
(ROOT / 'sw.js').write_text((ROOT / 'sw.template.js').read_text().replace('__VERSION__', ver))
print('sw version', ver)
