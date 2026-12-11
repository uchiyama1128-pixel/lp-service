"""ダイエット特化LP HTMLビルダー

一般整体院向け html_builder.py とは別テンプレート。
CTAはLINE登録（無料ダイエット講座オファー）を主導線とし、来院への有料トライアル
オファーは持たない。差別化は院長の顔写真・資格・経歴・実店舗情報と、院ごとに
入力されたBefore/After実績（実写真・実数値のみ、捏造しない）で作る。

トンマナ（THEMES）は色だけでなく、書体の組み合わせ・装飾モチーフ（バッジ形状・
区切り線・番号の見せ方）までセットで変える。3パターンとも参考LPのトンマナに
着想を得ているが、色を差し替えただけの使い回しにはしていない。
"""
import html as _html
from pathlib import Path

from lp.html_builder import _to_data_uri, _to_html_path

_DIET_ASSETS_DIR = Path(__file__).parent / "assets" / "diet"

# 悩み訴求セクションのイラストは全院共通の固定素材（AI生成・スタイル統一済み）。
# AIコピー生成に自由記述させると素材と文言がズレるため、この6項目に固定する。
PAIN_ITEMS = [
    {"text": "運動が続かない", "image": "pain/undou_tsuzukanai.png"},
    {"text": "リバウンドが怖い", "image": "pain/rebound_kowai.png"},
    {"text": "自分に合うダイエットが\nわからない", "image": "pain/jibun_ni_au_wakaranai.png"},
    {"text": "体が重くて疲れやすい", "image": "pain/karada_omoi.png"},
    {"text": "好きな服が\n着られない", "image": "pain/suki_na_fuku_kirarenai.png"},
    {"text": "SNSを見ても痩せない", "image": "pain/sns_yasenai.png"},
]
TRUST_CHARACTER_IMAGE = "trust/expert_character.png"
# セクション見出し用のバナー背景（テキスト無しテンプレート画像。テーマごとに用意。
# 無ければプレーンなh2にフォールバック）
TITLE_BANNER_IMAGE = {
    "orange": "decor/title_banner_orange.png",
}
# 差別化ポイントのカード背景（テキスト・番号は空欄のテンプレート画像。コードで重ねる）
POINT_CARD_IMAGE = {
    "orange": "decor/point_card_orange.png",
}


def _asset_data_uri(rel_path: str) -> str:
    p = _DIET_ASSETS_DIR / rel_path
    return _to_data_uri(str(p)) if p.exists() else ""


# 各テーマは色だけでなく、書体・バッジ・区切り線の意匠までセットで定義する
THEMES = {
    # 参考LP1（樹はりきゅう整体院）系統：信頼・誠実。見出しに明朝、本文にゴシックを当てる。
    "orange": {
        "label": "誠実オレンジ（信頼・実直）",
        "primary": "#C85A28",
        "primary_dark": "#9C4319",
        "ink": "#2A211C",
        "paper": "#FBF6EE",
        "hairline": "#E7DCC9",
        "accent": "#B4342A",
        "badge_bg": "#F3E7D2",
        "font_display": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "font_body": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "radius": "4px",
    },
    # 参考LP2/LP4（ビオ接骨院・SAKURA）系統：ポップ・女性向け美容サロン。丸みと余白で柔らかさを出す。
    "pink": {
        "label": "ポップピンク（美容・親しみ）",
        "primary": "#E8487A",
        "primary_dark": "#C13363",
        "ink": "#3B1530",
        "paper": "#FFF3F6",
        "hairline": "#F6D9E4",
        "accent": "#8B6FC0",
        "badge_bg": "#FCE3ED",
        "font_display": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "font_body": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "radius": "20px",
    },
    # 参考LP3（吹田エール整体院）系統：上品・実績訴求。マゼンタ×パープル×ゴールドで権威感を出す。
    "gold": {
        "label": "上品ゴールド（実績・権威）",
        "primary": "#B3577A",
        "primary_dark": "#8A3F5C",
        "ink": "#2E1B26",
        "paper": "#FBF7F2",
        "hairline": "#E6D9C8",
        "accent": "#8B6FC7",
        "badge_bg": "#F2E7CE",
        "gold": "#A9822F",
        "font_display": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "font_body": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "radius": "2px",
    },
    # クリーンブルー系統：清潔感・医療的信頼。科学的根拠を重視する層向け。
    "blue": {
        "label": "クリーンブルー（清潔感・医療的信頼）",
        "primary": "#2E8FBF",
        "primary_dark": "#1F6E96",
        "ink": "#1A2B33",
        "paper": "#F0F8FB",
        "hairline": "#D3E8EE",
        "accent": "#3FB8A0",
        "badge_bg": "#E3F3F6",
        "font_display": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "font_body": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "radius": "6px",
    },
    # モノトーン×ブラックゴールド系統：高級・都会的。都市部の高価格帯サロン向け。
    "mono": {
        "label": "モノトーン×ゴールド（高級・都会的）",
        "primary": "#262220",
        "primary_dark": "#000000",
        "ink": "#1C1917",
        "paper": "#F5F3F0",
        "hairline": "#DDD8D0",
        "accent": "#B8963E",
        "badge_bg": "#EDE9E2",
        "gold": "#B8963E",
        "font_display": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "font_body": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "radius": "0px",
    },
    # ビタミンイエロー系統：元気・若々しさ。若年層・ポジティブ訴求向け。
    "yellow": {
        "label": "ビタミンイエロー（元気・若々しさ）",
        "primary": "#F0A500",
        "primary_dark": "#C87F00",
        "ink": "#2E2410",
        "paper": "#FFFBEA",
        "hairline": "#F5E4B8",
        "accent": "#E8542E",
        "badge_bg": "#FFF1C2",
        "font_display": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "font_body": '"Hiragino Kaku Gothic ProN","Hiragino Sans","Yu Gothic",sans-serif',
        "radius": "16px",
    },
}
DEFAULT_THEME = "orange"

