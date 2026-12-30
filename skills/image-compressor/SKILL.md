---
name: image-compressor
description: 添付された複数の画像を一括で圧縮・リサイズするスキル。「画像を圧縮して」「このスクショを軽くして」「リサイズして」「画像を小さくして」などのリクエストで使用する。Pillowで長辺1920pxにリサイズし、JPEG/PNGで出力先ディレクトリに保存する。
license: MIT
compatibility: Python 3 と pillow / python-dotenv が必要（Pillow 13 は Python 3.11 以上）
metadata:
  author: shohei
  version: "1.1.0"
---

# 画像圧縮・リサイズ

添付された画像を一括で圧縮・リサイズして出力先ディレクトリに保存するスキル。

## 実行手順

1. ユーザーが添付した画像パスを収集する
2. ユーザーの指示から出力フォーマット（`jpg` / `png`）、長辺サイズ、品質などの指定を抽出する
3. 以下のコマンドを実行する

   基本（元の拡張子を維持、長辺1920px）:

   ```bash
   python .claude/skills/image-compressor/scripts/compress_images.py "画像1" "画像2" "画像3"
   ```

   JPGで出力:

   ```bash
   python .claude/skills/image-compressor/scripts/compress_images.py "画像1" "画像2" --format jpg
   ```

   PNGで出力、長辺1280px、品質90:

   ```bash
   python .claude/skills/image-compressor/scripts/compress_images.py "画像1" --format png --max-size 1280 --quality 90
   ```

4. 出力パスと圧縮結果をユーザーに報告する。スクリプトは画像ごとに元のサイズ・出力サイズ・増減率を表示する。単色の多いスクリーンショットなど、PNG のまま縮小するとファイルサイズが増えることがあるので、増えた場合はその旨を伝え、`--format jpg` を提案する

## 引数

| 引数         | 説明                              | デフォルト       |
| ------------ | --------------------------------- | ---------------- |
| `images`     | 入力画像パス（可変長・必須）      | —                |
| `--format`   | 出力フォーマット（`jpg` / `png`） | 元の拡張子を維持 |
| `--max-size` | 長辺の最大ピクセル数              | `1920`           |
| `--quality`  | JPEG品質（1-100）                 | `85`             |

## 設定

プロジェクトルートの `.env` に以下の環境変数を設定する（任意。未設定時はデフォルト値を使用）:

```text
IMAGE_COMPRESS_OUTPUT_PATH=images/compressed
```

| 変数名                       | 説明                                                  |
| ---------------------------- | ----------------------------------------------------- |
| `IMAGE_COMPRESS_OUTPUT_PATH` | 出力先ディレクトリ（デフォルト: `images/compressed`） |

## 出力

- ファイル名: 元ファイル名をそのまま使う（`photo.jpg` → `photo.jpg`）。同名ファイルが既に存在する場合のみ `_1`, `_2` … と連番を付与
- 保存先: プロジェクトルートの `images/compressed/`（`IMAGE_COMPRESS_OUTPUT_PATH` で変更可）
- JPEG出力時、RGBA画像は白背景で合成してRGBに変換する
- 長辺が `--max-size` 以下の場合はリサイズせず圧縮のみ行う
- 写真の向き（EXIF の Orientation）は画素に反映してから保存する。撮影日時や位置情報などの EXIF は出力に残さない
- カラープロファイル（Display P3 など）は出力に引き継ぐ。CMYK の画像は RGB に変換して保存し、プロファイルは引き継がない
- 拡張子が jpg / jpeg / png 以外の入力（webp など）は、`--format` を指定しなければ JPG で出力する

## 依存パッケージ確認

初回エラー時は以下でインストール:

```bash
pip install pillow python-dotenv
```
