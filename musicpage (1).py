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
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0;
  background:#0e0e12;
  color:#eee;
  font:16px/1.5 system-ui,-apple-system,sans-serif;
  min-height:100vh;
}
.menu-toggle{
  position:fixed;top:16px;left:16px;z-index:1001;
  width:44px;height:44px;border:0;border-radius:10px;
  background:#1e1e28;color:#eee;cursor:pointer;
  display:flex;align-items:center;justify-content:center;
  box-shadow:0 2px 12px rgba(0,0,0,.4);
  transition:background .2s,transform .2s;
}
.menu-toggle:hover{background:#2a2a36}
.menu-toggle:active{transform:scale(.95)}
.menu-toggle svg{width:22px;height:22px}
.sidebar{
  position:fixed;top:0;left:0;width:240px;height:100vh;
  background:#16161d;border-right:1px solid #2a2a36;z-index:1000;
  display:flex;flex-direction:column;
  transform:translateX(-100%);
  transition:transform .28s cubic-bezier(.4,0,.2,1);
  overflow:hidden;
}
.sidebar.open{transform:translateX(0)}
.sidebar-header{padding:20px 20px 12px;border-bottom:1px solid #2a2a36;flex-shrink:0}
.sidebar-header h1{margin:0;font-size:1.35rem;font-weight:650;letter-spacing:-.02em}
.sidebar-header p{margin:4px 0 0;font-size:.8rem;opacity:.55}
.sidebar-nav{flex:1;overflow-y:auto;padding:12px 10px 24px;scrollbar-width:thin;scrollbar-color:#333 transparent}
.sidebar-nav a{
  display:block;padding:10px 14px;margin:2px 0;color:#bbb;
  text-decoration:none;border-radius:8px;font-size:.95rem;font-weight:500;
  transition:background .15s,color .15s;
}
.sidebar-nav a:hover{background:#22222c;color:#fff}
.sidebar-nav a.active{
  background:linear-gradient(135deg,#3b3b55,#2a2a40);color:#fff;
  box-shadow:inset 0 0 0 1px #4a4a6a;
}
.overlay{
  position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:999;
  opacity:0;visibility:hidden;transition:opacity .25s,visibility .25s;
}
.overlay.show{opacity:1;visibility:visible}
.main{margin-left:0;transition:margin-left .28s cubic-bezier(.4,0,.2,1);min-height:100vh}
@media (min-width:900px){
  .sidebar{transform:translateX(0)}
  .main{margin-left:240px}
  .menu-toggle{display:none}
  .overlay{display:none !important}
}
header.page-header{padding:28px 24px 8px;max-width:1100px;margin:0 auto}
header.page-header h1{margin:0 0 4px;font-size:1.85rem;font-weight:650}
header.page-header p{margin:0;opacity:.6;font-size:.95rem}
section{max-width:1100px;margin:0 auto;padding:24px 20px 40px;scroll-margin-top:20px}
section h2{margin:0 0 16px;padding-bottom:8px;border-bottom:1px solid #2e2e3a;font-size:1.35rem;font-weight:600}
.grid{display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));align-items:start}
.album{background:#1a1a22;border-radius:14px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,.25);transition:transform .2s,box-shadow .2s}
.album:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(0,0,0,.35)}
.cover{padding:16px 18px;background:linear-gradient(135deg,hsl(var(--h),55%,36%),hsl(var(--h),50%,16%))}
.cover h3{margin:0;font-size:1.08rem;line-height:1.3;font-weight:600}
.cover p{margin:5px 0 0;opacity:.8;font-size:.88rem}
ol{margin:0;padding:10px 16px 14px 44px}
li{padding:5px 0;border-bottom:1px solid #262630;font-size:.92rem}
li:last-child{border:0}
li::marker{color:#777;font-size:.82rem}
@media (max-width:899px){header.page-header{padding-top:72px}}
"""

JS = """
(function() {
  const sidebar = document.getElementById('sidebar');
  const toggle = document.getElementById('menuToggle');
  const overlay = document.getElementById('overlay');
  const links = document.querySelectorAll('.nav-link');
  const sections = document.querySelectorAll('section[id]');

  function openSidebar() {
    sidebar.classList.add('open');
    overlay.classList.add('show');
    toggle.setAttribute('aria-expanded', 'true');
  }
  function closeSidebar() {
    sidebar.classList.remove('open');
    overlay.classList.remove('show');
    toggle.setAttribute('aria-expanded', 'false');
  }
  function toggleSidebar() {
    if (sidebar.classList.contains('open')) closeSidebar();
    else openSidebar();
  }

  toggle.addEventListener('click', toggleSidebar);
  overlay.addEventListener('click', closeSidebar);

  links.forEach(link => {
    link.addEventListener('click', () => {
      if (window.innerWidth < 900) closeSidebar();
    });
  });

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const id = entry.target.id;
        links.forEach(a => {
          a.classList.toggle('active', a.dataset.disc === id);
        });
      }
    });
  }, { rootMargin: '-20% 0px -60% 0px', threshold: 0 });

  sections.forEach(sec => observer.observe(sec));

  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('sw.js').catch(() => {});
  }
})();
"""

order = sorted(discs, key=lambda d: int(d[1:]))
total_albums = sum(len(discs[d]) for d in order)

out = [
    '<!doctype html>',
    '<html lang="en">',
    '<head>',
    '<meta charset="utf-8">',
    '<meta name="viewport" content="width=device-width,initial-scale=1">',
    f'<title>My CDs</title>',
    f'<style>{CSS}</style>',
    '</head>',
    '<body>',
    '',
    '<button class="menu-toggle" id="menuToggle" aria-label="Toggle disc navigation" aria-expanded="false">',
    '  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">',
    '    <path d="M4 7h16M4 12h16M4 17h16"/>',
    '  </svg>',
    '</button>',
    '',
    '<div class="overlay" id="overlay"></div>',
    '',
    '<aside class="sidebar" id="sidebar">',
    '  <div class="sidebar-header">',
    '    <h1>My CDs</h1>',
    f'    <p>{len(order)} discs · Collection</p>',
    '  </div>',
    '  <nav class="sidebar-nav" id="sidebarNav">',
]

for d in order:
    out.append(f'      <a href="#{d}" class="nav-link" data-disc="{d}">Disc {d[1:]}</a>')

out += [
    '  </nav>',
    '</aside>',
    '',
    '<div class="main">',
    '  <header class="page-header">',
    '    <h1>My CDs</h1>',
    '    <p>Browse by disc using the side menu</p>',
    '  </header>',
    '',
]

n = 0
for d in order:
    out.append(f'<section id="{d}"><h2>Disc {d[1:]}</h2><div class="grid">')
    for folder in sorted(discs[d]):
        songs = sorted(discs[d][folder], key=track)
        album = common(songs, 'Album', folder)
        artist = common(songs, 'Artist', '')
        if artist.isupper():
            artist = artist.title()
        out.append(
            f'<div class="album" style="--h:{n * 47 % 360}">'
            f'<div class="cover">'
            f'<h3>{html.escape(album)}</h3>'
            f'<p>{html.escape(artist)} · {len(songs)} songs</p>'
            f'</div><ol>'
        )
        for s in songs:
            title = s['Title'] or s['SourceFile'].split('/')[-1][:-4].split(' ', 1)[1]
            out.append(f'<li value="{track(s)}">{html.escape(title)}</li>')
        out.append('</ol></div>')
        n += 1
    out.append('</div></section>')

out += [
    '</div>',
    '',
    f'<script>{JS}</script>',
    '</body>',
    '</html>',
]

open('index.html', 'w', encoding='utf-8').write('\n'.join(out))
print('Wrote index.html with', len(rows), 'songs across', len(order), 'discs')
