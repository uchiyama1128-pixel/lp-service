"""画像LP（ポップピンク版）の院ごとの差し替え

画像に焼き込まれたダミーの院情報（ひだまり整体院・佐藤 健一など）を消して、
ヒアリング内容の文字と院長写真をPILで合成する。対象は次の3枚だけ。
  04_owner.jpg   院長紹介：見出しの院名・院長名、院長写真、資格、整体師歴
  11_message.jpg 院長メッセージ：院長写真、院名・駅・徒歩分、年数、署名
  13_access.jpg  アクセス：院名見出し、住所・営業時間・定休日・駐車場（地図はHTML側でiframeを重ねる）

座標は image_lp_pink の828幅画像で測ったもの。画像を差し替えたら測り直すこと。
フォントは assets/fonts の M PLUS Rounded 1c（SIL OFL）を使う。DIET_FONT_DIR で差し替え可。
"""
from __future__ import annotations

import io
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

SRC_DIR = Path(__file__).parent / "assets" / "diet" / "image_lp_pink"

BLACK = (20, 20, 20)
PINK = (232, 48, 110)
HIGHLIGHT = (250, 205, 222)

# 元画像の丸ゴシック太字に近い M PLUS Rounded 1c（OFL）を同梱して使う。サーバーにフォントが無くても動く
_FONT_DIR = os.getenv("DIET_FONT_DIR", str(Path(__file__).parent / "assets" / "fonts"))
_FONT_FILES = {
    "bold": os.getenv("DIET_FONT_BOLD", "MPLUSRounded1c-Bold.ttf"),
    "heavy": os.getenv("DIET_FONT_HEAVY", "MPLUSRounded1c-ExtraBold.ttf"),
}

# 院名のうち黒で描く末尾（13の見出しは「ひだまり」をピンク・「整体院」を黒で描き分けている）
_NAME_SUFFIXES = ["整体院", "整骨院", "接骨院", "鍼灸院", "治療院", "整体サロン", "整体", "サロン", "クリニック"]


def _font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(Path(_FONT_DIR) / _FONT_FILES[weight]), size)


def _text_w(text: str, font) -> int:
    return int(font.getlength(text))


def _fit(parts: list[tuple[str, str]], max_w: int, size: int, min_size: int) -> int:
    """parts=[(text, weight)] を1行に並べて max_w に収まる最大のフォントサイズ"""
    while size > min_size and sum(_text_w(t, _font(w, size)) for t, w in parts) > max_w:
        size -= 1
    return size


