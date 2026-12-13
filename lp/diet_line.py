"""整体ダイエット 7日間ステップLINE（院ごとに line-harness へ登録する）

- 本文は管理シート「ステップ配信」タブを assets/diet/step_messages.json に書き出したもの
  （tools/sync_diet_steps.py で同期）。{{院名}}・{{院長名}} はここで差し込み、
  {{name}} は line-harness が配信時に友だちの表示名へ置き換える。
- 動画は Flex メッセージの hero(video) で送る（トーク内で再生・下に予約ボタン）。
  動画ファイルは全院共通で、院長の性別（male/female）でナレーションを出し分ける。
- 配信：1日目は登録直後、2〜7日目は毎日20時（delayMinutes=1440 + deliveryHour=20）。
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import httpx

STEPS_FILE = Path(__file__).parent / "assets" / "diet" / "step_messages.json"
RICHMENU_IMAGE = Path(__file__).parent / "assets" / "diet" / "richmenu_diet.jpg"  # LINEの上限1MBのためJPEG
VIDEO_BASE = os.getenv("DIET_VIDEO_BASE_URL", "https://visionroom.jp/lp/diet-videos/")
DELIVERY_HOUR = 20
PINK = "#E8306E"
LINE_GREEN = "#06C755"
REWATCH_KEYWORD = "体験談動画を見返す"


def load_steps() -> list[dict]:
    return json.loads(STEPS_FILE.read_text(encoding="utf-8"))


def _fill(text: str, h: dict) -> str:
    return (text.replace("{{院名}}", h.get("shop_name", ""))
                .replace("{{院長名}}", h.get("owner_name", "")))


def reserve_action(h: dict) -> dict:
    """予約ボタンのアクション。予約URLが無い院は「予約したい」とトークに送ってもらう"""
    url = (h.get("reserve_url") or "").strip()
    if url:
        return {"type": "uri", "label": "1,980円で予約する", "uri": url}
    return {"type": "message", "label": "1,980円で予約する", "text": "1,980円のカウンセリング＆初回コースを予約したいです"}


def video_flex(step: dict, h: dict, video_base: str = VIDEO_BASE) -> dict:
    gender = "female" if h.get("owner_gender") == "female" else "male"
    name = f"day{step['day']}_{gender}"
    video = f"{video_base.rstrip('/')}/{name}.mp4"
    preview = f"{video_base.rstrip('/')}/{name}.jpg"
    action = reserve_action(h)
    hero = {
        "type": "video", "url": video, "previewUrl": preview, "aspectRatio": "9:16",
        "altContent": {"type": "image", "size": "full", "aspectRatio": "9:16", "aspectMode": "cover", "url": preview},
    }
    if action["type"] == "uri":
        hero["action"] = action  # 再生後に動画の上に出る導線
    return {
        "type": "bubble", "size": "mega", "hero": hero,
        "body": {"type": "box", "layout": "vertical", "spacing": "sm", "contents": [
            {"type": "text", "text": step["title"], "weight": "bold", "size": "md", "wrap": True},
            {"type": "text", "text": f"約{step['minutes']}分・音声ありでご覧ください", "size": "xs", "color": "#888888"},
        ]},
        "footer": {"type": "box", "layout": "vertical", "contents": [
            {"type": "button", "style": "primary", "color": LINE_GREEN, "action": action},
        ]},
    }


def build_harness_steps(h: dict, video_base: str = VIDEO_BASE) -> list[dict]:
    """line-harness の scenario steps（1日あたり テキスト→動画カード の2通）"""
    out = []
    order = 1
    for s in load_steps():
        first = s["day"] == 1
        out.append({
            "stepOrder": order, "messageType": "text", "messageContent": _fill(s["text"], h),
            "delayMinutes": 0 if first else 1440, "deliveryHour": None if first else DELIVERY_HOUR,
        })
        order += 1
        out.append({
            "stepOrder": order, "messageType": "flex",
            "messageContent": json.dumps(video_flex(s, h, video_base), ensure_ascii=False),
            # 時刻指定なし＋delay 0 だと、line-harness が直前のテキストと同じ処理内で続けて送る
            # （20時を指定すると次の定期処理＝約5分後に回ってしまう）
            "delayMinutes": 0, "deliveryHour": None,
        })
        order += 1
    return out


def _headers(key: str) -> dict:
    return {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "marunage-lp-service"}


def register_scenario(harness_url: str, harness_key: str, line_account_id: str, h: dict,
                      video_base: str = VIDEO_BASE) -> str:
    """友だち追加で始まる7日間シナリオを作り直す（同じ院の旧シナリオは削除）。シナリオIDを返す"""
    hd = _headers(harness_key)
    name = f"【{h['shop_name']}】整体ダイエット7日間"
    res = httpx.get(f"{harness_url}/api/scenarios", headers=hd, timeout=15)
    if res.is_success:
        for s in res.json().get("data", []):
            if s.get("name") == name:
                httpx.delete(f"{harness_url}/api/scenarios/{s['id']}", headers=hd, timeout=15)
    res = httpx.post(f"{harness_url}/api/scenarios", headers=hd, timeout=15, json={
        "name": name, "triggerType": "friend_add", "triggerTagId": None,
        "lineAccountId": line_account_id, "isActive": True,
    })
    if not res.is_success:
        raise RuntimeError(f"シナリオ作成失敗: {res.text[:300]}")
    scenario_id = res.json()["data"]["id"]
    for step in build_harness_steps(h, video_base):
        r = httpx.post(f"{harness_url}/api/scenarios/{scenario_id}/steps", headers=hd, json=step, timeout=15)
        if not r.is_success:
            raise RuntimeError(f"ステップ作成失敗 (step{step['stepOrder']}): {r.text[:300]}")
    return scenario_id


def setup_richmenu(token: str, h: dict, lp_url: str, video_base: str = VIDEO_BASE) -> str:
    """3ボタン（予約／動画を見返す／アクセス）のリッチメニューを作って全員の既定にする"""
    import urllib.parse
    api = "https://api.line.me/v2/bot"
    hd = {"Authorization": f"Bearer {token}"}
    map_url = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(
        f"{h.get('shop_name', '')} {h.get('address', '')}")
    reserve = reserve_action(h)
    reserve = {k: v for k, v in reserve.items() if k != "label"}
    w, hh = 2500, 843
    cw = w // 3
    body = {
        "size": {"width": w, "height": hh}, "selected": True,
        "name": f"{h.get('shop_name', '')} ダイエット", "chatBarText": "メニュー",
        "areas": [
            {"bounds": {"x": 0, "y": 0, "width": cw, "height": hh}, "action": reserve},
            {"bounds": {"x": cw, "y": 0, "width": cw, "height": hh},
             "action": {"type": "message", "text": REWATCH_KEYWORD}},  # 自動返信でその人専用の見返しページを返す
            {"bounds": {"x": cw * 2, "y": 0, "width": w - cw * 2, "height": hh},
             "action": {"type": "uri", "uri": map_url}},
        ],
    }
    r = httpx.post(f"{api}/richmenu", headers={**hd, "Content-Type": "application/json"}, json=body, timeout=15)
    r.raise_for_status()
    rid = r.json()["richMenuId"]
    r = httpx.post(f"https://api-data.line.me/v2/bot/richmenu/{rid}/content",
                   headers={**hd, "Content-Type": "image/jpeg"}, content=RICHMENU_IMAGE.read_bytes(), timeout=30)
    r.raise_for_status()
    httpx.post(f"{api}/user/all/richmenu/{rid}", headers=hd, timeout=15).raise_for_status()
    prev = h.get("_rich_menu_id")
    if prev and prev != rid:  # 作り直したときは前のメニューを消す（LINE側の上限1000件対策）
        httpx.delete(f"{api}/richmenu/{prev}", headers=hd, timeout=15)
    return rid


def friend_add_url(token: str) -> str:
    """LINEのネイティブ友だち追加URL（https://line.me/R/ti/p/@xxxx）"""
    r = httpx.get("https://api.line.me/v2/bot/info", headers={"Authorization": f"Bearer {token}"}, timeout=10)
    r.raise_for_status()
    return f"https://line.me/R/ti/p/{r.json()['basicId']}"


