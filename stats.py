"""Render public GitHub totals for the staryume profile."""
from collections import Counter
from pathlib import Path
from html import escape
from urllib.request import urlopen
import json
from datetime import date


def github(path):
    with urlopen('https://api.github.com/' + path, timeout=20) as response:
        return json.load(response)


user = github('users/staryume')
repos = [r for r in github('users/staryume/repos?per_page=100')
         if not r['fork'] and r['name'] != 'staryume']
languages = Counter()
for repo in repos:
    languages.update(github('repos/staryume/' + repo['name'] + '/languages'))
totals = [('Projects', len(repos)), ('Stars', sum(r['stargazers_count'] for r in repos)),
          ('Followers', user['followers'])]
for theme in ['light', 'dark']:
    dark = theme == 'dark'
    bg, ink, accent = ('#1d1b2b','#fafaff','#d8b4fe') if dark else ('#f2f2f2','#111119','#514bb1')

    def label(x, y, string, size=14, color=ink, align='start'):
        return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{align}">{escape(str(string))}</text>'

    def save(name, title, body):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="380" height="166" viewBox="0 0 380 166" font-family="Arial,sans-serif" font-weight="bold">'
               f'<rect width="380" height="166" rx="9" fill="{bg}"/>'
               + label(22,32,title,16,accent) + body + '</svg>\n')
        Path('assets',name+'-'+theme+'.svg').write_text(svg)

    save('stats','Public projects', ''.join(
        label(68+i*121,96,n,37,ink,'middle') + label(68+i*121,125,s,14,accent,'middle')
        for i,(s,n) in enumerate(totals)))
    total = sum(languages.values())
    body = ''
    for i,(s,n) in enumerate(languages.most_common(4)):
        y = 62 + 27*i
        body += label(22,y,s) + label(358,y,f'{n/total:.1%}',14,ink,'end')
        for width,op in [(181,.18),(181*n/total,1)]:
            body += f'<rect x="113" y="{y-9}" width="{width:.2f}" height="8" rx="4" fill="{accent}" opacity="{op}"/>'
    save('languages','Top languages by code size',body)

readme = Path('README.md')
before, sep, after = readme.read_text().partition('Public GitHub data · ')
if sep:
    readme.write_text(before + sep + date.today().isoformat() + '</sub>' + after.split('</sub>',1)[1])