_LINE_GREEN = "#06C755"
_LINE_GREEN_DARK = "#04A648"


def _esc(s) -> str:
    return _html.escape(str(s or ""))


def build_lp_html_diet(hearing: dict, copy: dict, embed_images: bool = False) -> str:
    theme_key = hearing.get("theme") or DEFAULT_THEME
    t = THEMES.get(theme_key, THEMES[DEFAULT_THEME])
    gold = t.get("gold", t["accent"])

    _title_banner_rel = TITLE_BANNER_IMAGE.get(theme_key)
    _title_banner_src = _asset_data_uri(_title_banner_rel) if _title_banner_rel else ""

    def section_title(text: str) -> str:
        """見出しを描画。テーマにバナー画像があれば全セクション共通でそれを使う。"""
        if _title_banner_src:
            return f'''<div class="section-title-wrap">
              <img src="{_title_banner_src}" class="section-title-banner-img" alt="">
              <h2 class="section-title section-title-on-banner">{_esc(text)}</h2>
            </div>'''
        return f'<h2 class="section-title">{_esc(text)}</h2>'

    shop_name   = hearing.get("shop_name", "")
    shop_type   = hearing.get("shop_type", "")
    location    = hearing.get("location", "")
    address     = hearing.get("address", location)
    phone       = hearing.get("phone", "")
    open_hours  = hearing.get("open_hours", "")
    regular_holiday = hearing.get("regular_holiday", "")
    line_url    = hearing.get("line_url", "#")
    consultation_url = hearing.get("consultation_url") or hearing.get("booking_url", "")
    map_embed_url = hearing.get("map_embed_url", "")

    diet_course_name = hearing.get("diet_course_name") or "1週間で1kg痩せる7ステップ"
    # achievement_badgesはヒーロー画像生成プロンプト（generator.build_hero_image_prompt）で
    # 使用され、画像に焼き込み済みのためHTML側では参照しない

    owner_name    = hearing.get("owner_name", "")
    owner_message = hearing.get("owner_message", "")
    owner_qualifications_raw = hearing.get("owner_qualifications", "")
    owner_quals = [q.strip() for q in owner_qualifications_raw.splitlines() if q.strip()]
    owner_age    = hearing.get("owner_age", "")
    owner_family = hearing.get("owner_family", "")
    owner_years  = hearing.get("owner_years", "")

    photos = hearing.get("photos", {})

    def photo_url(key: str) -> str:
        p = photos.get(key, "")
        if not p:
            return ""
        return _to_data_uri(p) if embed_images else _to_html_path(p)

    # ヒーローはAI生成の合成済み画像（写真+文字+装飾が焼き込み済み）を"hero"としてアップロードする
    hero_composite = photo_url("hero")

    pain          = copy.get("pain_section", {})
    solution      = copy.get("solution_section", {})
    testimonials  = copy.get("testimonials_section", {})
    faq_sec       = copy.get("faq_section", {})

    catch_copy = copy.get("catch_copy", "3ヶ月で\n人生最後のダイエットを")
    sub_copy   = copy.get("sub_copy", "運動なし・食事制限なしで、無理せず理想の体へ")

    _hero_headline = copy.get("hero_headline") or {}
    hero_lead     = _hero_headline.get("lead", "3ヶ月で")
    hero_emphasis = _hero_headline.get("emphasis", "人生最後のダイエットを")
    hero_ribbon   = copy.get("hero_ribbon", "運動なし・食事制限なしで、理想の体へ")

    faq_items = hearing.get("faq", []) or faq_sec.get("items", [])
    cases = hearing.get("before_after_cases", []) or []

    # ── 悩み訴求（固定イラスト6点。全院共通の素材で統一感を出す） ──
    pain_html = "".join(
        f'''<div class="pain-card">
          <div class="pain-illust">{f'<img src="{_asset_data_uri(p["image"])}" alt="">' if _asset_data_uri(p["image"]) else ""}</div>
          <div class="pain-text">{"<br>".join(_esc(l) for l in p["text"].split(chr(10)))}</div>
        </div>'''
        for p in PAIN_ITEMS
    )
    _trust_img = _asset_data_uri(TRUST_CHARACTER_IMAGE)

    # ── 差別化ポイント（strengths由来） ─────────────────
    points = solution.get("points") or []
    if not points:
        strengths = hearing.get("strengths", []) or []
        points = [{"title": s, "body": ""} for s in strengths if s]
    _num_labels = ["01", "02", "03", "04", "05"]
    _point_card_rel = POINT_CARD_IMAGE.get(theme_key)
    _point_card_src = _asset_data_uri(_point_card_rel) if _point_card_rel else ""
    _point_card_class = "point-card point-card-decorated" if _point_card_src else "point-card"
    points_html = "".join(
        f'''<div class="{_point_card_class}"{f' style="background-image:url(\'{_point_card_src}\')"' if _point_card_src else ""}>
          <div class="point-card-inner">
            <div class="point-num">{_num_labels[i]}</div>
            <div class="point-body">
              <div class="point-title">{_esc(pt.get("title",""))}</div>
              {f'<div class="point-text">{_esc(pt.get("body",""))}</div>' if pt.get("body") else ""}
            </div>
          </div>
          {'' if _point_card_src else '<div class="point-card-accent"></div>'}
        </div>'''
        for i, pt in enumerate(points[:5])
    )

    # ── Before/After事例（実データのみ。無ければ非表示） ──
    def _delta(before, after):
        try:
            d = float(after) - float(before)
            return f"{d:+.1f}".rstrip("0").rstrip(".")
        except (TypeError, ValueError):
            return ""

    case_cards = []
    for c in cases:
        b_photo = c.get("photo_before", "")
        a_photo = c.get("photo_after", "")
        if embed_images:
            b_photo = _to_data_uri(b_photo) if b_photo else ""
            a_photo = _to_data_uri(a_photo) if a_photo else ""
        else:
            b_photo = _to_html_path(b_photo) if b_photo else ""
            a_photo = _to_html_path(a_photo) if a_photo else ""

        w_before, w_after = c.get("weight_before", ""), c.get("weight_after", "")
        wa_before, wa_after = c.get("waist_before", ""), c.get("waist_after", "")
        w_delta = _delta(w_before, w_after)
        wa_delta = _delta(wa_before, wa_after)

        tag = " / ".join(x for x in [c.get("age", ""), c.get("gender", ""), c.get("period", "")] if x)

        photos_html = ""
        if b_photo or a_photo:
            photos_html = f'''
            <div class="ba-photos">
              <div class="ba-photo-col">
                <span class="ba-label">Before</span>
                {f'<img src="{b_photo}" alt="Before">' if b_photo else '<div class="ba-photo-placeholder"></div>'}
              </div>
              <div class="ba-arrow">&#10148;</div>
              <div class="ba-photo-col">
                <span class="ba-label ba-label-after">After</span>
                {f'<img src="{a_photo}" alt="After">' if a_photo else '<div class="ba-photo-placeholder"></div>'}
              </div>
            </div>'''

        stats_html = ""
        if w_delta or wa_delta:
            stats_html = '<div class="ba-stats">'
            if w_delta:
                stats_html += f'<div class="ba-stat"><span class="ba-stat-label">体重</span><span class="ba-stat-value">{_esc(w_delta)}<small>kg</small></span><span class="ba-stat-sub">{_esc(w_before)}kg&rarr;{_esc(w_after)}kg</span></div>'
            if wa_delta:
                stats_html += f'<div class="ba-stat"><span class="ba-stat-label">ウエスト</span><span class="ba-stat-value">{_esc(wa_delta)}<small>cm</small></span><span class="ba-stat-sub">{_esc(wa_before)}cm&rarr;{_esc(wa_after)}cm</span></div>'
            stats_html += '</div>'

        comment = c.get("comment", "")
        case_cards.append(f'''
        <div class="ba-card">
          {f'<div class="ba-tag">{_esc(tag)}</div>' if tag else ""}
          {photos_html}
          {stats_html}
          {f'<div class="ba-comment">{_esc(comment)}</div>' if comment else ""}
          <div class="ba-disclaimer">※効果には個人差があり、全ての方に共通するものではありません</div>
        </div>''')
    cases_html = "".join(case_cards)

    # ── 院長プロフィール ─────────────────────────────
    owner_photo = photo_url("owner")
    owner_facts = []
    if owner_age:
        owner_facts.append(_esc(owner_age))
    if owner_family:
        owner_facts.append(_esc(owner_family))
    if owner_years:
        owner_facts.append(f"キャリア{_esc(owner_years)}")
    owner_facts_html = "".join(f"<li>{f}</li>" for f in owner_facts)
    owner_quals_html = "".join(f"<li>{_esc(q)}</li>" for q in owner_quals)

    # ── お客様の声 ──────────────────────────────────
    voice_items = testimonials.get("items") or hearing.get("testimonials", [])
    voice_html = "".join(
        f'''<div class="voice-card">
          <div class="voice-name">{_esc(v.get("name",""))}</div>
          <div class="voice-comment">{_esc(v.get("comment",""))}</div>
        </div>'''
        for v in voice_items
    )

    # ── FAQ ─────────────────────────────────────────
    faq_html = "".join(
        f'''<div class="faq-item">
          <div class="faq-q"><span class="faq-mark">Q</span>{_esc(f.get("q",""))}</div>
          <div class="faq-a"><span class="faq-mark faq-mark-a">A</span>{_esc(f.get("a",""))}</div>
        </div>'''
        for f in faq_items
    )

    # ── CTA（LINE登録が主。無料相談は従） ──────────────
    def cta_block() -> str:
        sub_link = (
            f'<a href="{_esc(consultation_url)}" class="consult-link">来院しての無料相談はこちら</a>'
            if consultation_url else ""
        )
        return f'''
        <div class="cta-block">
          <div class="cta-eyebrow">LINE登録で今すぐ受け取る</div>
          <a href="{_esc(line_url)}" class="line-cta-btn">
            <span class="line-cta-main">「{_esc(diet_course_name)}」を無料プレゼント</span>
            <span class="line-cta-sub">友だち追加して受け取る &rarr;</span>
          </a>
          {sub_link}
        </div>'''

    map_html = f'<iframe src="{_esc(map_embed_url)}" width="100%" height="220" style="border:0;border-radius:8px;" loading="lazy"></iframe>' if map_embed_url else ""

    html_out = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{_esc(shop_name)}｜{_esc(catch_copy.replace(chr(10), ' '))}</title>
