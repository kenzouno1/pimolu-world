"""Kiểm dist/: link gãy, hreflang hai chiều, canonical, một h1, JSON-LD, sitemap. Chạy sau build: python3 tools/check.py"""
import html.parser, json, pathlib, re, sys
D = pathlib.Path(__file__).parent.parent / 'dist'; SITE = json.loads((D.parent / 'content/config.json').read_text())['site_url'].rstrip('/'); bad = []
def file(u): u = u.split('#')[0].split('?')[0]; return D / (u[1:] + 'index.html' if u.endswith('/') else u[1:]) if (D / u[1:]).is_file() or u.endswith('/') else D / (u[1:] + '.html')
class P(html.parser.HTMLParser):
    def __init__(s): super().__init__(); s.urls, s.alt, s.canon, s.h, s.ld, s.in_ld, s.ids, s.noalt, s.lang = [], {}, '', [], [], False, [], 0, ''
    def handle_starttag(s, t, a):
        a = dict(a); s.lang = a.get('lang') if t == 'html' else s.lang; s.ids += [a['id']] if 'id' in a else []; s.in_ld = t == 'script' and a.get('type') == 'application/ld+json'
        if t[0] == 'h' and t[1:].isdigit(): s.h.append(int(t[1:]))
        if t == 'img' and not ('alt' in a and 'width' in a and 'height' in a): s.noalt += 1
        if t == 'link' and a.get('rel') == 'alternate': s.alt[a['hreflang']] = a['href']
        elif t == 'link' and a.get('rel') == 'canonical': s.canon = a['href']
        s.urls += [a[k] for k in ('href', 'src') if k in a] + [x.split()[0] for x in a.get('srcset', '').split(',') if x.strip()] + ([a['content']] if a.get('property') == 'og:image' else [])
    def handle_data(s, d):
        if s.in_ld: s.ld.append(json.loads(d)); s.in_ld = False
pages = {}
for f in sorted(D.rglob('*.html')): pages[f] = p = P(); p.feed(f.read_text('utf-8'))
for f, p in pages.items():
    n = str(f.relative_to(D))
    for u in p.urls:
        v = u[len(SITE):] if u.startswith(SITE) else u
        if v.startswith('/'): bad += [] if file(v).is_file() else [(n, 'gãy', u)]
        elif not v.startswith('mailto:'): bad.append((n, 'link ngoài', u))
        if v.endswith('.html'): bad.append((n, 'link còn đuôi .html', u))
    if p.h.count(1) != 1 or any(b - a > 1 for a, b in zip(p.h, p.h[1:])): bad.append((n, 'heading', p.h))
    if p.noalt or len(set(p.ids)) != len(p.ids): bad.append((n, 'ảnh thiếu alt/cỡ hoặc id trùng'))
    if n == '404.html': continue
    if len(p.alt) != 9 or p.alt['x-default'] != p.alt['en'] or p.alt[p.lang] != p.canon: bad.append((n, 'hreflang', p.lang))
    for u in p.alt.values():
        if pages[file(u[len(SITE):])].alt != p.alt: bad.append((n, 'hreflang không hai chiều', u))
    if p.ld and {x['@type'] for x in p.ld[0]['@graph']} != {'MobileApplication', 'WebPage', 'FAQPage'}: bad.append((n, 'JSON-LD'))
locs = re.findall(r'<loc>(.*?)</loc>', (D / 'sitemap.xml').read_text()); canon = {p.canon for p in pages.values() if p.canon}
if set(locs) != canon: bad.append(('sitemap', set(locs) ^ canon))
print(len(pages), 'trang', sum(len(p.urls) for p in pages.values()), 'link', sum(bool(p.ld) for p in pages.values()), 'JSON-LD;', 'ĐẠT' if not bad else 'LỖI', *bad, sep='\n' if bad else ' '); sys.exit(bool(bad))
