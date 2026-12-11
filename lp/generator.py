"""ヒアリングシートをもとにLPのライティングを生成するモジュール"""
import os
import json
import anthropic
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

WRITING_GUIDELINES_PATH = Path(__file__).parent.parent / "writing-guidelines.md"


def _load_writing_guidelines() -> str:
    if WRITING_GUIDELINES_PATH.exists():
        return WRITING_GUIDELINES_PATH.read_text(encoding="utf-8")
    return ""


SYSTEM_PROMPT = """あなたはローカル店舗（整体院・サロン・飲食店）専門のLP（ランディングページ）コピーライターです。
Web集客コンサルとして多くの店舗のLPを手がけてきた実績があります。

【役割】
ヒアリングシートの情報をもとに、集客効果の高いLPのライティングを生成します。
読んだ人が「これは自分のための店だ」と感じ、LINEに登録したくなるコピーを書いてください。

【トーンの指針】
- ビジネスライクで誠実な文体を基本とする
- 過度にカジュアルな口語や砕けた表現は避ける
- 信頼感・専門性・実績を前面に出す
- 「です・ます」調で統一し、丁寧かつ簡潔に
- 感情に訴えつつも、落ち着いた説得力のある表現を心がける"""


def generate_lp_copy(hearing: dict) -> dict:
    """
    ヒアリングシートをもとにLPの各セクションのコピーを生成する。

    Returns:
        各セクションのコピーを含むdict
    """
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    guidelines = _load_writing_guidelines()

    selected_catchcopy = hearing.get("selected_catchcopy", "")
    catchcopy_instruction = (
        f'※ catch_copyは必ず「{selected_catchcopy}」を使用してください。変更不可。'
        if selected_catchcopy else ""
    )

    prompt = f"""以下のヒアリングシートをもとに、LP（ランディングページ）の各セクションのコピーを生成してください。
{catchcopy_instruction}

【ヒアリングシート】
{json.dumps(hearing, ensure_ascii=False, indent=2)}

【ライティングガイドライン】
{guidelines}

【出力形式】
以下のJSON形式で出力してください。JSONのみ出力し、前後の説明文は不要です。

{{
  "catch_copy": "メインキャッチコピー（20〜30文字。ターゲットの悩みを直撃する一言。意味の区切りで改行したい位置に\\nを入れること。例：「長年の腰痛が、\\nたった1回で変わった。」）",
  "sub_copy": "サブキャッチコピー（30〜50文字。キャッチコピーを補足する文）",
  "pain_section": {{
    "headline": "「こんな悩みありませんか？」セクションの見出し",
    "items": [
      {{"text": "悩み1の見出し（15文字以内）", "sub": "悩み1の補足説明（30〜50文字。体験談調で共感できる文章）"}},
      {{"text": "悩み2の見出し", "sub": "悩み2の補足説明"}},
      {{"text": "悩み3の見出し", "sub": "悩み3の補足説明"}}
    ]
  }},
  "empathy_text": "院の強みを2〜3つ端的に挙げ、最後は「（院名）が解決します。」で締める文章（60〜100文字）。共感より解決の提示を優先する。",
  "solution_section": {{
    "headline": "解決策・サービス紹介セクションの見出し",
    "body": "サービスの説明文（200〜300文字。強みと解決できることを具体的に）",
    "points": [
      {{"title": "理由1の見出し", "body": "説明文（40〜60文字）"}},
      {{"title": "理由2の見出し", "body": "説明文（40〜60文字）"}},
      {{"title": "理由3の見出し", "body": "説明文（40〜60文字）"}},
      {{"title": "理由4の見出し", "body": "説明文（40〜60文字）"}},
      {{"title": "理由5の見出し", "body": "説明文（40〜60文字）"}}
    ]
  }},
  "achievements_section": {{
    "headline": "実績・数字セクションの見出し",
    "items": ["実績1（数字を使って具体的に）", "実績2", "実績3"]
  }},
  "testimonials_section": {{
    "headline": "お客様の声セクションの見出し",
    "items": [
      {{"name": "属性", "comment": "コメント（ヒアリング情報をもとに自然な口語体で。testimonials_aiがtrueの場合は3件AIで作成）"}},
      {{"name": "属性", "comment": "コメント"}},
      {{"name": "属性", "comment": "コメント（testimonials_aiがtrueの場合のみ3件目）"}}
    ]
  }},
  "menu_section": {{
    "headline": "料金・メニューセクションの見出し",
    "lead": "メニュー紹介のリード文（60〜80文字）"
  }},
  "faq_section": {{
    "headline": "よくある質問セクションの見出し"
  }},
  "cta_section": {{
    "headline": "CTAセクションのキャッチコピー（20〜30文字）",
    "body": "行動を後押しする文章（80〜120文字。今すぐLINEに登録したくなるような）",
    "button_text": "ボタンテキスト（10文字以内）",
    "note": "ボタン下の補足テキスト（30〜40文字。安心感を与える一言）"
  }}
}}"""

    import time
    for attempt in range(3):
        try:
            message = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
            )
            break
        except anthropic.APIStatusError as e:
            if e.status_code == 529 and attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue
            raise

    raw = message.content[0].text.strip()

    # JSONブロックの抽出
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    return json.loads(raw)


