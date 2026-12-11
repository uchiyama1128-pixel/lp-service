"""管理シート「ステップ配信」タブ → lp/assets/diet/step_messages.json に書き出す

使い方（~/ai-company/tools の認証情報を使う）:
  /usr/bin/python3 tools/sync_diet_steps.py [durations.txt]

durations.txt（"day1_female 354.4 ..." の行）を渡すと、動画カードの「約N分」を男女の長い方で更新する。
渡さなければ既存JSONの minutes を引き継ぐ。
"""
import json
import math
import re
import sys
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SHEET_ID = "19Y_ZiPLkZAwp0Tw5m_4cnAb6qAgHwgXHoSqSjELECzE"
TOKEN = Path.home() / "ai-company" / "tools" / "slides_token.json"
OUT = Path(__file__).resolve().parent.parent / "lp" / "assets" / "diet" / "step_messages.json"


def title_for(day: int, theme: str) -> str:
    if day == 7:
        return "7日目｜6人に共通していたこと"
    m = re.match(r"(\S+?さん)（仮名）(\d+)歳", theme)
    return f"{day}日目｜{m.group(1)}（{m.group(2)}歳）の話" if m else f"{day}日目の動画"


def main():
    minutes = {}
    if OUT.exists():
        minutes = {s["day"]: s["minutes"] for s in json.loads(OUT.read_text(encoding="utf-8"))}
    if len(sys.argv) > 1:
        secs: dict[int, float] = {}
        for line in Path(sys.argv[1]).read_text().splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[0].startswith("day"):
                d = int(parts[0][3])
                secs[d] = max(secs.get(d, 0), float(parts[1]))
        minutes.update({d: max(1, math.ceil(s / 60)) for d, s in secs.items()})

    sheets = build("sheets", "v4", credentials=Credentials.from_authorized_user_file(str(TOKEN))).spreadsheets()
    rows = sheets.values().get(spreadsheetId=SHEET_ID, range="ステップ配信!A2:H8").execute().get("values", [])
    steps = []
    for r in rows:
        day = int(r[0])
        steps.append({"day": day, "title": title_for(day, r[3]), "minutes": minutes.get(day, 0), "text": r[7]})
    OUT.write_text(json.dumps(steps, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(steps)} days)")


if __name__ == "__main__":
    main()