<style>
  :root {{
    --primary: {t['primary']};
    --primary-dark: {t['primary_dark']};
    --ink: {t['ink']};
    --paper: {t['paper']};
    --hairline: {t['hairline']};
    --accent: {t['accent']};
    --badge-bg: {t['badge_bg']};
    --gold: {gold};
    --radius: {t['radius']};
    --font-display: {t['font_display']};
    --font-body: {t['font_body']};
    --line-green: {_LINE_GREEN};
    --line-green-dark: {_LINE_GREEN_DARK};
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:var(--font-body); color:var(--ink); background:#fff; -webkit-font-smoothing:antialiased; }}
  .wrap {{ max-width:520px; margin:0 auto; background:#fff; }}
  img {{ max-width:100%; display:block; }}
  h1,h2 {{ text-wrap:balance; }}

  /* ── ヒーロー（AI生成の合成済み画像1枚を表示。文字はすべて画像に焼き込み済み） ── */
  .hero {{ position:relative; background:#fff; text-align:center; overflow:hidden; }}
  .hero-composite {{ width:100%; display:block; }}

  /* hero画像が未アップロードの場合の簡易フォールバック（本番では基本発生しない） */
  .hero-fallback {{ padding:60px 22px; background:linear-gradient(160deg,var(--paper),#fff); }}
  .hero-lead {{ display:block; font-size:17px; font-weight:700; color:var(--ink); opacity:.65; margin-bottom:8px; letter-spacing:.02em; }}
  .hero-emphasis {{ display:block; font-family:var(--font-display); font-size:38px; font-weight:800; line-height:1.32; color:var(--primary); letter-spacing:.01em; text-wrap:balance; }}
  .hero-sub {{ font-size:16px; color:var(--ink); opacity:.62; margin:16px 0 0; line-height:1.75; }}

  /* ── CTA ── */
  .cta-block {{ padding:28px 22px; margin:0; text-align:center; background:#fff; }}
  .cta-eyebrow {{ font-size:17px; font-weight:700; color:var(--primary-dark); letter-spacing:.04em; margin-bottom:10px; }}
  .line-cta-btn {{ display:block; background:linear-gradient(175deg,var(--line-green),var(--line-green-dark)); color:#fff; text-decoration:none; border-radius:12px; padding:19px 16px; box-shadow:0 6px 18px rgba(6,199,85,.32); }}
  .line-cta-main {{ display:block; font-size:19px; font-weight:800; line-height:1.5; }}
  .line-cta-sub {{ display:block; font-size:17px; opacity:.92; margin-top:8px; }}
  .consult-link {{ display:block; margin-top:14px; font-size:15px; color:var(--ink); opacity:.5; text-decoration:underline; }}

  /* ── セクション共通（ヒーローの賑やかさに合わせ、太字・色面を効かせる。装飾は最小限に） ── */
  .section {{ padding:44px 22px; border-top:5px solid var(--primary); text-align:center; }}
  .section-title {{ font-family:var(--font-display); font-size:29px; font-weight:800; text-align:center; margin:0 0 28px; line-height:1.4; }}

  /* リボンバナー付き見出し（テーマの装飾素材がある場合） */
  .section-title-wrap {{ position:relative; margin:0 auto 28px; max-width:420px; }}
  .section-title-banner-img {{ width:100%; display:block; }}
  .section-title-on-banner {{ position:absolute; inset:0; margin:0; display:flex; align-items:center; justify-content:center; padding:0 10%; color:var(--primary); font-size:22px; line-height:1.3; }}

  /* ── 悩み訴求 ── */
  .pain-grid {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:18px 10px; }}
  .pain-card {{ text-align:center; }}
  .pain-illust {{ width:88px; height:88px; margin:0 auto 10px; border-radius:50%; background:var(--badge-bg); border:3px solid #fff; box-shadow:0 4px 10px rgba(0,0,0,.12); display:flex; align-items:center; justify-content:center; overflow:hidden; }}
  .pain-illust img {{ width:100%; height:100%; object-fit:contain; transform:scale(1.35); }}
  .pain-text {{ font-size:15px; font-weight:800; color:var(--ink); line-height:1.5; }}

  /* ── 安心訴求（専門家キャラクター） ── */
  .trust-block {{ display:flex; align-items:center; gap:16px; background:var(--paper); border:1px solid var(--hairline); border-radius:calc(var(--radius) + 6px); padding:20px; margin-top:10px; }}
  .trust-illust {{ width:76px; height:76px; flex-shrink:0; }}
  .trust-illust img {{ width:100%; height:100%; object-fit:contain; }}
  .trust-text {{ font-size:17px; font-weight:700; line-height:1.6; color:var(--ink); }}
  .trust-text em {{ font-style:normal; color:var(--primary-dark); }}

  /* ── 差別化ポイント ── */
  .point-card {{ position:relative; margin-bottom:20px; border-radius:calc(var(--radius) + 10px); background:var(--paper); box-shadow:0 6px 16px rgba(0,0,0,.1); overflow:hidden; text-align:left; }}
  /* AI生成のテキスト無しカード画像を背景に敷く版（テーマにアセットがある場合） */
  .point-card-decorated {{ background-size:100% 100%; background-repeat:no-repeat; background-position:center; box-shadow:none; aspect-ratio:1086/347; min-height:150px; }}
  .point-card-inner {{ position:relative; z-index:1; display:flex; gap:14px; align-items:flex-start; padding:20px 30% 30px 24px; height:100%; }}
  .point-num {{ flex-shrink:0; font-family:var(--font-display); font-size:36px; font-weight:800; color:var(--primary); line-height:1; letter-spacing:-.02em; }}
  .point-title {{ font-weight:800; font-size:16px; margin-bottom:6px; line-height:1.35; padding-top:2px; }}
  .point-text {{ font-size:13.5px; color:var(--ink); opacity:.78; line-height:1.5; }}
  .point-card-accent {{ position:absolute; left:0; right:0; bottom:0; height:34px; background:var(--primary); clip-path:polygon(0 45%, 100% 0, 100% 100%, 0 100%); }}

  /* ── Before/After ── */
  .ba-card {{ border:1px solid var(--hairline); border-radius:calc(var(--radius) + 4px); padding:20px; margin-bottom:16px; background:#fff; text-align:left; }}
  .ba-tag {{ display:inline-block; background:var(--badge-bg); color:var(--primary-dark); font-size:15px; font-weight:700; padding:5px 12px; border-radius:var(--radius); margin-bottom:12px; }}
  .ba-photos {{ display:flex; align-items:center; gap:8px; margin-bottom:14px; }}
  .ba-photo-col {{ flex:1; position:relative; }}
  .ba-photo-col img {{ border-radius:8px; aspect-ratio:3/4; object-fit:cover; width:100%; }}
  .ba-photo-placeholder {{ aspect-ratio:3/4; background:var(--paper); border-radius:8px; }}
  .ba-label {{ position:absolute; top:6px; left:6px; background:rgba(0,0,0,.55); color:#fff; font-size:12px; font-weight:700; padding:3px 9px; border-radius:4px; z-index:1; letter-spacing:.04em; }}
  .ba-label-after {{ background:var(--primary); }}
  .ba-arrow {{ color:var(--primary); font-size:18px; flex-shrink:0; }}
  .ba-stats {{ display:flex; gap:10px; margin-bottom:12px; }}
  .ba-stat {{ flex:1; background:var(--paper); border-radius:8px; padding:12px; text-align:center; }}
  .ba-stat-label {{ display:block; font-size:14px; color:var(--ink); opacity:.6; }}
  .ba-stat-value {{ display:block; font-size:26px; font-weight:800; color:var(--accent); font-variant-numeric:tabular-nums; }}
  .ba-stat-value small {{ font-size:14px; font-weight:700; }}
  .ba-stat-sub {{ display:block; font-size:13px; color:var(--ink); opacity:.5; font-variant-numeric:tabular-nums; }}
  .ba-comment {{ font-size:15px; color:var(--ink); opacity:.8; line-height:1.7; border-left:2px solid var(--primary); padding-left:12px; }}
  .ba-disclaimer {{ font-size:12px; color:var(--ink); opacity:.4; margin-top:10px; }}

  /* ── 院長プロフィール ── */
  .owner-card {{ text-align:center; background:#fff; }}
  .owner-photo {{ width:140px; height:140px; border-radius:50%; object-fit:cover; margin:0 auto 18px; border:3px solid #fff; box-shadow:0 4px 14px rgba(0,0,0,.1); }}
  .owner-name {{ font-family:var(--font-display); font-size:20px; font-weight:800; margin-bottom:12px; }}
  .owner-facts {{ list-style:none; padding:0; margin:0 0 16px; font-size:15px; }}
  .owner-facts li {{ display:inline-block; background:#fff; border:1px solid var(--hairline); border-radius:var(--radius); padding:5px 13px; margin:3px; }}
  .owner-quals {{ list-style:none; padding:0; margin:0 0 20px; text-align:left; max-width:360px; margin-left:auto; margin-right:auto; }}
  .owner-quals li {{ font-size:15px; color:var(--ink); opacity:.78; padding:6px 0 6px 20px; position:relative; }}
  .owner-quals li::before {{ content:"—"; color:var(--primary); position:absolute; left:0; opacity:1; }}
  .owner-message {{ font-size:15px; color:var(--ink); opacity:.85; line-height:1.85; text-align:left; position:relative; padding:20px 22px; background:#fff; border-radius:6px; }}
  .owner-message::before {{ content:"“"; font-family:var(--font-display); font-size:38px; color:var(--primary); opacity:.4; position:absolute; top:-4px; left:8px; }}

  /* ── お客様の声 ── */
  .voice-card {{ background:var(--paper); border-radius:10px; padding:16px 18px; margin-bottom:12px; text-align:left; }}
  .voice-name {{ font-size:15px; font-weight:700; color:var(--primary-dark); margin-bottom:8px; }}
  .voice-comment {{ font-size:15px; color:var(--ink); opacity:.82; line-height:1.75; }}

  /* ── FAQ ── */
  .faq-item {{ padding:16px 0; border-bottom:1px solid var(--hairline); text-align:left; }}
  .faq-q {{ font-weight:800; font-size:17px; margin-bottom:8px; display:flex; gap:8px; }}
  .faq-a {{ font-size:15px; color:var(--ink); opacity:.72; line-height:1.75; display:flex; gap:8px; }}
  .faq-mark {{ flex-shrink:0; font-weight:800; color:var(--primary); }}
  .faq-mark-a {{ color:var(--accent); }}

  .shop-info p {{ font-size:15px; color:var(--ink); opacity:.78; line-height:2; margin-bottom:16px; text-align:left; }}

  footer {{ text-align:center; padding:26px 22px 44px; font-size:13px; color:var(--ink); opacity:.4; }}
</style>
</head>
<body>
<div class="wrap">

  <div class="hero">
    {f'<img src="{hero_composite}" class="hero-composite" alt="{_esc(shop_name)}">' if hero_composite else f'''<div class="hero-fallback">
      <span class="hero-lead">{_esc(hero_lead)}</span>
      <h1 class="hero-emphasis">{_esc(hero_emphasis)}</h1>
      <p class="hero-sub">{_esc(sub_copy)}</p>
    </div>'''}
  </div>

  {cta_block()}

  <div class="section">
    {section_title("こんなお悩みありませんか？")}
    <div class="pain-grid">{pain_html}</div>
    {f'''<div class="trust-block">
      <div class="trust-illust"><img src="{_trust_img}" alt=""></div>
      <div class="trust-text">そのお悩み、諦めずに<br><em>{_esc(shop_name)}</em>にお任せください。</div>
    </div>''' if _trust_img else ""}
  </div>

  {f'''<div class="section">
    {section_title(f"{shop_name}が選ばれる理由")}
    {points_html}
  </div>''' if points_html else ""}

  {f'''<div class="section">
    {section_title("お客様の変化")}
    {cases_html}
  </div>''' if cases_html else ""}

  {cta_block()}

  <div class="section owner-card">
    {section_title(f"{shop_name}について")}
    {f'<img src="{owner_photo}" class="owner-photo" alt="{_esc(owner_name)}">' if owner_photo else ""}
    {f'<div class="owner-name">{_esc(owner_name)}</div>' if owner_name else ""}
    {f'<ul class="owner-facts">{owner_facts_html}</ul>' if owner_facts_html else ""}
    {f'<ul class="owner-quals">{owner_quals_html}</ul>' if owner_quals_html else ""}
    {f'<p class="owner-message">{_esc(owner_message)}</p>' if owner_message else ""}
  </div>

  {f'''<div class="section">
    {section_title("お客様の声")}
    {voice_html}
  </div>''' if voice_html else ""}

  {f'''<div class="section">
    {section_title("よくある質問")}
    {faq_html}
  </div>''' if faq_html else ""}

  <div class="section shop-info">
    {section_title("店舗情報")}
    <p>
      {_esc(shop_name)}<br>
      {_esc(address)}<br>
      {f"営業時間：{_esc(open_hours)}<br>" if open_hours else ""}
      {f"定休日：{_esc(regular_holiday)}<br>" if regular_holiday else ""}
      {f"TEL：{_esc(phone)}" if phone else ""}
    </p>
    {map_html}
  </div>

  {cta_block()}

  <footer>&copy; {_esc(shop_name)}</footer>
</div>
</body>
</html>"""
    return html_out
