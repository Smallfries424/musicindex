import csv, html, os, collections

rows = list(csv.DictReader(open(os.path.expanduser('~/cds-songs.csv'), encoding='utf-8-sig')))

def track(r):
    name = r['SourceFile'].split('/')[-1]
    return int((r['Track'] or name).split('/')[0].split()[0])

discs = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    d, folder = r['SourceFile'].split('/')[-3:-1]
    discs[d][folder].append(r)

def common(songs, field, fallback):
    values = collections.Counter(s[field] for s in songs if s[field])
    return values.most_common(1)[0][0] if values else fallback

CSS = """
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:#101014;color:#eee;font:16px/1.5 system-ui,sans-serif}
header{padding:28px 16px 8px;max-width:960px;margin:auto}
h1{margin:0 0 12px;font-size:2rem}
nav{display:flex;flex-wrap:wrap;gap:8px}
nav a{color:#eee;text-decoration:none;background:#22222a;padding:6px 14px;border-radius:99px}
section{max-width:960px;margin:auto;padding:20px 16px}
h2{margin:0 0 12px;border-bottom:1px solid #333;padding-bottom:6px}
.grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));align-items:start}
.album{background:#1a1a21;border-radius:14px;overflow:hidden}
.cover{padding:16px;background:linear-gradient(135deg,hsl(var(--h),60%,38%),hsl(var(--h),55%,18%))}
.cover h3{margin:0;font-size:1.1rem;line-height:1.3}
.cover p{margin:4px 0 0;opacity:.8;font-size:.9rem}
ol{margin:0;padding:10px 16px 14px 44px}
li{padding:4px 0;border-bottom:1px solid #26262f}
li:last-child{border:0}
li::marker{color:#888;font-size:.85rem}
"""

order = sorted(discs, key=lambda d: int(d[1:]))
out = ['<!doctype html><html lang="en"><meta charset="utf-8">',
       '<meta name="viewport" content="width=device-width,initial-scale=1">',
       f'<title>My CDs</title><style>{CSS}</style>',
       '<header><h1>My CDs</h1><nav>',
       ''.join(f'<a href="#{d}">{d}</a>' for d in order), '</nav></header>']

n = 0
for d in order:
    out.append(f'<section id="{d}"><h2>Disc {d[1:]}</h2><div class="grid">')
    for folder in sorted(discs[d]):
        songs = sorted(discs[d][folder], key=track)
        album = common(songs, 'Album', folder)
        artist = common(songs, 'Artist', '')
        if artist.isupper(): artist = artist.title()
        out.append(f'<div class="album" style="--h:{n * 47 % 360}"><div class="cover">'
                   f'<h3>{html.escape(album)}</h3><p>{html.escape(artist)} · {len(songs)} songs</p></div><ol>')
        for s in songs:
            title = s['Title'] or s['SourceFile'].split('/')[-1][:-4].split(' ', 1)[1]
            out.append(f'<li value="{track(s)}">{html.escape(title)}</li>')
        out.append('</ol></div>')
        n += 1
    out.append('</div></section>')

open('index.html', 'w', encoding='utf-8').write('\n'.join(out))
print('Wrote index.html with', len(rows), 'songs')
