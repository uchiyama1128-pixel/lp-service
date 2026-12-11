"""画像LP（ポップピンク版）を院ごとに作って Xserver に公開する

ヒアリング内容と院長写真から 04/11/13 を差し替え、残りは共通画像のまま、
index.html と images/ をまとめて /diet-{url_slug}/ にFTPSでアップする。
"""
from __future__ import annotations

import ftplib
import io
import os
import time
import urllib.parse

from lp.diet_image_personalize import SRC_DIR, personalize
from lp.html_builder_diet_image import SECTIONS_PINK, build_image_lp_html

DEFAULT_LINE_URL = "https://line.me/R/ti/p/@example"


def build_files(hearing: dict, owner_photo: bytes, line_url: str = "") -> dict[str, bytes]:
    """公開するファイル一式 {公開パス: バイト列}"""
    custom = personalize(hearing, owner_photo)
    files: dict[str, bytes] = {}
    for s in SECTIONS_PINK:
        name = s["file"]
        files[f"images/{name}"] = custom.get(name) or (SRC_DIR / name).read_bytes()
    html = build_image_lp_html(
        line_url or DEFAULT_LINE_URL,
        map_query=hearing.get("address", ""),
        title=f"{hearing.get('shop_name', '')}の整体ダイエット",
        variant="pink",
        noindex=True,
        asset_base="images/",
    )
    # 作り直したときにブラウザが古い画像を出さないよう、画像URLに版を付ける
    ver = time.strftime("%Y%m%d%H%M%S")
    html = html.replace('.jpg"', f'.jpg?v={ver}"')
    files["index.html"] = html.encode("utf-8")
    return files


def _ensure_dir(ftp: ftplib.FTP, path: str) -> None:
    try:
        ftp.mkd(path)
    except ftplib.error_perm:
        pass


def deploy(files: dict[str, bytes], slug: str) -> str:
    """files を /{slug}/ 以下に上書きアップロードして公開URLを返す"""
    host = os.getenv("XSERVER_FTP_HOST", "")
    user = os.getenv("XSERVER_FTP_USER", "")
    password = os.getenv("XSERVER_FTP_PASS", "")
    base_url = os.getenv("XSERVER_BASE_URL", "https://visionroom.jp/lp/")
    if not all([host, user, password]):
        raise ValueError("FTP認証情報が設定されていません")
    with ftplib.FTP_TLS() as ftp:
        ftp.connect(host, 21, timeout=30)
        ftp.auth()
        ftp.login(user, password)
        ftp.prot_p()
        ftp.set_pasv(True)
        root = "/" + slug
        _ensure_dir(ftp, root)
        for d in sorted({p.rsplit("/", 1)[0] for p in files if "/" in p}):
            _ensure_dir(ftp, f"{root}/{d}")
        # 画像を先に上げ、最後にindex.htmlを差し替える（途中で見られても画像切れにしない）
        for path in sorted(files, key=lambda p: p == "index.html"):
            ftp.storbinary(f"STOR {root}/{path}", io.BytesIO(files[path]))
    return base_url.rstrip("/") + "/" + urllib.parse.quote(slug) + "/"


def generate_and_deploy(hearing: dict, owner_photo: bytes, line_url: str = "") -> str:
    slug = f"diet-{hearing['url_slug']}"
    return deploy(build_files(hearing, owner_photo, line_url), slug)