SYSTEM_PROMPT_DIET = """あなたはダイエット特化型の整体院・サロン専門のLP（ランディングページ）コピーライターです。
MARUNAGEというサービスを通じて、複数の異なる整体院・サロンのLPを量産しています。

【役割】
ヒアリングシートの情報をもとに、集客効果の高いLPのライティングを生成します。
このLPのゴールは「来院」や「有料体験の予約」ではなく「LINE登録」です。
読んだ人が「このLINEに登録して無料ダイエット講座を受け取りたい」と感じるコピーを書いてください。
来院や無料相談は、LINE登録した後のナーチャリングで促す設計なので、LPコピー内で来院を強く煽らないでください。

【他院と同じにならないための最重要ルール】
- solution_section（差別化ポイント）は、必ずヒアリングシートの「strengths（強み）」「owner_qualifications（院長の資格・経歴）」など、その院固有の入力情報から具体的に書くこと
- 「肥満遺伝子検査」「遺伝子検査」など、ヒアリングシートに記載のない施術・検査を勝手に創作しないこと
- 数字の実績（achievements、before/after）は、ヒアリングシートに実際に入力された数値のみを使い、架空の数値を作らないこと。入力が無ければそのセクションは生成しない

【トーンの指針】
- ビジネスライクで誠実な文体を基本とする
- 「です・ます」調で統一し、丁寧かつ簡潔に
- 感情に訴えつつも、落ち着いた説得力のある表現を心がける"""