# ── 「体験談動画を見返す」：届いた日の動画だけを見せる ─────────────────
# リッチメニューは全員共通のURLしか持てないので、ボタンはキーワード送信にし、
# line-harness の自動返信（{{friend_id}} を差し込める）でその人専用のページURLを返す。
# 自動返信の管理APIはないため、line-harness と共有のD1（auto_replies）に直接登録する。

def rewatch_reply_flex(page_url: str) -> dict:
    return {
        "type": "bubble",
        "body": {"type": "box", "layout": "vertical", "spacing": "sm", "contents": [
            {"type": "text", "text": "これまでにお送りした体験談動画です", "weight": "bold", "size": "md", "wrap": True},
            {"type": "text", "text": "見逃した日の動画も、こちらからまとめてご覧いただけます。", "size": "sm",
             "color": "#666666", "wrap": True},
        ]},
        "footer": {"type": "box", "layout": "vertical", "contents": [
            {"type": "button", "style": "primary", "color": PINK,
             "action": {"type": "uri", "label": "動画を見返す", "uri": page_url}},
        ]},
    }


def register_rewatch_reply(d1q, line_account_id: str, public_base: str, slug: str) -> None:
    """院のアカウント専用の自動返信を作り直す。d1q は server._d1q（SQL, params）"""
    import uuid
    url = f"{public_base.rstrip('/')}/diet/rewatch/{slug}?f={{{{friend_id}}}}"
    d1q("DELETE FROM auto_replies WHERE line_account_id = ? AND keyword = ?", [line_account_id, REWATCH_KEYWORD])
    d1q("INSERT INTO auto_replies (id, keyword, match_type, response_type, response_content, is_active, line_account_id) "
        "VALUES (?, ?, 'exact', 'flex', ?, 1, ?)",
        [uuid.uuid4().hex, REWATCH_KEYWORD, json.dumps(rewatch_reply_flex(url), ensure_ascii=False), line_account_id])
    rows = d1q("SELECT id FROM auto_replies WHERE line_account_id = ? AND keyword = ?", [line_account_id, REWATCH_KEYWORD])
    if not rows:
        raise RuntimeError("自動返信（体験談動画を見返す）を登録できませんでした")


