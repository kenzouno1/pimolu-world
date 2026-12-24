"""Sinh trang giới thiệu Pimolu World vào dist/. Chỉ cần Python 3.9+, không cài thêm gì.
Chạy: python3 build.py            Sửa chữ: content/*.json. Có link App Store: điền app_store_url trong content/config.json."""
import hashlib, html, json, pathlib, re, shutil
ROOT = pathlib.Path(__file__).parent; SRC, DIST = ROOT / 'src', ROOT / 'dist'
CFG, PAGES, LISTING = (json.loads((ROOT / f'content/{n}.json').read_text('utf-8')) for n in ('config', 'pages', 'listing'))
SITE = CFG['site_url'].rstrip('/'); STORE = CFG['app_store_url'].strip(); APP_ID = re.search(r'/id(\d+)', STORE).group(1) if STORE else ''
EMAIL = 'datnt37@gmail.com'
# mã tiếng: đường dẫn, tên, khoá trong listing.json, og:locale
LANGS = {'en': ('/', 'English', 'en-US', 'en_US'), 'vi': ('/vi/', 'Tiếng Việt', 'vi', 'vi_VN'), 'es': ('/es/', 'Español', 'es-ES', 'es_ES'), 'pt-BR': ('/pt-br/', 'Português', 'pt-BR', 'pt_BR'),
         'fr': ('/fr/', 'Français', 'fr-FR', 'fr_FR'), 'ja': ('/ja/', '日本語', 'ja', 'ja_JP'), 'ko': ('/ko/', '한국어', 'ko', 'ko_KR'), 'zh-Hans': ('/zh-hans/', '简体中文', 'zh-Hans', 'zh_CN')}
IMG = json.loads((SRC / 'img/images.json').read_text()); FEATURES = ['dress', 'makeup', 'room', 'accessories', 'friends', 'dance']
LOOKS = [('bfairy', 'dress_06'), ('bprincess', 'dress_01'), ('bstar', 'dress_02'), ('bfarm', 'dress_07'), ('bjean', 'dress_04'), ('brain', 'top_02')]
EXTRAS = ['extra_03', 'head_01', 'extra_04', 'extra_02', 'head_04', 'extra_06', 'head_02', 'extra_01', 'head_03']

if DIST.exists(): shutil.rmtree(DIST)
(DIST / 'a').mkdir(parents=True); _done = {}


def asset(path):
    """Chép file vào dist/a/ kèm mã băm trong tên, trả về địa chỉ. Chỉ file được dùng mới có mặt trong dist."""
    if path not in _done:
        data = (SRC / path).read_bytes(); p = pathlib.Path(path); name = f'{p.stem}.{hashlib.sha256(data).hexdigest()[:10]}{p.suffix}'; (DIST / 'a' / name).write_bytes(data); _done[path] = '/a/' + name
    return _done[path]


def esc(s): return html.escape(s, quote=True)
def text(s): return html.escape(s, quote=False).replace('{mail}', f'<!--email_off--><a href="mailto:{EMAIL}">{EMAIL}</a><!--/email_off-->')   # chặn Cloudflare che email bằng script