def generate_lp_copy_diet(hearing: dict) -> dict:
    """ダイエット特化LP用のコピー生成（LINE登録オファー中心、来院を煽らない）"""
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    guidelines = _load_writing_guidelines()

    diet_course_name = hearing.get("diet_course_name") or "1週間で1kg痩せる7ステップ"

    prompt = f"""以下のヒアリングシートをもとに、ダイエット特化型LPの各セクションのコピーを生成してください。
このLPのオファーは「LINE登録で『{diet_course_name}』を無料プレゼント」です。

【ヒアリングシート】
{json.dumps(hearing, ensure_ascii=False, indent=2)}

【ライティングガイドライン】
{guidelines}

【出力形式】
以下のJSON形式で出力してください。JSONのみ出力し、前後の説明文は不要です。

{{
  "hero_ribbon": "ヒーロー最上部の帯に入れる一言フック（15〜25文字。例：『運動なしで-8kg以上痩せたいあなたへ』のように対象者を名指しする形）",
  "hero_headline": {{
    "lead": "見出しの前置き部分（5〜10文字。例：『3ヶ月で』）",
    "emphasis": "見出しの本体・最も強調したい部分（10〜18文字、大きく・色付きで表示される。例：『人生最後のダイエットを』）"
  }},
  "catch_copy": "メインキャッチコピー（20〜30文字。ダイエットの悩みを直撃する一言。改行したい位置に\\nを入れる。titleタグ等の裏方用途にも使うのでhero_headlineと矛盾しない内容にする）",
  "sub_copy": "サブキャッチコピー（30〜50文字。運動なし・食事制限なし等、無理をしない訴求を含める）",
  "pain_section": {{
    "headline": "「こんな悩みありませんか？」セクションの見出し",
    "items": [
      {{"text": "ダイエットの悩み1（15文字以内、体言止め）"}},
      {{"text": "悩み2"}},
      {{"text": "悩み3"}},
      {{"text": "悩み4"}}
    ]
  }},
  "solution_section": {{
    "headline": "「（院名）が選ばれる理由」セクションの見出し",
    "points": [
      {{"title": "差別化ポイント1の見出し（ヒアリングのstrengths/資格から具体的に）", "body": "説明文（40〜60文字）"}},
      {{"title": "差別化ポイント2", "body": "説明文"}},
      {{"title": "差別化ポイント3", "body": "説明文"}}
    ]
  }},
  "testimonials_section": {{
    "headline": "お客様の声セクションの見出し",
    "items": [
      {{"name": "属性", "comment": "コメント（ヒアリングのvoice入力があればそれを自然な口語体に整える。無ければ生成しない）"}}
    ]
  }},
  "faq_section": {{
    "headline": "よくある質問セクションの見出し"
  }},
  "cta_section": {{
    "headline": "LINE登録を後押しするキャッチコピー（20〜30文字）",
    "body": "「{diet_course_name}」を無料で受け取れることを伝える文章（60〜100文字）",
    "note": "登録後いつでもブロックできる旨などの安心材料（20〜30文字）"
  }}
}}"""

    import time
    for attempt in range(3):
        try:
            message = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=4096,
                system=SYSTEM_PROMPT_DIET,
                messages=[{"role": "user", "content": prompt}],
            )
            break
        except anthropic.APIStatusError as e:
            if e.status_code == 529 and attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue
            raise

    raw = message.content[0].text.strip()
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    return json.loads(raw)


# ── 画像生成プロンプト（ヒーロー＋本文セクション共通） ──────────────────
# 2026-08-06時点の最終方針：
# - ヒーローだけでなく本文セクションも丸ごとGPTイメージで生成する（[[project_marunage_diet_pivot]]参照）
# - 全セクションで背景色・イラストタッチ・図形の丸み・雰囲気を統一しないと「切り貼り感」が出ることが
#   実験で判明したため、テーマごとに「画像生成用フルスタイル仕様」を1箇所で管理する
# - 人物は写真ではなく、全セクション共通のイラストキャラクター（マスコット）に統一。
#   実在の院長の性別と矛盾しないよう、hearingのowner_genderをキャラクター描写に反映する
# - 「創作コンテンツ防止」の厳格ルールを毎回のプロンプトに必ず含める（誤字・捏造価格・
#   捏造実績・実写風写真・架空ラベルが繰り返し発生したため）
IMAGE_THEME_SPEC = {
    "orange": {
        "background": "solid warm cream (#FBF6EE)",
        "primary": "terracotta orange (#C85A28)",
        "accent": "brick red (#B4342A)",
        "shape": "moderately rounded corners (not sharp, not pill-shaped) — confident and grounded, not overly soft or playful",
        "mood": "信頼・実直 (trustworthy, sincere, down-to-earth) — avoid cutesy or luxurious styling",
        "font": "太めのゴシック体（サンセリフ）。飾り気のない、しっかりした視認性重視のフォント。",
    },
    "pink": {
        "background": "solid soft blush pink (#FFF3F6)",
        "primary": "coral pink (#E8487A)",
        "accent": "soft lavender purple (#8B6FC0)",
        "shape": "very rounded, pill-shaped corners — soft and bubbly",
        "mood": "ポップ・親しみ (playful, approachable beauty-salon mood)",
        "font": "丸みのある太めの丸ゴシック体。親しみやすく可愛らしい印象のフォント。",
    },
    "gold": {
        "background": "solid ivory (#FBF7F2)",
        "primary": "dusty rose mauve (#B3577A)",
        "accent": "antique gold (#A9822F)",
        "shape": "minimal, mostly sharp/square corners with thin gold rule accents — elegant restraint",
        "mood": "上品・権威 (elegant, authoritative, avoid loud or playful styling)",
        "font": "上品な印象の太めのゴシック体をベースに、数字や強調語だけ品のある太めの明朝体/セリフ体を差し色的に使うのは可。ただし線が細く華奢にならないよう、どのフォントも視認性のある太さを保つこと。",
    },
    "blue": {
        "background": "solid pale sky blue (#F0F8FB)",
        "primary": "clean sky blue (#2E8FBF)",
        "accent": "mint teal (#3FB8A0)",
        "shape": "clean, moderately rounded corners — crisp and clinical, not soft/cutesy",
        "mood": "清潔感・医療的信頼 (clinical, medically trustworthy)",
        "font": "クリーンで太めのゴシック体。清潔感のある、癖のないフォント。",
    },
    "mono": {
        "background": "solid warm light grey (#F5F3F0)",
        "primary": "near-black charcoal (#262220)",
        "accent": "brass gold (#B8963E)",
        "shape": "sharp, square corners — no rounding, editorial and upscale",
        "mood": "高級・都会的 (upscale, urban, avoid playful or cute styling)",
        "font": "シャープで太めの幾何学的ゴシック体、またはエディトリアルな太めのセリフ体。線が細く華奢にならないこと。",
    },
    "yellow": {
        "background": "solid pale cream yellow (#FFFBEA)",
        "primary": "vitamin yellow (#F0A500)",
        "accent": "orange-red (#E8542E)",
        "shape": "very rounded, bouncy corners — energetic and youthful",
        "mood": "元気・若々しさ (energetic, youthful, positive)",
        "font": "丸みのある、力強く太いゴシック体。元気で若々しい印象のフォント。",
    },
}