def delivered_days(d1q, friend_id: str) -> list[int]:
    """その友だちに実際に配信済みの動画の日目（配信ログの動画URLから判定）"""
    import re
    rows = d1q("SELECT content FROM messages_log WHERE friend_id = ? AND direction = 'outgoing' "
               "AND message_type = 'flex' AND content LIKE '%diet-videos/day%'", [friend_id])
    days = set()
    for r in rows:
        days.update(int(d) for d in re.findall(r"diet-videos/day(\d)_(?:male|female)\.mp4", r.get("content", "")))
    return sorted(days)


def rewatch_page_html(h: dict, days: list[int], video_base: str = VIDEO_BASE) -> str:
    import html as _h
    gender = "female" if h.get("owner_gender") == "female" else "male"
    base = video_base.rstrip("/")
    steps = {s["day"]: s for s in load_steps()}
    action = reserve_action(h)
    reserve = (f'<a class="btn" href="{_h.escape(action["uri"])}">1,980円で予約する</a>'
               if action["type"] == "uri" else "")
    items = "".join(
        f'<section><h2>{_h.escape(steps[d]["title"])}</h2><p>約{steps[d]["minutes"]}分</p>'
        f'<video controls playsinline preload="none" poster="{base}/day{d}_{gender}.jpg" '
        f'src="{base}/day{d}_{gender}.mp4"></video></section>'
        for d in days if d in steps)
    nxt = next((d for d in sorted(steps) if d not in days), None)
    note = (f'<p class="next">{nxt}日目の動画は、届き次第ここに追加されます。</p>' if nxt and days else "")
    if not days:
        items = '<p class="empty">まだお届けした動画はありません。</p>'
    shop = _h.escape(h.get("shop_name", ""))
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>体験談動画｜{shop}</title>
<style>body{{margin:0;font-family:-apple-system,"Hiragino Sans",sans-serif;background:#FCE4EC;color:#333}}
header{{background:{PINK};color:#fff;text-align:center;padding:16px;font-size:18px;font-weight:bold}}
main{{max-width:480px;margin:0 auto;padding:12px 12px 90px}}
section{{background:#fff;border-radius:14px;padding:14px;margin:14px 0}}
h2{{font-size:17px;margin:0 0 4px}}section p{{margin:0 0 10px;color:#888;font-size:13px}}
video{{width:100%;aspect-ratio:9/16;border-radius:10px;background:#000}}
.next,.empty{{text-align:center;color:#888;font-size:14px;margin:20px 0}}
.btn{{position:fixed;left:12px;right:12px;bottom:14px;max-width:456px;margin:0 auto;display:block;text-align:center;
background:{LINE_GREEN};color:#fff;font-weight:bold;font-size:18px;padding:16px;border-radius:999px;text-decoration:none;
box-shadow:0 4px 12px rgba(0,0,0,.15)}}</style></head>
<body><header>{shop}　体験談動画</header><main>{items}{note}</main>{reserve}</body></html>"""
