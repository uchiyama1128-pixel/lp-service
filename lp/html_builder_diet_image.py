"""ダイエット特化LP（画像LP版）HTMLビルダー

画像生成AIで作ったセクション画像を縦に並べ、画像内のCTAボタンの位置に
LINE登録リンクを重ねる。コピーは管理シート「LP原稿」タブで確定したものが
画像に焼き込まれているため、AIコピー生成は行わない。

画像内の院名・住所・価格などはダミー値。体験談はサンプル（伊藤さんのBA写真は
AI生成の仮画像）なので、院ごとに実データの画像へ差し替えてから公開すること。
"""
import html as _html
from pathlib import Path

from lp.html_builder import _to_data_uri

_IMAGE_DIR = Path(__file__).parent / "assets" / "diet" / "image_lp"

# 元画像のサイズと、画像内のCTAボタン・地図枠の位置（元画像のピクセル座標 x0, y0, x1, y1）。
# 画像を差し替えたら座標も測り直す
SECTIONS = [
    {"file": "01_fv.jpg", "size": (828, 1824), "cta": (78, 1341, 747, 1458)},
    {"file": "02_pain.jpg"},
    {"file": "03_intro.jpg"},
    {"file": "04_owner.jpg"},
    {"file": "05_cause.jpg"},
    {"file": "06_method.jpg", "size": (864, 1821), "cta": (39, 1609, 822, 1752)},
    {"file": "07a_voice.jpg"},
    {"file": "07b_voice.jpg"},
    {"file": "07c_voice.jpg", "size": (929, 1693), "cta": (24, 1586, 899, 1680)},
    {"file": "08_age.jpg"},
    {"file": "09a_line.jpg"},
    {"file": "09b_coupon.jpg", "size": (864, 1821), "cta": (33, 1526, 827, 1721)},
    {"file": "10_flow.jpg"},
    {"file": "11_message.jpg"},
    {"file": "12a_faq.jpg"},
    {"file": "12b_faq.jpg"},
    {"file": "13_access_cta.jpg", "size": (864, 1821), "cta": (30, 1592, 835, 1743),
     "map": (89, 718, 764, 1010)},
]

# ポップピンク版（テスト用。07a〜07cのBA写真はAI再描画なので本番前に実写へ差し替え）。全画像828幅
_PINK = (828, 1242)
SECTIONS_PINK = [
    {"file": "01_fv.jpg", "size": (828, 1656), "cta": (87, 1309, 746, 1394)},
    {"file": "02_pain.jpg"},
    {"file": "03_intro.jpg"},
    {"file": "04_owner.jpg"},
    {"file": "05_cause.jpg"},
    {"file": "06_method.jpg", "size": _PINK, "cta": (40, 1120, 786, 1213)},
    {"file": "07a_voice.jpg"},  # CTAは画像から切り取り済み
    {"file": "07b_voice.jpg"},  # 同上
    {"file": "07c_voice.jpg", "size": _PINK, "cta": (51, 1133, 776, 1216)},
    {"file": "08_age.jpg"},
    {"file": "09a_line.jpg", "size": _PINK, "cta": (36, 1101, 791, 1202)},
    {"file": "09b_coupon.jpg", "size": _PINK, "cta": (40, 1053, 788, 1196)},
    {"file": "10_flow.jpg"},
    {"file": "11_message.jpg"},
    {"file": "12a_faq.jpg"},
    {"file": "12b_faq.jpg"},
    {"file": "13_access.jpg", "size": _PINK, "cta": (42, 1075, 787, 1186),
     "map": (118, 544, 710, 716)},
]

VARIANTS = {
    "green": ("image_lp", SECTIONS, "#FAF6F0"),
    "pink": ("image_lp_pink", SECTIONS_PINK, "#FCE4EC"),
}


def _box_style(box, size) -> str:
    x0, y0, x1, y1 = box
    w, h = size
    return (f"left:{x0 / w * 100:.2f}%;top:{y0 / h * 100:.2f}%;"
            f"width:{(x1 - x0) / w * 100:.2f}%;height:{(y1 - y0) / h * 100:.2f}%")


def build_image_lp_html(line_url: str, map_query: str = "", title: str = "整体ダイエット",
                        embed_images: bool = False, variant: str = "green",
                        noindex: bool = False, asset_base: str = "") -> str:
    """line_url: CTAのリンク先（LINE友だち追加URL）。map_query: Googleマップの検索語（住所）。空なら地図枠は画像のまま"""
    href = _html.escape(line_url, quote=True)
    """asset_base: 画像URLの前置き（静的ホスティング用。例 "images/"）。空ならサーバーの /lp-assets を使う"""
    dirname, sections, bg = VARIANTS[variant]
    blocks = []
    for s in sections:
        path = _IMAGE_DIR.parent / dirname / s["file"]
        if embed_images:
            src = _to_data_uri(str(path))
        elif asset_base:
            src = asset_base + s["file"]
        else:
            src = f"/lp-assets/diet/{dirname}/{s['file']}"
        overlays = ""
        if "cta" in s:
            overlays += (f'<a class="hit" href="{href}" style="{_box_style(s["cta"], s["size"])}" '
                         f'aria-label="LINEで体験談動画を受け取る"></a>')
        if "map" in s and map_query:
            q = _html.escape(map_query, quote=True)
            overlays += (f'<iframe class="map" style="{_box_style(s["map"], s["size"])}" loading="lazy" '
                         f'src="https://maps.google.com/maps?q={q}&output=embed" title="地図"></iframe>')
        loading = "eager" if not blocks else "lazy"
        blocks.append(f'<section><img src="{src}" alt="" loading="{loading}">{overlays}</section>')

    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{'<meta name="robots" content="noindex,nofollow">' if noindex else ''}
<title>{_html.escape(title)}</title>
<style>
  html,body{{margin:0;padding:0;background:{bg}}}
  main{{max-width:480px;margin:0 auto;background:#fff}}
  section{{position:relative;line-height:0}}
  section img{{width:100%;height:auto;display:block}}
  .hit{{position:absolute;display:block;border-radius:12px}}
  .hit:focus-visible{{outline:3px solid #06C755;outline-offset:2px}}
  .map{{position:absolute;border:0;background:#fff;border-radius:14px}}
</style>
</head>
<body>
<main>
{chr(10).join(blocks)}
</main>
</body>
</html>"""