_MASCOT_BY_GENDER = {
    "illustration": {
        "男性": "親しみやすい男性施術者のイラストキャラクター（30代、黒髪ショート、白衣、優しい笑顔）",
        "女性": "親しみやすい女性施術者のイラストキャラクター（30代、黒髪セミロング、白衣、優しい笑顔）",
    },
    "photoreal": {
        "男性": "白衣を着た30代男性の汎用イメージモデル（ストックフォト風の写真。特定の実在人物の肖像に見えないこと）",
        "女性": "白衣を着た30代女性の汎用イメージモデル（ストックフォト風の写真。特定の実在人物の肖像に見えないこと）",
    },
}

_SILHOUETTE_PERSON = "顔が写らない後ろ姿・逆光のシルエット人物（特定の実在人物と特定できない表現）"

_HERO_MODEL = {
    "illustration": "20代〜30代女性のイラストキャラクター（ダイエットに成功したような、健康的で明るい表情・スタイル）",
    "photoreal": "20代〜30代女性の汎用イメージモデル（ダイエット成功をイメージさせる、健康的で明るい印象のストックフォト風写真。特定の実在人物の肖像に見えないこと）",
}

_STYLE_DESC = {
    "illustration": "テイストはフラットなベクターイラスト（日本のWeb漫画・イラスト風の太い輪郭線とフラットな色面）。実写や3Dレンダリングは使わないでください。",
    "photoreal": "テイストは実写の写真（自然光、上質なライフスタイル/美容クリニック広告のような質感）。イラストや3Dレンダリングにはしないでください。",
}

_PEOPLE_NOTE = {
    "illustration": "人物・施設は必ずイラストで表現し、実写のように見せないでください。",
    "photoreal": "人物は汎用のイメージモデル・ストックフォト表現にとどめ、特定の実在する人物や実在の店舗・施設を装わないでください。",
}


