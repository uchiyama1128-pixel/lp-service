"""OpenAI画像生成の汎用ラッパー。

MARUNAGE以外のプロジェクトでも使い回せるよう、この案件固有のロジックを
一切含まない薄いラッパーにしてある。呼び出し側でプロンプトを組み立て、
ここでは「プロンプト文字列→画像バイト列」の変換だけを担う。
"""
import os

import openai

DEFAULT_MODEL = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1")


def generate_image(
    prompt: str,
    size: str = "1024x1536",
    quality: str = "high",
    model: str | None = None,
) -> bytes:
    """プロンプトから画像を1枚生成し、PNGバイト列を返す。

    size: "1024x1024" / "1024x1536"（縦長） / "1536x1024"（横長） など
    quality: "low" / "medium" / "high"
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY が設定されていません")

    client = openai.OpenAI(api_key=api_key)
    result = client.images.generate(
        model=model or DEFAULT_MODEL,
        prompt=prompt,
        size=size,
        quality=quality,
        n=1,
    )
    import base64
    b64 = result.data[0].b64_json
    return base64.b64decode(b64)
