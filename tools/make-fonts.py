"""Cắt font chỉ còn những chữ trang đang dùng, ghi vào src/fonts/ (đã commit). Chạy lại khi sửa chữ trên trang ja, ko, zh-hans.
uv run --with fonttools --with brotli python tools/make-fonts.py <thư mục có 4 font hiển thị> <thư mục có 3 font chữ thường>
Font đều theo SIL Open Font License: Baloo 2, M PLUS Rounded 1c, Jua, Gowun Dodum, ZCOOL KuaiLe, Noto Sans SC."""
import io, json, pathlib, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
A, B = map(pathlib.Path, sys.argv[1:3]); ROOT = pathlib.Path(__file__).parent.parent; OUT = ROOT / 'src/fonts'; OUT.mkdir(parents=True, exist_ok=True)
pages = json.loads((ROOT / 'content/pages.json').read_text()); listing = (ROOT / 'content/listing.json').read_text()
def chars(o): return set(o) if isinstance(o, str) else set().union(*[chars(v) for v in (o.values() if isinstance(o, dict) else o)]) if o else set()
latin = set(map(chr, [*range(0x20, 0x7f), *range(0xa0, 0x180)])) | set('ƠơƯư‘’“”–…•·') | {c for l in pages for c in chars(pages[l]) if ord(c) < 0x2000}
def cut(src, out, text, axes=None):
    f = TTFont(src)
    if axes: f = instancer.instantiateVariableFont(f, axes); m = io.BytesIO(); f.save(m); m.seek(0); f = TTFont(m)
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'liga', 'mark', 'mkmk', 'ccmp', 'locl', 'palt']; o.hinting = False; s = subset.Subsetter(o); s.populate(text=''.join(sorted(text))); s.subset(f); f.flavor = 'woff2'; f.save(OUT / out); print(out, len(text), (OUT / out).stat().st_size >> 10, 'KB')
cut(A / 'Baloo2.ttf', 'baloo.woff2', latin, {'wght': (500, 800)})
NAME = {'ja': '日本語', 'ko': '한국어', 'zh-Hans': '简体中文'}   # tên tiếng trong nút chọn ngôn ngữ, có mặt ở mọi trang
for l, big, small, ax in (('ja', 'MPLUSRounded1c-ExtraBold.ttf', 'MPLUSRounded1c-Medium.ttf', None), ('ko', 'Jua-Regular.ttf', 'GowunDodum-Regular.ttf', None), ('zh-Hans', 'ZCOOLKuaiLe-Regular.ttf', 'NotoSansSC.ttf', {'wght': 500})):
    p = pages[l]; h = p['home']; x = p['extra']; heads = [h['h1'], h['soon'], h['get'], [f[0] for f in h['features'].values()], h['sleep'][0], h['parents']['title'], x['hands'][0], x['faq'], [q for q, _ in x['q']], h['parents']['points'], x['friends'], p['outfits'], p['privacy']['title'], p['support']['title'], [s[0] for k in ('privacy', 'support') for s in p[k]['sections']]]
    cut(B / small, f'{l}-name.woff2', NAME[l], ax)
    cut(A / big, f'{l}-display.woff2', {c for c in chars(heads) if ord(c) > 0x2000}); cut(B / small, f'{l}-text.woff2', {c for c in chars(p) if ord(c) > 0x2000}, ax)