def _image_style_block(
    hearing: dict,
    theme: str,
    style_mode: str = "illustration",
    anonymize_people: bool = False,
    person_override: str | None = None,
) -> str:
    """全セクション共通のスタイル指定ブロックを組み立てる（テーマ＋院長の性別＋実写/イラストのmodeを反映）。
    person_override: 人物描写を院長性別マスコット以外に差し替えたい場合に指定（例: ヒーローの汎用成功モデル）"""
    spec = IMAGE_THEME_SPEC.get(theme, IMAGE_THEME_SPEC["orange"])
    gender = hearing.get("owner_gender") or "男性"
    mascot = _MASCOT_BY_GENDER[style_mode].get(gender, _MASCOT_BY_GENDER[style_mode]["男性"])
    if style_mode == "photoreal" and anonymize_people:
        mascot = _SILHOUETTE_PERSON
    if person_override:
        mascot = person_override

    return f"""整体院が発信する、LINE登録で始められる無料ダイエット講座のLPの一部を制作したい。

背景は{spec['background']}のソリッドカラーで統一してください（他の色のパネルや強いグラデーション、写真背景にはしないでください）。差し色は{spec['primary']}と{spec['accent']}を使ってください。{spec['mood']}な雰囲気で、{spec['shape']}。

{_STYLE_DESC[style_mode]}

人物が必要な場合は{mascot}を使ってください。

フォント: {spec['font']}

実際にプロのデザイナーが作ったLPのような、自然で違和感のない構成・レイアウトにしてください。文言をどう見せるか（バナー・ボタン・吹き出し・そのままの大きな文字など）はお任せします。すべてを同じ形の枠で囲むような単調な処理は避けてください。ボタンの文言などLPとして自然に必要な短い言葉は、多少言い換えたり足したりしてもらって構いません。

ただし以下は守ってください。
・コピーに書かれていない価格・割引・特典・統計数値・店舗名・住所・電話番号は追加しない
・{_PEOPLE_NOTE[style_mode]}"""


def build_section_image_prompt(
    hearing: dict,
    theme: str,
    section_label: str,
    content_lines: list[str],
    style_mode: str = "illustration",
    anonymize_people: bool = False,
) -> str:
    """本文セクション用の画像生成プロンプトを組み立てる汎用関数。
    section_label: セクションの説明（例：「悩み訴求セクション」）。画像内に描画されないよう、
    説明文自体は描かないことを明示してAIに渡す
    content_lines: 画像に含めるべき文言のリスト（見出し・本文・バッジ等）
    style_mode: "illustration"（デフォルト）or "photoreal"
    anonymize_people: photorealモードで人物をシルエット/影表現にする場合True（お客様の声等）"""
    style = _image_style_block(hearing, theme, style_mode, anonymize_people)
    content = chr(10).join(f"・{line}" for line in content_lines if line)
    return f"""{style}

このセクションは「{section_label}」です（このラベル自体は画像内に文字として描かないでください）。

含めるコピーは以下の通りです（このまま使ってください）。
{content}"""


def build_hero_image_prompt(
    hearing: dict,
    copy: dict,
    theme: str = "orange",
    style_mode: str = "illustration",
) -> str:
    """コピー確定後に呼び出す。GPTイメージ等にそのまま貼り付けられるプロンプト文字列を返す。"""
    achievements = hearing.get("achievement_badges", []) or []

    ribbon = copy.get("hero_ribbon", "")
    headline = copy.get("hero_headline", {}) or {}
    lead = headline.get("lead", "")
    emphasis = headline.get("emphasis", "")
    sub_copy = copy.get("sub_copy", "")

    content_lines = [ribbon, lead, emphasis, sub_copy] + achievements
    content_lines = [t for t in content_lines if t]

    style = _image_style_block(hearing, theme, style_mode, person_override=_HERO_MODEL[style_mode])
    content = chr(10).join(f"・{line}" for line in content_lines)
    return f"""{style}

このLPのファーストビュー（ヒーロー画像）から、最初のCTAボタンまでを作ってください。
CTAボタンの文言は「LINE登録で始める」のような自然な言葉で構いません（コピー中の講座名を参考にしてもらってOKです）。ボタンとして分かりやすい見た目（塗りつぶし・角丸など）にしてください。

含めるコピーは以下の通りです（このまま使ってください）。
{content}"""
