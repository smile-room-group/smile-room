"""Webフォントを「サイトで使っている文字だけ」に絞って css/fonts/ に書き出す。

フォントが重いと、本文が先に代わりの書体で出て、届いた瞬間に切り替わる（ちらつき）。
元フォント（常用漢字＋かな＋英数のサブセット、1本340〜480KB）は scripts/font-src/ に置き、
全ページの文字だけを残して約1/3にする。

使い方（リポジトリ直下で）:
  python scripts/build_fonts.py          # 作り直す（文章を足したら必ず実行）
  python scripts/build_fonts.py --check  # 使っている文字が css/fonts/ に全部あるか確かめる（無ければ終了コード1）
"""
import pathlib
import re
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "scripts" / "font-src"
OUT = ROOT / "css" / "fonts"
SKIP_DIRS = {".claude", ".git", "scripts", "node_modules"}

# 文章を少し足しただけで欠けないよう、かな・英数・よく使う記号は全部入れておく
ALWAYS = (
    "".join(chr(c) for c in range(0x20, 0x7F))           # ASCII
    + "".join(chr(c) for c in range(0x3000, 0x3040))     # 和文の記号・句読点
    + "".join(chr(c) for c in range(0x3041, 0x3097))     # ひらがな
    + "".join(chr(c) for c in range(0x30A1, 0x3100))     # カタカナ
    + "".join(chr(c) for c in range(0xFF01, 0xFF5F))     # 全角英数・記号
    + "〜～・‐―…‥“”‘’×÷±℃¥￥※→←↑↓○●◎△▲□■◇◆★☆♪〒"
)


def source_files():
    for p in ROOT.rglob("*"):
        if p.suffix not in (".html", ".js", ".css") or not p.is_file():
            continue
        if p.name == "phrase.js":  # 改行の規則だけで、画面に出す文字を持たない
            continue
        if SKIP_DIRS & set(p.relative_to(ROOT).parts):
            continue
        yield p


def used_chars():
    chars = set()
    for p in source_files():
        text = p.read_text(encoding="utf-8", errors="ignore")
        if p.suffix == ".css":  # CSS は content: の文字だけ
            text = "".join(re.findall(r'content:\s*"([^"]*)"', text))
        chars |= {c for c in text if ord(c) > 0x7F}
    return chars


def build():
    text = "".join(sorted(used_chars() | set(ALWAYS)))
    OUT.mkdir(exist_ok=True)
    for src in sorted(SRC.glob("*.woff2")):
        opt = subset.Options()
        opt.flavor = "woff2"
        opt.layout_features = ["*"]  # palt（和文詰め）などを残す
        opt.name_IDs = ["*"]
        opt.notdef_outline = True
        font = subset.load_font(str(src), opt)
        sub = subset.Subsetter(opt)
        sub.populate(text=text)
        sub.subset(font)
        dst = OUT / src.name
        subset.save_font(font, str(dst), opt)
        print(f"{src.name:26} {src.stat().st_size // 1024:4}KB -> {dst.stat().st_size // 1024:4}KB")
    print(f"文字数 {len(text)}")


def check():
    need = {c for c in used_chars() if not c.isspace()}
    bad = 0
    for f in sorted(OUT.glob("*.woff2")):
        src_cmap = set(TTFont(SRC / f.name).getBestCmap())
        cmap = set(TTFont(f).getBestCmap())
        # 元フォントにも無い文字（絵文字など）は絞り込みの問題ではないので除く
        miss = sorted(c for c in need if ord(c) in src_cmap and ord(c) not in cmap)
        if miss:
            bad += 1
            print(f"NG {f.name}: {''.join(miss[:50])}")
    if bad:
        print("→ python scripts/build_fonts.py で作り直してください")
        return 1
    print("OK: 使っている文字はすべて css/fonts/ にあります")
    return 0


if __name__ == "__main__":
    sys.exit(check() if "--check" in sys.argv else build())