def pic(name, alt, sizes, cls='', eager=False, high=False):
    m = IMG[name]; ws = m['widths']; ss = lambda x: ', '.join(f'{asset(f"img/{name}-{w}.{x}")} {w}w' for w in ws); mid = ws[len(ws) // 2]
    return (f'<picture{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}><source type="image/avif" srcset="{ss("avif")}" sizes="{sizes}"><img src="{asset(f"img/{name}-{mid}.webp")}" srcset="{ss("webp")}" sizes="{sizes}" '
            f'width="{m["w"]}" height="{m["h"]}" alt="{esc(alt)}"{"" if eager else " loading=" + chr(34) + "lazy" + chr(34)} decoding="async"{" fetchpriority=" + chr(34) + "high" + chr(34) if high else ""}></picture>')


FACE = lambda fam, f, rng='', w='400': f'@font-face{{font-family:"{fam}";src:url({asset("fonts/" + f)}) format("woff2");font-weight:{w};font-display:swap{";unicode-range:" + rng if rng else ""}}}'
uni = lambda s: ','.join(f'U+{ord(c):X}' for c in s)
css = ''.join([FACE('Baloo P', 'baloo.woff2', 'U+0-1FFF,U+2000-206F,U+20AB', '500 800'),
               FACE('Names P', 'ja-name.woff2', uni('日本語'), '500 800'), FACE('Names P', 'ko-name.woff2', uni('한국어'), '500 800'), FACE('Names P', 'zh-Hans-name.woff2', uni('简体中文'), '500 800'),
               FACE('Rounded P', 'ja-display.woff2', w='400 800'), FACE('Rounded P Text', 'ja-text.woff2', w='400 800'), FACE('Jua P', 'ko-display.woff2', w='400 800'), FACE('Dodum P', 'ko-text.woff2', w='400 800'), FACE('KuaiLe P', 'zh-Hans-display.woff2', w='400 800'), FACE('Noto P', 'zh-Hans-text.woff2', w='400 800')]) + (SRC / 'site.css').read_text('utf-8')
css = re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', css, flags=re.S)); CSS_URL = f'/a/site.{hashlib.sha256(css.encode()).hexdigest()[:10]}.css'; (DIST / CSS_URL[1:]).write_text(css, 'utf-8')
CLOCK = '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="m12 1.8 3 6.4 7 .9-5.1 4.8 1.3 6.9-6.2-3.4-6.2 3.4 1.3-6.9L2 9.1l7-.9z"/></svg>'
GLOBE = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/></svg>'
ICON = lambda c, d: f'<svg width="44" height="44" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="22" fill="{c}"/><g fill="none" stroke="#34185c" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">{d}</g></svg>'
PROMISE = [ICON('#ff9cc6', '<path d="M12 19v7h5l9 5V14l-9 5zM31 18l5 9M36 18l-5 9"/>'), ICON('#8fdd86', '<path d="M22 10l11 4v8c0 7-5 11-11 13-6-2-11-6-11-13v-8zM17 22l4 4 7-8"/>'),
           ICON('#79cdf4', '<path d="M11 19c7-6 15-6 22 0M16 25c4-3 8-3 12 0M22 31h0M12 33l20-22"/>'), ICON('#ffcd45', '<path d="M11 13h22v15H22l-6 5v-5h-5zM17 20.5h10"/>'), ICON('#ff8f66', '<path d="M14 21h16v11H14zM17 21v-4a5 5 0 0 1 10 0v4M22 26v2"/>')]


def url(lang, page=''): return LANGS[lang][0] + page
def cta(p): return f'<a class="cta" href="{esc(STORE)}">{CLOCK}{text(p["home"]["get"])}</a>' if STORE else f'<span class="cta">{CLOCK}{text(p["home"]["soon"])}</span>'


def lang_links(lang, page='', ids=False):
    return ''.join(f'<li><a href="{url(l, page)}" hreflang="{l}" lang="{l}"{f" id={chr(34)}{l}{chr(34)}" if ids else ""}{" aria-current=" + chr(34) + "page" + chr(34) if l == lang else ""}>{v[1]}</a></li>' for l, v in LANGS.items())


def bar(lang, page='', pause=False):
    x = PAGES[lang]['extra']
    p = f'<label class="pause"><input type="checkbox" id="still"><span class="sr">{text(x["pause"])}</span><svg class="halt" width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg><svg class="go" width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M7 4l13 8-13 8z"/></svg></label>' if pause else ''
    return f'<header class="bar">{p}<details class="lang"><summary>{GLOBE}<span class="sr">{text(x["language"])}: </span>{LANGS[lang][1]}</summary><ul>{lang_links(lang, page)}</ul></details></header>'


def page(lang, path, title, desc, body, data=None, script='', index=True, alts=True):
    here = SITE + url(lang, path); og = SITE + asset('img/og.jpg'); extra = {'ja': ['ja-display'], 'ko': ['ko-display'], 'zh-Hans': ['zh-Hans-display']}.get(lang, [])
    head = [f'<title>{text(title)}</title>', f'<meta name="description" content="{esc(desc)}">']
    if index:
        head += [f'<link rel="canonical" href="{here}">'] + [f'<link rel="alternate" hreflang="{l}" href="{SITE}{url(l, path)}">' for l in LANGS] + [f'<link rel="alternate" hreflang="x-default" href="{SITE}{url("en", path)}">']
        for k, v in [('og:type', 'website'), ('og:site_name', 'Pimolu World'), ('og:title', title), ('og:description', desc), ('og:url', here), ('og:locale', LANGS[lang][3]), ('og:image', og), ('og:image:width', '1200'), ('og:image:height', '630'), ('og:image:alt', 'Pimolu World: Bibi, Mai, Mochi, Suri')]: head.append(f'<meta property="{k}" content="{esc(v)}">')
        head += [f'<meta property="og:locale:alternate" content="{v[3]}">' for l, v in LANGS.items() if l != lang] + [f'<meta name="twitter:{k}" content="{esc(v)}">' for k, v in (('card', 'summary_large_image'), ('title', title), ('description', desc), ('image', og))]
    else: head.append('<meta name="robots" content="noindex">')
    if APP_ID: head.append(f'<meta name="apple-itunes-app" content="app-id={APP_ID}">')
    head += [f'<link rel="stylesheet" href="{CSS_URL}">'] + [f'<link rel="preload" href="{asset(f"fonts/{f}.woff2")}" as="font" type="font/woff2" crossorigin>' for f in ['baloo', *extra]]
    head += ['<link rel="icon" href="/favicon.ico" sizes="48x48">', '<link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">', '<link rel="apple-touch-icon" href="/apple-touch-icon.png">', '<link rel="manifest" href="/site.webmanifest">', '<meta name="theme-color" content="#6a48d7">']
    if data: head.append('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('<', '\\u003c') + '</script>')
    if script: head.append(f'<script defer src="{asset(script)}"></script>')
    return f'<!doctype html>\n<html lang="{lang}">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n' + '\n'.join(head) + f'\n</head>\n<body>\n{body}\n</body>\n</html>\n'


def footer(lang, page=''):
    p = PAGES[lang]
    return (f'<footer><div class="in"><a href="{url(lang)}">{pic("logo-wide", "Pimolu World", "(min-width:600px) 480px, 80vw", "logo")}</a>{cta(p) if page == "" else ""}'
            f'<nav aria-label="{esc(p["extra"]["language"])}"><ul>{lang_links(lang, "" if page == "404" else page)}</ul></nav><nav aria-label="Pimolu World"><ul><li><a href="{url(lang, "privacy")}">{text(p["privacy"]["title"])}</a></li><li><a href="{url(lang, "support")}">{text(p["support"]["title"])}</a></li></ul></nav></div></footer>')


def home(lang):
    p = PAGES[lang]; h, x = p['home'], p['extra']; F = h['features']; alt = x['alt']; L = LISTING[LANGS[lang][2]]; copy = lambda k: f'<div class="copy"><h2>{text(F[k][0])}</h2><p>{text(F[k][1])}</p></div>'
    n = lambda i: f'o{i + 1}'
    radios = ''.join(f'<input type="radio" name="look" id="{n(i)}" aria-label="{esc(p["outfits"][o])}"{" checked" if i == 0 else ""}>' for i, (_, o) in enumerate(LOOKS))
    rack = ''.join(f'<label for="{n(i)}">{pic("t-" + r, "", "110px")}</label>' for i, (r, _) in enumerate(LOOKS))
    looks = ''.join(f'<figure class="look l{i + 1}">{pic(r, "Bibi: " + p["outfits"][o], "(min-width:700px) 420px, 80vw")}<figcaption class="name" aria-hidden="true">{text(p["outfits"][o])}</figcaption></figure>' for i, (r, o) in enumerate(LOOKS))
    pile = ''.join(pic('a-' + e, '', '(min-width:1080px) 160px, 20vw') for e in EXTRAS)
    still = IMG['dance-still']; d = IMG['dance']
    dancer = (f'<picture class="live"><source media="(prefers-reduced-motion: reduce)" type="image/avif" srcset="{asset("img/dance-still-440.avif")}"><source type="image/avif" srcset="{asset("img/dance.avif")}"><img src="{asset("img/dance.webp")}" width="{d["w"]}" height="{d["h"]}" alt="{esc(alt["dance"])}" loading="lazy" decoding="async"></picture>'
              + pic('dance-still', alt['dance'], '(min-width:700px) 460px, 90vw', 'still'))
    promise = ''.join(f'<li>{i}<span>{text(t)}</span></li>' for i, t in zip(PROMISE, h['parents']['points']))
    sup = p['support']['sections']; qa = x['q'] + [sup[3], sup[6]]
    body = f'''{bar(lang, pause=True)}
<main>
<section class="hero"><i class="star a"></i><i class="star b"></i><i class="star c"></i><i class="star d"></i><div class="in">
{pic("logo", "Pimolu World", "(min-width:1080px) 440px, (min-width:700px) 380px, 60vw", "logo", eager=True)}
<div class="say"><h1>{text(h["h1"])}</h1>{cta(p)}</div>
<div class="stage">{pic("bibi", alt["bibi"], "(min-width:1080px) 364px, (min-width:700px) 322px, 47vw", "bibi", eager=True, high=True)}{pic("mai", alt["mai"], "(min-width:1080px) 322px, (min-width:700px) 285px, 41vw", "mai", eager=True)}{pic("mochi", "", "(min-width:700px) 170px, 23vw", "mochi", eager=True)}{pic("bo", "", "(min-width:700px) 170px, 23vw", "bo", eager=True)}{pic("suri", "", "(min-width:700px) 145px, 19vw", "suri", eager=True)}</div>
<p class="lead">{text(h["lead"])}</p></div><div class="planet"><img src="{asset("img/planet.svg")}" width="2000" height="2000" alt=""></div></section>
<section class="dress"><div class="in wardrobe" role="group" aria-label="{esc(x["pick"])}">{radios}{copy("dress")}<div class="rack">{rack}</div><div class="looks">{looks}</div></div></section>
<section class="makeup"><div class="in"><div class="mirror">{pic("makeup", alt["makeup"], "(min-width:700px) 54vw, 88vw")}</div>{copy("makeup")}</div></section>
<section class="room">{copy("room")}{pic("room", alt["room"], "(min-width:1300px) 1240px, 98vw")}</section>
<section class="extras"><div class="in">{copy("accessories")}<div class="pile" aria-hidden="true">{pile}</div><div class="bust">{pic("stylish", alt["stylish"], "(min-width:1160px) 580px, (min-width:700px) 50vw, 86vw")}</div></div></section>
<section class="friends"><div class="in">{copy("friends")}<ul class="trio">{"".join(f'<li>{pic(k, alt[k], "(min-width:700px) 40vw, 70vw")}<h3 class="name">{text(t)}</h3></li>' for k, t in zip(("mochi", "suri", "bo"), x["friends"]))}</ul></div></section>
<section class="dance"><div class="confetti"></div><div class="in"><div class="floor">{dancer}</div>{copy("dance")}</div></section>
<section class="bed">{pic("night", alt["night"], "(min-width:700px) 68vw, 100vw")}<div class="copy"><h2>{text(h["sleep"][0])}</h2><p>{text(h["sleep"][1])}</p></div></section>
<section class="parents"><div class="in"><div class="hands"><div class="devices">{pic(f"ipad-{lang}", alt["ipad"], "(min-width:1320px) 740px, (min-width:700px) 54vw, 90vw")}{pic(f"iphone-{lang}", alt["iphone"], "(min-width:700px) 12vw, 20vw", "phone")}</div><div class="copy"><h2>{text(x["hands"][0])}</h2><p>{text(x["hands"][1])}</p></div></div>
<div class="promise"><div><h2>{text(h["parents"]["title"])}</h2><p class="links"><a href="{url(lang, "privacy")}">{text(p["privacy"]["title"])}</a><a href="{url(lang, "support")}">{text(p["support"]["title"])}</a></p></div><ul>{promise}</ul></div></div></section>
<section class="faq"><div class="in"><h2>{text(x["faq"])}</h2><dl>{"".join(f"<div><dt>{text(q)}</dt><dd>{text(a)}</dd></div>" for q, a in qa)}</dl></div></section>
</main>
{footer(lang)}'''
    app = {'@type': 'MobileApplication', '@id': SITE + '/#app', 'name': 'Pimolu World', 'alternateName': L['name'], 'description': h['lead'], 'url': SITE + url(lang), 'operatingSystem': 'iOS 15.0 or later', 'applicationCategory': 'GameApplication', 'availableOnDevice': 'iPhone, iPad', 'softwareVersion': '1.0', 'inLanguage': list(LANGS),
           'image': SITE + '/icon-512.png', 'screenshot': [SITE + asset(f'img/ipad-{lang}-1200.webp'), SITE + asset(f'img/iphone-{lang}-480.webp')], 'featureList': [F[k][0] for k in FEATURES] + [h['sleep'][0]], 'audience': {'@type': 'PeopleAudience', 'suggestedMinAge': 6, 'suggestedMaxAge': 8}}
    if STORE: app['downloadUrl'] = app['installUrl'] = STORE
    data = {'@context': 'https://schema.org', '@graph': [app, {'@type': 'WebPage', '@id': SITE + url(lang) + '#page', 'url': SITE + url(lang), 'name': h['h1'], 'inLanguage': lang, 'about': {'@id': SITE + '/#app'}, 'primaryImageOfPage': SITE + asset('img/og.jpg')},
                                                         {'@type': 'FAQPage', 'inLanguage': lang, 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}]}
    return page(lang, '', f'{L["name"]} | {L["subtitle"]}', h['lead'], body, data)


def doc(lang, kind):
    p = PAGES[lang]; c = p[kind]; pal = {'privacy': 'suri', 'support': 'mochi'}[kind]; other = 'support' if kind == 'privacy' else 'privacy'
    parts = ''.join(f'<div class="part"><h2>{text(t)}</h2>' + (f'<p>{text(b)}</p>' if isinstance(b, str) else '<ul class="list">' + ''.join(f'<li>{text(i)}</li>' for i in b) + '</ul>') + '</div>\n' for t, b in c['sections'])
    first = c['sections'][0][1].replace('{mail}', EMAIL); desc = f'{c["title"]}: {c["date"]}. ' + (first if kind == 'privacy' else ' / '.join(s[0] for s in c['sections'][1:5]))
    body = f'''{bar(lang, kind)}
<main><section class="doc-head"><div class="in"><div><a class="home" href="{url(lang)}">{pic("logo-wide", "Pimolu World", "220px", eager=True)}</a><h1>{text(c["title"])}</h1><p class="date">{text(c["date"])}</p></div>{pic(pal, "", "(min-width:960px) 230px, 24vw", "pal", eager=True)}</div></section>
<section class="doc"><div class="in">{parts}<p class="part links"><a href="{url(lang, other)}">{text(p[other]["title"])}</a></p>
<ul class="doc-langs">{lang_links(lang, kind, ids=True)}</ul></div></section></main>
{footer(lang, kind)}'''
    return page(lang, kind, f'{c["title"]} | Pimolu World', desc if len(desc) < 300 else desc[:297].rsplit(' ', 1)[0] + '…', body, script='legacy-hash.js')


def write(path, s): f = DIST / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, 'utf-8')


urls = []
for l in LANGS:
    d = LANGS[l][0].lstrip('/'); write(d + 'index.html', home(l)); urls.append((l, ''))
    for k in ('privacy', 'support'): write(f'{d}{k}.html', doc(l, k)); urls.append((l, k))
write('404.html', page('en', '404', 'Page not found | Pimolu World', 'This page does not exist.', f'''{bar("en")}
<main><section class="doc-head"><div class="in"><div><a class="home" href="/">{pic("logo-wide", "Pimolu World", "220px", eager=True)}</a><h1>This page is fast asleep</h1><p class="date">We could not find it. The game is waiting on the home page.</p></div>{pic("bo", "", "(min-width:960px) 230px, 24vw", "pal", eager=True)}</div></section>
<section class="doc"><div class="in"><h2>Pimolu World</h2><ul class="doc-langs">{lang_links("")}</ul></div></section></main>
{footer("en", "404")}'''.replace(' aria-current="page"', ''), index=False))
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(f'<url><loc>{SITE}{url(l, k)}</loc><lastmod>{CFG["updated"]}</lastmod>' + ''.join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{SITE}{url(b, k)}"/>' for a, b in [*((q, q) for q in LANGS), ('x-default', 'en')]) + '</url>\n' for l, k in urls) + '</urlset>\n')
write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
write('site.webmanifest', json.dumps({'name': 'Pimolu World', 'short_name': 'Pimolu World', 'description': PAGES['en']['home']['lead'], 'start_url': '/', 'display': 'browser', 'background_color': '#6a48d7', 'theme_color': '#6a48d7', 'icons': [{'src': f'/icon-{s}.png', 'sizes': f'{s}x{s}', 'type': 'image/png'} for s in (192, 512)]}, indent=1))
for f in ('favicon.ico', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png'): shutil.copy(SRC / 'img' / f, DIST / f)
write('_headers', f"""/*
  Cache-Control: public, max-age=300, must-revalidate
  Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), browsing-topics=()
  Cross-Origin-Opener-Policy: same-origin

/a/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable

https://:project.pages.dev/*
  X-Robots-Tag: noindex

https://:version.:project.pages.dev/*
  X-Robots-Tag: noindex
""")
write('_redirects', '/en / 301\n/en/ / 301\n')
print(len(urls), 'trang,', sum(1 for _ in (DIST / 'a').iterdir()), 'file có mã băm,', sum(f.stat().st_size for f in DIST.rglob('*') if f.is_file()) >> 10, 'KB, CSS', len(css) >> 10, 'KB')
