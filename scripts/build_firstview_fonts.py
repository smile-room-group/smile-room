"""最初の画面に出る文字だけの小さなフォントを、各ページの <head> に埋め込む。

フォントが届く前に文章が出ると、代わりの書体から切り替わるのが見える（ちらつき）。
最初の画面の分だけ HTML と一緒に届けて、初めから本来の書体で出す。
画面より下の文章は、これまでどおり css/fonts/ のフォントを使う。

使い方（リポジトリ直下で。先に build_fonts.py を実行しておく）:
  python scripts/build_firstview_fonts.py          # 埋め込み直す（最初の画面の文章を変えたら実行）
  python scripts/build_firstview_fonts.py --check  # 足りない文字が無いか確かめる（あれば終了コード1）

足りない文字があっても表示は崩れない（その文字だけ一瞬切り替わって見える）。
"""
import base64
import functools
import http.server
import io
import pathlib
import re
import sys
import threading

from fontTools import subset
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "css" / "fonts"
SIZES = [(1920, 1080), (1366, 768), (820, 1180), (375, 812)]
FACES = {
    "Zen Maru Gothic": ("ZenMaruGothic", [500, 700, 900]),
    "Noto Sans JP": ("NotoSansJP", [400, 500, 600, 700]),
}
# 埋め込んだ書体は、読み取りを先に始めておかないと、代わりの書体で一度組まれて表示がずれる
LOAD = "<script>document.fonts.forEach(function(f){if(f.display==='block')f.load()})</script>"
BLOCK = re.compile(rb'<style id="firstview-fonts">.*?</style>(?:' + re.escape(LOAD.encode()) + rb')?\r?\n', re.S)
COLLECT = """() => {
  const out = {};
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const n = w.currentNode, el = n.parentElement;
    if (!n.data.trim() || /^(SCRIPT|STYLE|NOSCRIPT)$/.test(el.tagName)) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    if (![...r.getClientRects()].some(b => b.width && b.top < innerHeight && b.bottom > 0)) continue;
    const s = getComputedStyle(el);
    const k = s.fontFamily.split(',')[0].replace(/["']/g, '').trim() + '|' + s.fontWeight;
    out[k] = (out[k] || '') + (s.textTransform === 'uppercase' ? n.data.toUpperCase() : n.data);
  }
  // 入力欄の見本文字・入力済みの文字・選択肢と、CSS の content: で出す文字
  const add = (s, t) => {
    const k = s.fontFamily.split(',')[0].replace(/["']/g, '').trim() + '|' + s.fontWeight;
    out[k] = (out[k] || '') + t;
  };
  for (const el of document.body.querySelectorAll('*')) {
    const b = el.getBoundingClientRect();
    if (!b.width || b.top >= innerHeight || b.bottom <= 0) continue;
    if (/^(INPUT|TEXTAREA)$/.test(el.tagName)) add(getComputedStyle(el), (el.placeholder || '') + el.value);
    if (el.tagName === 'SELECT') add(getComputedStyle(el), el.textContent);
    for (const e of ['::before', '::after']) {
      const s = getComputedStyle(el, e), m = s.content.match(/^"(.*)"$/);
      if (m && m[1]) add(s, m[1]);
    }
  }
  return out;
}"""


def pages():
    for p in sorted([*ROOT.glob("*.html"), *ROOT.glob("oyumino/*.html"), *ROOT.glob("chiharadai/*.html")]):
        if b"css/styles.css" in p.read_bytes():
            yield p


def face_weight(family, weight):
    have = FACES[family][1]
    return next((w for w in have if w >= weight), have[-1])


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def collect():
    """ページごとに {(書体, 太さ): 文字の集まり} を、実際に表示して集める。"""
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    need = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith((base, "data:")) else r.abort())
        for p in pages():
            got = need.setdefault(p, {})
            pg.set_viewport_size({"width": SIZES[0][0], "height": SIZES[0][1]})
            pg.goto(base + p.relative_to(ROOT).as_posix(), wait_until="load")
            for w, h in SIZES:
                pg.set_viewport_size({"width": w, "height": h})
                for k, text in pg.evaluate(COLLECT).items():
                    fam, weight = k.split("|")
                    if fam in FACES:
                        got.setdefault((fam, face_weight(fam, int(weight))), set()).update(c for c in text if not c.isspace())
                        got[(fam, face_weight(fam, int(weight)))].add(" ")
        b.close()
    srv.shutdown()
    return need


@functools.lru_cache(maxsize=None)
def cmap(name):
    return set(subset.load_font(str(FONTS / name), subset.Options()).getBestCmap())


def file_name(fam, w):
    return f"{FACES[fam][0]}-{w}.woff2"


def style(faces):
    css = []
    for (fam, w), chars in sorted(faces.items()):
        cps = sorted({ord(c) for c in chars} & cmap(file_name(fam, w)))
        opt = subset.Options()
        opt.flavor = "woff2"
        opt.layout_features = ["*"]
        font = subset.load_font(str(FONTS / file_name(fam, w)), opt)
        sub = subset.Subsetter(opt)
        sub.populate(unicodes=cps)
        sub.subset(font)
        buf = io.BytesIO()
        subset.save_font(font, buf, opt)
        rng = ",".join(f"U+{c:X}" for c in cps)
        css.append(
            f'@font-face{{font-family:"{fam}";font-style:normal;font-weight:{w};font-display:block;'
            f"src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format(\"woff2\");unicode-range:{rng}}}"
        )
    return ('<style id="firstview-fonts">' + "".join(css) + "</style>" + LOAD + "\n").encode()


def main():
    bad = 0
    for p, faces in collect().items():
        raw = p.read_bytes()
        name = p.relative_to(ROOT).as_posix()
        if "--check" in sys.argv:
            m = BLOCK.search(raw)
            have = {}
            for fam, w, rng in re.findall(r'font-family:"([^"]+)";font-style:normal;font-weight:(\d+).*?unicode-range:([^}]+)}', m[0].decode() if m else ""):
                have[(fam, int(w))] = {int(x[2:], 16) for x in rng.split(",")}
            for k, chars in faces.items():
                miss = {ord(c) for c in chars} & cmap(file_name(*k)) - have.get(k, set())
                if miss:
                    bad = 1
                    print(f"NG {name} {k[0]} {k[1]}: {''.join(map(chr, sorted(miss)))[:50]}")
            continue
        body = BLOCK.sub(b"", raw)
        assert body.count(b"</head>") == 1, name
        block = style(faces)
        if b"\r\n" in body:
            block = block.replace(b"\n", b"\r\n")
        p.write_bytes(body.replace(b"</head>", block + b"</head>"))
        print(f"{name:32} {len(block) // 1024:4}KB  {len(faces)}種類")
    if "--check" in sys.argv:
        print("→ python scripts/build_firstview_fonts.py で作り直してください" if bad else "OK: 最初の画面の文字はすべて埋め込み済みです")
    return bad


if __name__ == "__main__":
    sys.exit(main())
