---
name: nano-banana-image-gen
description: Nano Banana（Google Gemini のネイティブ画像生成。デフォルトは Nano Banana 3 = gemini-nano-banana-3）を使って画像を生成・編集するスキル。「画像を生成して」「〇〇のイラストを作って」「Nano Bananaで画像を作って」「グラレコ風の画像を生成して」「この画像を編集して」などのリクエストで使用する。プロンプトを受け取りpythonスクリプトを実行、タイムスタンプ付きPNGを images/generated/ に出力する。Gemini APIキーが必要。
license: MIT
compatibility: Python 3.11 以上と google-genai / pillow / python-dotenv、Gemini API へのネットワークアクセスが必要
metadata:
  author: shohei
  version: "2.0.0"
---

# Nano Banana 画像生成

## 実行手順

1. ユーザーのリクエストから画像生成プロンプトを確定する
2. 入力画像（編集元・参考画像・フレーム画像など）がある場合は `--image` 引数を付ける
3. 縦横比や解像度の指定がある場合は `--aspect-ratio` / `--image-size` を付ける
4. 以下のコマンドを実行する

   テキストのみ:

   ```bash
   python .claude/skills/nano-banana-image-gen/scripts/nano_banana_gen.py "プロンプトテキスト"
   ```

   画像+テキスト:

   ```bash
   python .claude/skills/nano-banana-image-gen/scripts/nano_banana_gen.py "プロンプトテキスト" --image "画像パス"
   ```

   画像複数+テキスト:

   ```bash
   python .claude/skills/nano-banana-image-gen/scripts/nano_banana_gen.py "プロンプトテキスト" --image "画像1" --image "画像2"
   ```

   縦横比・解像度を指定:

   ```bash
   python .claude/skills/nano-banana-image-gen/scripts/nano_banana_gen.py "プロンプトテキスト" --aspect-ratio 16:9 --image-size 2K
   ```

5. 出力パスを確認してユーザーに報告する

スクリプトのパスは、スキルをインストールした場所に合わせて読み替える（例: `.agents/skills/nano-banana-image-gen/scripts/nano_banana_gen.py`）。

## 引数

| 引数             | 説明                                                                   | デフォルト                             |
| ---------------- | ---------------------------------------------------------------------- | -------------------------------------- |
| `prompt`         | 画像生成プロンプト（必須）                                             | —                                      |
| `--image`        | 入力画像パス。複数回指定できる                                         | なし                                   |
| `--model`        | モデルID                                                               | `GEMINI_IMAGE_MODEL` → `gemini-nano-banana-3` |
| `--aspect-ratio` | アスペクト比（`1:1` / `16:9` / `9:16` / `4:3` / `3:4` など）           | 入力画像に合わせる。なければ `1:1`     |
| `--image-size`   | 出力解像度（`1K` / `2K` / `4K` など。対応値はモデルによる）            | モデルのデフォルト（`1K`）             |

## モデル

2026年12月時点の Gemini API の画像生成モデル。デフォルトは Nano Banana 3。

| 通称               | モデルID                      | 向いている用途                                                 |
| ------------------ | ----------------------------- | -------------------------------------------------------------- |
| Nano Banana 3      | `gemini-nano-banana-3`        | 新規用途の第一選択。透過PNG、レイヤー分解、最大8K              |
| Nano Banana 2.1    | `gemini-nano-banana-2.1`      | Nano Banana 2 の改良版。速度とコストを抑えた生成・編集         |
| Nano Banana Pro    | `gemini-3-pro-image`          | 複雑な指示、文字の多い図版、ブランドの一貫性が必要な画像       |
| Nano Banana 2 Lite | `gemini-3.1-flash-lite-image` | 最速・最安。大量生成。複数の参考画像や連続編集には向かない     |

- 旧版のスクリプトが使っていた `gemini-3.1-flash-image-preview` は2026年6月25日に提供終了した。
- モデルは入れ替わりが早い。エラーでモデルIDが無効と分かった場合は [画像生成のドキュメント](https://ai.google.dev/gemini-api/docs/image-generation) で現行のモデルIDを確認し、`--model` か `GEMINI_IMAGE_MODEL` で指定する。
- 生成画像には SynthID の電子透かしが入る。

## 設定

プロジェクトルートの `.env` に以下の環境変数を設定する:

```text
GEMINI_API_KEY=your_api_key_here
GENERATED_IMAGE_OUTPUT_PATH=images/generated
```

| 変数名                        | 説明                                                 |
| ----------------------------- | ---------------------------------------------------- |
| `GEMINI_API_KEY`              | Google Gemini APIキー（必須）                        |
| `GENERATED_IMAGE_OUTPUT_PATH` | 出力先ディレクトリ（デフォルト: `images/generated`） |
| `GEMINI_IMAGE_MODEL`          | 使用するモデルID（任意。`--model` が優先）           |

セキュリティ: `.env` をプロジェクトルートに置く場合は、`.claude/settings.json` の `permissions.deny` に `.env` を追加して、AIが読み込めないようにすること。このスキルを実行するときも `.env` の中身を読んだり表示したりしない。

```json
{
  "permissions": {
    "deny": ["Read(.env)", "Read(.env.*)"]
  }
}
```

## 出力

- ファイル名: `YYYYMMDD_HHMMSS.png`
- 保存先: プロジェクトルートの `images/generated/`（`GENERATED_IMAGE_OUTPUT_PATH` で変更可）

## 依存パッケージ確認

Python 3.11 以上が必要（`google-genai` の要件）。初回エラー時は以下でインストール:

```bash
pip install -U google-genai pillow python-dotenv
```

## エラー時の対応

| 症状                               | 対応                                                                                   |
| ---------------------------------- | -------------------------------------------------------------------------------------- |
| `GEMINI_API_KEY が .env に設定されていません` | ユーザーに `.env` への設定を依頼する（キーの値を会話に貼らせない）              |
| モデルが見つからない・提供終了     | 上の表か公式ドキュメントで現行のモデルIDを確認し、`--model` で指定して再実行する       |
| `画像データが返されませんでした`   | 標準エラーに出る `finish_reason` とモデルの応答を確認し、プロンプトを直して再実行する  |
