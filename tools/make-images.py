"""Tạo mọi ảnh của trang vào src/img/ (đã commit). Chỉ chạy lại khi đổi hình gốc.
uv run --with pillow python tools/make-images.py [tên ảnh ...]
Hình gốc nằm ngoài repo: bản render nền trong suốt ở site-render/, ảnh game và logo ở /home/pc/assets."""
import json, pathlib, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
A = pathlib.Path('/home/pc/assets'); G = A / 'dress-up-studio'; R = A / 'dress-up-studio-store/site-render'; SHOT = A / 'dress-up-studio-ios/appstore'
OUT = pathlib.Path(__file__).parent.parent / 'src/img'; OUT.mkdir(parents=True, exist_ok=True)
META = OUT / 'images.json'; meta = json.loads(META.read_text()) if META.exists() else {}
only = set(sys.argv[1:]); LANGS = ['en', 'vi', 'es', 'pt-BR', 'fr', 'ja', 'ko', 'zh-Hans']


def trim(im, pad=6):
    x0, y0, x1, y1 = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    return im.crop((max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, im.width), min(y1 + pad, im.height)))


def put(name, make, widths, q=62):
    if only and name not in only: return
    im = make(); widths = sorted({min(w, im.width) for w in widths})
    for w in widths:
        s = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        s.save(OUT / f'{name}-{w}.avif', quality=q, speed=4); s.save(OUT / f'{name}-{w}.webp', quality=q + 18, method=6)
    meta[name] = dict(w=im.width, h=im.height, widths=widths); print(name, im.size, widths, [round((OUT / f'{name}-{w}.avif').stat().st_size / 1024) for w in widths], 'KB')


rgba = lambda p: Image.open(p).convert('RGBA')


def room():
    """Căn phòng trong ảnh game, bỏ nền hồng và nút bấm quanh nó."""
    im = Image.open(SHOT / 'en/ipad/05-room.png').convert('RGB').crop((330, 60, 2430, 1500)); d = ImageDraw.Draw(im); bg = im.getpixel((12, 700))
    for box in ((0, 0, 262, 120), (1895, 0, 2100, 150), (2030, 1270, 2100, 1440)): d.rectangle(box, fill=bg)
    f = im.copy()
    for xy in ((3, 3), (2096, 3), (3, 1436), (2096, 1436)): ImageDraw.floodfill(f, xy, (0, 255, 0), thresh=14)
    m = ImageChops.difference(f, Image.new('RGB', f.size, (0, 255, 0))).convert('L').point(lambda v: 255 if v else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    im.putalpha(m); return trim(im)


def night(): return Image.open(R / 'night.png').convert('RGB')
def makeup(): return Image.open(SHOT / 'en/ipad/02-makeup.png').convert('RGB').crop((610, 70, 2090, 1470))


put('bibi', lambda: trim(rgba(R / 'bhero.png')), [260, 400, 560, 860]); put('mai', lambda: trim(rgba(R / 'mai.png')), [240, 360, 520, 800])
for n in ('mochi', 'suri', 'bo'): put(n, lambda: trim(rgba(R / f'{n}.png')), [130, 220, 360, 560])
W = ['bprincess', 'bfairy', 'bstar', 'bfarm', 'bjean', 'brain']
for n, t in zip(W, ['dress_01', 'dress_06', 'dress_02', 'dress_07', 'dress_04', 'top_02']):
    put(n, lambda: rgba(R / f'{n}.png'), [300, 460, 680]); put('t-' + n, lambda: trim(rgba(G / f'thumbnails/{t}.png'), 2), [90, 180])
put('stylish', lambda: trim(rgba(R / 'bacc.png')), [260, 400, 620])
for n in ('extra_01', 'extra_02', 'extra_03', 'extra_04', 'extra_05', 'extra_06', 'head_01', 'head_02', 'head_03', 'head_04'): put('a-' + n, lambda: trim(rgba(G / f'thumbnails/{n}.png'), 2), [120, 240])
put('makeup', makeup, [420, 720, 1080, 1480], 55); put('room', room, [480, 820, 1300, 2000], 55); put('night', night, [480, 800, 1055], 60)
for l in LANGS:
    put(f'ipad-{l}', lambda: Image.open(SHOT / l / 'ipad/01-dress.png').convert('RGB'), [420, 760, 1200], 52); put(f'iphone-{l}', lambda: Image.open(SHOT / l / 'iphone/02-makeup.png').convert('RGB'), [180, 320, 480], 52)
put('logo', lambda: trim(rgba(G / 'brand/logo-doc.png')), [220, 340, 520, 800], 66); put('logo-wide', lambda: trim(rgba(G / 'brand/logo-ngang.png')), [180, 360, 540], 66)
if not only or 'dance' in only:
    F = [rgba(p) for p in sorted((R / 'dance').glob('e*.png'))]; box = None
    for f in F: b = f.getchannel('A').getbbox(); box = b if not box else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    F = [f.crop(box) for f in F]; F = [f.resize((440, round(f.height * 440 / f.width)), Image.LANCZOS) for f in F]
    F[0].save(OUT / 'dance.webp', save_all=True, append_images=F[1:], duration=83, loop=0, quality=66, method=6, minimize_size=True, disposal=2); F[0].save(OUT / 'dance.avif', save_all=True, append_images=F[1:], duration=83, quality=52, speed=5); put_h = F[0].height
    only.add('dance-still') if only else None; put('dance-still', lambda: F[10], [220, 440]); meta['dance'] = dict(w=440, h=put_h); print('dance', *((OUT / f'dance.{x}').stat().st_size >> 10 for x in ('avif', 'webp')), 'KB')
if not only or 'og' in only:
    og = Image.new('RGB', (1200, 630), '#6a48d7'); d = ImageDraw.Draw(og); glow = Image.new('L', (1200, 630)); ImageDraw.Draw(glow).ellipse((420, -160, 1320, 620), fill=120); og.paste(Image.new('RGB', og.size, '#9a7bf0'), (0, 0), glow.filter(ImageFilter.GaussianBlur(120)))
    d.ellipse((-500, 500, 1700, 2700), fill='#4cc3ea'); d.ellipse((160, 545, 420, 625), fill='#7ed67f'); d.ellipse((900, 560, 1300, 700), fill='#7ed67f')
    def add(im, h, x, y): im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS); og.paste(im, (x, y), im)
    L = trim(rgba(G / 'brand/logo-doc.png')); add(L, 385, 26, 55)
    add(trim(rgba(R / 'mai.png')), 500, 905, 42); add(trim(rgba(R / 'bhero.png')), 555, 620, 25); add(trim(rgba(R / 'mochi.png')), 170, 520, 425); add(trim(rgba(R / 'suri.png')), 190, 1085, 420); og.save(OUT / 'og.jpg', quality=88, optimize=True)
if not only or 'icons' in only:
    ic = Image.open(G / 'brand/icon-1024.png').convert('RGB')
    for n, s in (('icon-192.png', 192), ('icon-512.png', 512), ('apple-touch-icon.png', 180)): ic.resize((s, s), Image.LANCZOS).quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(OUT / n, optimize=True)
    face = ic.crop((90, 70, 954, 934)); face.save(OUT / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
META.write_text(json.dumps(meta, indent=0, sort_keys=True))