def _sample(px, x, y):
    cols = sorted((px[xx, y] for xx in range(x - 3, x + 4)), key=sum)
    return cols[len(cols) // 2]


def _fill_rows(im: Image.Image, box: tuple[int, int, int, int], sample_x: int, left_x: int | None = None) -> None:
    """box内を行ごとに背景色で塗りつぶして既存の文字を消す。
    left_x を渡すと左右2点の色を横方向に補間する（斜めのグラデーションや波模様の上で色むらを抑える）"""
    x0, y0, x1, y1 = box
    px = im.load()
    for y in range(y0, y1):
        cr = _sample(px, sample_x, y)
        cl = _sample(px, left_x, y) if left_x is not None else cr
        span = max(1, x1 - 1 - x0)
        for x in range(x0, x1):
            t = (x - x0) / span
            px[x, y] = tuple(round(cl[i] * (1 - t) + cr[i] * t) for i in range(3))


def _draw_parts(im, parts, size, x, baseline_y, anchor_x="l"):
    """[(text, weight, color)] を横に並べて描く。anchor_x: l=左揃え, m=中央, r=右揃え"""
    d = ImageDraw.Draw(im)
    fonts = [_font(w, size) for _, w, _ in parts]
    total = sum(_text_w(t, f) for (t, _, _), f in zip(parts, fonts))
    if anchor_x == "m":
        x -= total // 2
    elif anchor_x == "r":
        x -= total
    spans = []
    for (t, _, color), f in zip(parts, fonts):
        d.text((x, baseline_y), t, font=f, fill=color, anchor="ls")
        w = _text_w(t, f)
        spans.append((x, x + w))
        x += w
    return spans


def _split_name(shop_name: str) -> tuple[str, str]:
    for suf in _NAME_SUFFIXES:
        if shop_name.endswith(suf) and len(shop_name) > len(suf):
            return shop_name[: -len(suf)], suf
    return shop_name, ""


def _prepare_photo(photo: Image.Image) -> Image.Image:
    photo = ImageOps.exif_transpose(photo).convert("RGB")
    return photo


def _cover(photo: Image.Image, w: int, h: int, focus_y: float = 0.3, zoom: float = 1.0) -> Image.Image:
    """枠を埋めるように拡大して切り抜く。縦は focus_y（顔の位置の目安）寄りに残す。zoom>1で人物に寄る"""
    s = max(w / photo.width, h / photo.height) * zoom
    p = photo.resize((max(w, round(photo.width * s)), max(h, round(photo.height * s))), Image.LANCZOS)
    left = (p.width - w) // 2
    top = int(min(max(0, p.height * focus_y - h * focus_y), p.height - h))
    return p.crop((left, top, left + w, top + h))


def _rounded_mask(w, h, r, corners=(True, True, True, True)):
    m = Image.new("L", (w * 4, h * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 4 - 1, h * 4 - 1], radius=r * 4, fill=255,
                                        corners=corners)
    return m.resize((w, h), Image.LANCZOS)


def personalize_04(h: dict, photo: Image.Image) -> Image.Image:
    im = Image.open(SRC_DIR / "04_owner.jpg").convert("RGB")
    # 見出し2行目「{院名}の{院長名}です」
    _fill_rows(im, (40, 212, 812, 302), sample_x=816, left_x=30)
    parts = [(f"{h['shop_name']}の", "heavy"), (h["owner_name"], "heavy"), ("です", "heavy")]
    size = _fit(parts, 740, 54, 30)
    # 院長名の下に薄ピンクのマーカー
    f = _font("heavy", size)
    total = sum(_text_w(t, f) for t, _ in parts)
    x = 414 - total // 2
    name_x0 = x + _text_w(parts[0][0], f)
    name_x1 = name_x0 + _text_w(parts[1][0], f)
    ImageDraw.Draw(im).rounded_rectangle([name_x0 - 4, 276, name_x1 + 4, 294], radius=9, fill=HIGHLIGHT)
    _draw_parts(im, [(parts[0][0], "heavy", BLACK), (parts[1][0], "heavy", PINK), (parts[2][0], "heavy", BLACK)],
                size, x, 280)

    # 院長写真（カード左側）。右端を白く溶かすと網掛けのように見えるので、角丸でくっきり切り抜く
    x0, y0, x1, y1 = 49, 326, 392, 657
    card = im.getpixel((770, 600))
    ImageDraw.Draw(im).rectangle([x0, y0, 405, y1 - 1], fill=card)
    p = _cover(photo, x1 - x0, y1 - y0, focus_y=0.2, zoom=1.3)
    im.paste(p, (x0, y0), _rounded_mask(x1 - x0, y1 - y0, 18))

    # 資格・整体師歴の値
    _fill_rows(im, (540, 412, 768, 472), sample_x=772)
    _fill_rows(im, (628, 518, 768, 580), sample_x=772)
    lic_size = _fit([(h["license"], "bold")], 760 - 548, 44, 24)
    _draw_parts(im, [(h["license"], "bold", BLACK)], lic_size, 548, 461)
    _draw_parts(im, [(f"{h['years']}年", "bold", BLACK)], 50, 634, 570)
    return im


def personalize_11(h: dict, photo: Image.Image) -> Image.Image:
    im = Image.open(SRC_DIR / "11_message.jpg").convert("RGB")
    # 写真枠（角丸）
    x0, y0, x1, y1 = 107, 210, 723, 550
    border = im.getpixel((300, 208))
    # 元写真の髪が枠の上にはみ出しているので背景で消し、枠線を引き直す
    _fill_rows(im, (330, 180, 500, 212), sample_x=505, left_x=325)
    p = _cover(photo, x1 - x0, y1 - y0, focus_y=0.2, zoom=1.25)
    im.paste(p, (x0, y0), _rounded_mask(x1 - x0, y1 - y0, 20))
    ImageDraw.Draw(im).rounded_rectangle([x0 - 3, y0 - 3, x1 + 2, y1 + 2], radius=23, outline=border, width=4)

    # 1〜2行目「{院名}は、」「{駅}から徒歩{n}分の小さな整体院です。」
    _fill_rows(im, (140, 612, 760, 660), sample_x=764)
    _fill_rows(im, (100, 660, 760, 708), sample_x=764)
    walk = str(h.get('walk_min') or '').strip()
    line2 = (f"{h['station']}から徒歩{walk}分の小さな整体院です。" if walk
             else f"{h['station']}近くの小さな整体院です。")
    size = _fit([(line2, "bold")], 740 - 152, 34, 22)
    _draw_parts(im, [(f"{h['shop_name']}は、", "bold", BLACK)], size, 152, 652)
    _draw_parts(im, [(line2, "bold", BLACK)], size, 152, 700)

    # 「腰痛や肩こりの施術を{年}年続けてきた中で、」
    _fill_rows(im, (100, 730, 760, 772), sample_x=764)
    _draw_parts(im, [(f"腰痛や肩こりの施術を{h['years']}年続けてきた中で、", "bold", BLACK)], 34, 104, 764)

    # 署名「{院名} 院長 {院長名}」（右揃え）
    _fill_rows(im, (250, 1132, 762, 1194), sample_x=766)
    name_f = 44
    shop_f = _fit([(f"{h['shop_name']} 院長 ", "bold"), (h["owner_name"], "heavy")], 762 - 260, 28, 18)
    name_size = name_f if shop_f == 28 else max(30, round(name_f * shop_f / 28))
    d = ImageDraw.Draw(im)
    nf = _font("heavy", name_size)
    name_w = _text_w(h["owner_name"], nf)
    d.text((747 - name_w, 1183), h["owner_name"], font=nf, fill=BLACK, anchor="ls")
    d.text((747 - name_w - 14, 1176), f"{h['shop_name']} 院長", font=_font("bold", shop_f), fill=BLACK, anchor="rs")
    return im


def _wrap_two_lines(text: str, font, max_w: int) -> list[str]:
    if _text_w(text, font) <= max_w:
        return [text]
    # 空白があればそこで、無ければ幅で折る
    for sep in (" ", "　"):
        if sep in text:
            a, b = text.rsplit(sep, 1)
            if _text_w(a, font) <= max_w and _text_w(b, font) <= max_w:
                return [a, b]
    cut = len(text)
    while cut > 1 and _text_w(text[:cut], font) > max_w:
        cut -= 1
    return [text[:cut], text[cut:]]


def personalize_13(h: dict) -> Image.Image:
    im = Image.open(SRC_DIR / "13_access.jpg").convert("RGB")
    # 見出し「{院名}」（前半ピンク・末尾の業態名は黒）
    _fill_rows(im, (128, 100, 706, 186), sample_x=708, left_x=126)
    head, tail = _split_name(h["shop_name"])
    parts = [(head, "heavy", PINK)] + ([(tail, "heavy", BLACK)] if tail else [])
    size = _fit([(t, w) for t, w, _ in parts], 560, 74, 36)
    _draw_parts(im, parts, size, 416, 172, anchor_x="m")

    # 表の値
    rows = [
        (h["address"], (300, 245, 762, 304), 287),
        (h["hours"], (300, 314, 762, 378), 361),
        (h["holidays"], (300, 388, 762, 453), 436),
        (h["parking"], (300, 463, 762, 522), 512),
    ]
    max_w = 757 - 307
    for text, box, base in rows:
        _fill_rows(im, box, sample_x=766)
        size = _fit([(text, "bold")], max_w, 34, 26)
        f = _font("bold", size)
        if _text_w(text, f) <= max_w:
            _draw_parts(im, [(text, "bold", BLACK)], size, 307, base)
        else:
            f = _font("bold", 24)
            lines = _wrap_two_lines(text, f, max_w)
            mid = (box[1] + box[3]) // 2
            for i, line in enumerate(lines[:2]):
                _draw_parts(im, [(line, "bold", BLACK)], 24, 307, mid - 4 + i * 30)
    return im


def personalize(hearing: dict, owner_photo: bytes) -> dict[str, bytes]:
    """差し替えた3枚を {ファイル名: JPEGバイト列} で返す"""
    h = {**hearing}
    for k in ("shop_name", "owner_name", "license", "station", "address", "hours", "holidays", "parking"):
        h[k] = str(h.get(k, "")).strip()
    photo = _prepare_photo(Image.open(io.BytesIO(owner_photo)))
    out = {}
    for name, im in (("04_owner.jpg", personalize_04(h, photo)),
                     ("11_message.jpg", personalize_11(h, photo)),
                     ("13_access.jpg", personalize_13(h))):
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85, optimize=True, progressive=True)
        out[name] = buf.getvalue()
    return out
