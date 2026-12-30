#!/usr/bin/env python
"""
Nano Banana (Gemini ネイティブ画像生成) スクリプト

使い方:
  テキストのみ: python nano_banana_gen.py "プロンプトテキスト"
  画像1枚:      python nano_banana_gen.py "プロンプトテキスト" --image "画像パス"
  画像複数:     python nano_banana_gen.py "プロンプトテキスト" --image "画像1" --image "画像2"
  比率・解像度: python nano_banana_gen.py "プロンプトテキスト" --aspect-ratio 16:9 --image-size 2K
  モデル指定:   python nano_banana_gen.py "プロンプトテキスト" --model gemini-3-pro-image

モデルの優先順位: --model > 環境変数 GEMINI_IMAGE_MODEL > DEFAULT_MODEL
"""

import argparse
import os
import sys
from datetime import datetime
from io import BytesIO
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image

DEFAULT_MODEL = "gemini-nano-banana-3"

# .env を読み込む（ルートから実行することを前提）
project_root = Path.cwd()
env_path = project_root / ".env"
load_dotenv(dotenv_path=env_path)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OUTPUT_DIR = os.getenv("GENERATED_IMAGE_OUTPUT_PATH", "images/generated")

parser = argparse.ArgumentParser(description="Nano Banana 画像生成")
parser.add_argument("prompt", help="画像生成プロンプト")
parser.add_argument("--image", help="入力画像パス（複数指定可）", action="append", default=[])
parser.add_argument(
    "--model",
    default=os.getenv("GEMINI_IMAGE_MODEL") or DEFAULT_MODEL,
    help=f"モデルID（デフォルト: {DEFAULT_MODEL}。環境変数 GEMINI_IMAGE_MODEL でも指定可）",
)
parser.add_argument(
    "--aspect-ratio",
    default=None,
    help="アスペクト比（例: 1:1, 16:9, 9:16, 4:3, 3:4）。未指定時は入力画像に合わせるか 1:1",
)
parser.add_argument(
    "--image-size",
    default=None,
    help="出力解像度（例: 1K, 2K, 4K）。対応値はモデルによる。未指定時はモデルのデフォルト",
)
args = parser.parse_args()

if not GEMINI_API_KEY:
    print("エラー: GEMINI_API_KEY が .env に設定されていません", file=sys.stderr)
    sys.exit(1)

# 出力ディレクトリを作成（プロジェクトルート基準）
output_dir = project_root / OUTPUT_DIR
output_dir.mkdir(parents=True, exist_ok=True)

# タイムスタンプ付きファイル名
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_path = output_dir / f"{timestamp}.png"

# コンテンツを組み立て
contents = []
for img_arg in args.image:
    image_path = Path(img_arg).expanduser()
    if not image_path.is_absolute():
        image_path = project_root / image_path
    if not image_path.exists():
        print(f"エラー: 画像ファイルが見つかりません: {image_path}", file=sys.stderr)
        sys.exit(1)
    contents.append(Image.open(image_path))
    print(f"入力画像: {image_path}")

contents.append(args.prompt)

config_kwargs = {"response_modalities": ["IMAGE"]}
image_config_kwargs = {}
if args.aspect_ratio:
    image_config_kwargs["aspect_ratio"] = args.aspect_ratio
if args.image_size:
    image_config_kwargs["image_size"] = args.image_size
if image_config_kwargs:
    config_kwargs["image_config"] = types.ImageConfig(**image_config_kwargs)

client = genai.Client(api_key=GEMINI_API_KEY)

print(f"モデル: {args.model}")
print(f"生成中: {args.prompt}")

try:
    response = client.models.generate_content(
        model=args.model,
        contents=contents,
        config=types.GenerateContentConfig(**config_kwargs),
    )
except Exception as exc:
    print(f"エラー: 画像生成に失敗しました: {exc}", file=sys.stderr)
    print(
        "モデルIDが廃止されている場合は --model または GEMINI_IMAGE_MODEL で現行のモデルを指定してください: "
        "https://ai.google.dev/gemini-api/docs/image-generation",
        file=sys.stderr,
    )
    sys.exit(1)

candidates = response.candidates or []
parts = []
if candidates and candidates[0].content and candidates[0].content.parts:
    parts = candidates[0].content.parts

# 画像を保存
for part in parts:
    if part.inline_data and part.inline_data.data:
        img = Image.open(BytesIO(part.inline_data.data))
        img.save(output_path)
        print(f"保存完了: {output_path}")
        sys.exit(0)

print("エラー: 画像データが返されませんでした", file=sys.stderr)
if candidates and candidates[0].finish_reason:
    print(f"finish_reason: {candidates[0].finish_reason}", file=sys.stderr)
if response.prompt_feedback:
    print(f"prompt_feedback: {response.prompt_feedback}", file=sys.stderr)
for part in parts:
    if part.text:
        print(f"モデルの応答: {part.text}", file=sys.stderr)
sys.exit(1)
