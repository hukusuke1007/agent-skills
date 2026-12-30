# Agent Skills

[English](./README.md) | **日本語**

Claude Code や Codex などの AI コーディングエージェントで再利用できる[エージェントスキル](https://agentskills.io)集です。

> [!NOTE]
> ほとんどのスキルは日本語で書かれています（`SKILL.md` の本文、想定している依頼文、出力する文書）。`flutter-riverpod-arch` は英語です。

## スキルを使うと得られるもの

図は左から右へ、手元にあるもの、スキル（青）、スキルが残すもの、の順に読みます。各スキルが何を作るように書かれているかを示したもので、効果を測定した結果ではありません。

### Issue からマージまで

3つのスキルで1つのループになり、`change-impact-detection` がそこへ Issue を足します。コードを書く前に設計を固め、PR は検査が通ってから出し、1つの Issue でうまくいかなかった点は、次の Issue を始める前にスキル・規則・スクリプトで直します。流れの詳細は [docs/issue-development-process.md](./docs/issue-development-process.md) にあります。

```mermaid
flowchart LR
    Issue(["Issue"]) --> Design["issue-design"]
    Design --> DesignOut["設計書と動作確認チェックリスト<br/>未決のことを残さずに実装へ進む"]
    DesignOut --> Impl["issue-implementation"]
    Impl --> ImplOut["作業の単位ごとに1つの PR<br/>検査が全部通ったときだけ push<br/>最後のマージの後に動作確認"]
    ImplOut --> Retro["epic-retrospective"]
    Retro --> RetroOut["工程ごとに見つけた問題<br/>直したスキル・規則・スクリプト"]
    RetroOut -. "次の Issue は<br/>直した状態から始まる" .-> Design
    History(["Git の履歴"]) --> Impact["change-impact-detection"]
    Impact --> ImpactOut["直し漏れがあると失敗する<br/>テスト・型・lint の対応"]
    ImpactOut -. "Issue にする" .-> Design

    classDef skill fill:#dbeafe,stroke:#2563eb,color:#111827
    class Design,Impl,Retro,Impact skill
```

### コードベースでの作業

```mermaid
flowchart LR
    A1(["レビューする PR / MR"]) --> S1["pr-review"] --> O1["図つきのレビュー資料<br/>コメント案（投稿は指示があってから）"]
    A2(["コードを書く作業全般"]) --> S2["coding-rules"] --> O2["小さく、検証済みの変更<br/>コメントが無くても読めるコード"]
    A3(["初めて触るコードベース"]) --> S3["codebase-onboarding"] --> O3["docs/ に置く設計の文書<br/>根拠は ファイル:行 で示す"]
    A4(["コードベースと memory MCP"]) --> S4["knowledge-graph-init"] --> O4["モジュールと依存関係を<br/>登録した知識グラフ"]
    A5(["長くなった AGENTS.md / CLAUDE.md"]) --> S5["claude-md-manager"] --> O5["50行ほどの本体<br/>詳細は rules/ に分割"]
    A6(["Flutter の機能追加"]) --> S6["flutter-riverpod-arch"] --> O6["UI → Use Case → Repository に<br/>沿ったコードとテスト"]
    A7(["ログインのある新しい Web アプリ"]) --> S7["nextjs-better-auth-postgres-docker"] --> O7["Docker で動くローカル環境<br/>Cloud Run へのデプロイ手順"]

    classDef skill fill:#dbeafe,stroke:#2563eb,color:#111827
    class S1,S2,S3,S4,S5,S6,S7 skill
```

### デザイン・メディア・コンプライアンス

```mermaid
flowchart LR
    B1(["URL・画像・テキストの要件"]) --> T1["design-md-generator"] --> P1["公式の lint で検証した<br/>DESIGN.md"]
    B2(["プロンプト"]) --> T2["nano-banana-image-gen"] --> P2["生成・編集した PNG 画像"]
    B3(["大きな画像"]) --> T3["image-compressor"] --> P3["リサイズ・圧縮した画像"]
    B4(["動画・音声ファイル"]) --> T4["media-transcriber"] --> P4["タイムスタンプ付きの全文<br/>別ファイルの要約"]
    B5(["事業での AI 利用についての質問"]) --> T5["meti-ai-guideline"] --> P5["ガイドラインを根拠にした OK/NG の回答<br/>チェックリスト"]

    classDef skill fill:#dbeafe,stroke:#2563eb,color:#111827
    class T1,T2,T3,T4,T5 skill
```

## インストール

このリポジトリのスキルをすべてインストールします:

```bash
npx skills add hukusuke1007/agent-skills
```

必要なスキルだけを入れる場合と、インストールせずに一覧だけ見る場合:

```bash
npx skills add hukusuke1007/agent-skills --skill pr-review --skill coding-rules
npx skills add hukusuke1007/agent-skills --list
```

## 更新

```bash
# インストール済みのスキルをすべて更新
npx skills update

# このリポジトリから入れたスキルだけを更新
npx skills update --source hukusuke1007/agent-skills
```

> [!IMPORTANT]
> 2026年12月に、すべてのスキルをリポジトリのルートから [`skills/`](./skills) の下へ移しました。それより前にインストールしたスキルが `npx skills update` で見つからない場合は、`npx skills add hukusuke1007/agent-skills` で入れ直してください。

## 収録スキル一覧

スキルはすべて [`skills/`](./skills) の下に、1スキル1ディレクトリで置いています。

### 開発の進め方

| スキル | 説明 |
| --- | --- |
| [`issue-design`](./skills/issue-design/SKILL.md) | 実装を伴う Issue や Epic の子 Issue に着手する前に、設計書（対応前後のシーケンス図、DB、決めたこと、未決のこと、作業の単位）と動作確認チェックリストを `tasks/` に作る。利用者の質問と決定を受けるたびに設計書へ反映し、設計を終える条件を満たしたら実装に渡す。 |
| [`issue-implementation`](./skills/issue-implementation/SKILL.md) | `issue-design` で固まった設計を PR 単位で実装する。`PROGRESS.md` で進み具合を管理し、PR ごとに「ブランチ → 実装 → テスト → コンテキストを持たないエージェントのレビュー → 修正 → PR」を繰り返す。CI と同じ検査を上限時間つきで流すスクリプトと、今のコミットで全部成功しているときだけ push を許す PR ゲートのスクリプト付き。 |
| [`epic-retrospective`](./skills/epic-retrospective/SKILL.md) | 子 Issue が終わるたびに、エージェントの会話の記録・`PROGRESS.md`・レビュー結果・チェックリストから工程ごとの問題（裏づけの無い完了の報告、テストの流し忘れ、止まっていた時間、利用者の聞き直し）を取り出し、スキル・規則・スクリプトを直して Epic の指標の表に1行足す。会話の記録（JSONL）を集計するスクリプト付き。 |
| [`change-impact-detection`](./skills/change-impact-detection/SKILL.md) | Git の履歴から、修正の多いファイルと、片方を変えたらもう片方も直す必要があるファイルの組を集計し、いまのコードで確かめたうえで、直し漏れをテスト・型・lint で検知する対応をまとめる。集計のスクリプト付き。 |
| [`pr-review`](./skills/pr-review/SKILL.md) | GitHub の PR と GitLab の MR をレビューし、背景、対応前後のシーケンス図、6観点（デグレード・セキュリティ・パフォーマンス・スケーラビリティ・マイグレーション・テスト）の確認結果、コメント案を `tasks/reviews/` に作成する。投稿は指示があるまで行わない。`gh` が必要（GitLab は `git` と、GitLab の MCP か `glab`）。 |
| [`coding-rules`](./skills/coding-rules/SKILL.md) | AI コーディングエージェント向けの共通コーディングルール。前提確認、最小限の変更、検証に加え、空行と名前によって、コメントに頼らず後から読んで理解できるコードを保つ。 |

### コードベースの把握とエージェントの設定

| スキル | 説明 |
| --- | --- |
| [`codebase-onboarding`](./skills/codebase-onboarding/SKILL.md) | 言語・フレームワークを問わず、コードベースを分析して成果物を `docs/` に分割出力する。C4 図、依存グラフ、ドメインモデル、機能インベントリ、`ファイル:行` を根拠にしたユーザー操作フローの追跡、技術的負債インベントリ、新機能実装ガイド、オンボーディングガイドを生成する。 |
| [`knowledge-graph-init`](./skills/knowledge-graph-init/SKILL.md) | memory MCP（`@modelcontextprotocol/server-memory`）にアーキテクチャ知識グラフを初期作成する。コードベースを調査し、モジュール構成と依存関係を entities / relations として登録する。事前に memory MCP のセットアップが必要（[セットアップ手順](#knowledge-graph-init)）。 |
| [`claude-md-manager`](./skills/claude-md-manager/SKILL.md) | `AGENTS.md` / `CLAUDE.md` を小さく分割して管理する。本体は50行以下を目安にし、詳細なルールは `rules/` に切り出す。実体を `AGENTS.md` に置いて、複数のエージェントで指示を共通化する。 |

### フレームワークのガイド

| スキル | 説明 |
| --- | --- |
| [`flutter-riverpod-arch`](./skills/flutter-riverpod-arch/SKILL.md) | Feature-First の Flutter アーキテクチャを、Riverpod 3（コード生成）・Flutter Hooks・レイヤー分割（UI → Use Case → Repository）・テストパターンで実装する。Flutter 3.50 / Dart 3.14 が対象。 |
| [`nextjs-better-auth-postgres-docker`](./skills/nextjs-better-auth-postgres-docker/SKILL.md) | Next.js 16（App Router）+ Better Auth + PostgreSQL 18 のアプリを Docker でローカル構築し、Google Cloud Run + Cloud SQL + Secret Manager にデプロイする。 |

### デザインとメディア

| スキル | 説明 |
| --- | --- |
| [`design-md-generator`](./skills/design-md-generator/SKILL.md) | URL（CSS 解析）・画像・テキスト要件から、AI コーディングエージェント向けの `DESIGN.md` を生成する。[Google の DESIGN.md 仕様](https://github.com/google-labs-code/design.md)（YAML のデザイントークン + 決まった順のセクション）に沿って出力し、公式の lint で検証する。 |
| [`nano-banana-image-gen`](./skills/nano-banana-image-gen/SKILL.md) | Google Gemini のネイティブ画像生成（Nano Banana）で画像を生成・編集し、タイムスタンプ付き PNG を `images/generated/` に出力する。Gemini API キーが必要。 |
| [`image-compressor`](./skills/image-compressor/SKILL.md) | 複数の画像を Pillow で一括圧縮・リサイズする。デフォルトは長辺 1920px で、元のファイル名を維持（同名がある場合は連番を付ける）。出力フォーマット（JPG/PNG）を指定できる。 |
| [`media-transcriber`](./skills/media-transcriber/SKILL.md) | 動画・音声ファイルを OpenAI Whisper（ローカル）でタイムスタンプ付きに文字起こしし、要約を別の Markdown ファイルに書き出す。モデルは `turbo` がデフォルト。分割粒度は自然分割／N 秒ごと／文単位／単語ごとから選べる。 |

### コンプライアンス

| スキル | 説明 |
| --- | --- |
| [`meti-ai-guideline`](./skills/meti-ai-guideline/SKILL.md) | 経済産業省・総務省「AI事業者ガイドライン」に基づいて、OK/NG 判断・チェックリスト・ガイダンスを回答する。AI 開発者・提供者・利用者の各立場に対応。ガイドライン本文は同梱していない（[セットアップ手順](#meti-ai-guideline)）。 |

## Issue 開発のプロセス

`issue-design` → `issue-implementation` → `epic-retrospective` の3つのスキルで、1つの Issue を設計、実装、振り返りの順に進めます。流れの図解は [docs/issue-development-process.md](./docs/issue-development-process.md) にまとめています。

## セットアップ手順

ここに無いスキルはセットアップ不要です。以下の `skills/<name>/` はこのリポジトリ内のパスです。インストール後は、使っているエージェントのスキル用ディレクトリ（例: `.claude/skills/<name>/`）に置かれます。

### meti-ai-guideline

`references/` ディレクトリは著作権の都合上、このリポジトリには **含まれていません**。PDF をダウンロードして、手動でセットアップする必要があります。

1. [総務省のページ](https://www.soumu.go.jp/main_sosiki/kenkyu/ai_network/02ryutsu20_04000019.html)（各版の資料がまとまっている）か、[経済産業省の第1.2版の公表ページ](https://www.meti.go.jp/shingikai/mono_info_service/ai_shakai_jisso/20260331_report.html)から以下の PDF をダウンロードします:
   - AI事業者ガイドライン（本編）
   - AI事業者ガイドライン活用の手引き
   - AI事業者ガイドライン チェックリスト（別添7）

2. `pdftotext` でテキストを抽出し、以下のように配置します:

   ```text
   skills/meti-ai-guideline/references/
   ├── common_guidelines.md
   ├── ai_developer.md
   ├── ai_provider.md
   ├── ai_user.md
   ├── checklist.md
   └── usage_guide.md
   ```

3. 各ファイルの先頭に出典情報を追記します:

   ```text
   出典: AI事業者ガイドライン（第X.X版）総務省・経済産業省, YYYY年MM月DD日
   ```

### nano-banana-image-gen

Python 3.11 以上と Google Gemini API キーが必要です。プロジェクトルートの `.env` に以下を追加してください:

```text
GEMINI_API_KEY=your_api_key_here
GENERATED_IMAGE_OUTPUT_PATH=images/generated
# 任意。未指定なら gemini-nano-banana-3
# GEMINI_IMAGE_MODEL=gemini-nano-banana-3
```

依存パッケージのインストール:

```bash
pip install -U google-genai pillow python-dotenv
```

#### `.env` を AI に読ませない

Claude Code や Cursor などの AI コーディングツールは、`.env` を読み込み、API キーを含む内容を LLM プロバイダーに送信してしまう可能性があります。Claude Code では、`.claude/settings.json` に以下を追加して防ぎます:

```json
{
  "permissions": {
    "deny": ["Read(.env)", "Read(.env.*)"]
  }
}
```

シークレットを誤ってコミットしないように `.gitignore` にも追加します:

```text
.env
.env.*
!.env.sample
```

### claude-md-manager

`AGENTS.md` / `CLAUDE.md` の肥大化を防ぐため、本体ファイルは **50行以下** を目安にします。それを超える詳細なルールや手順は `rules/` の下に個別の Markdown ファイルとして切り出し、本体には `- パス — 目的` の1行だけを残します。

```text
.
├── AGENTS.md               # 50行以下。パスと目的の参照のみ
├── CLAUDE.md -> AGENTS.md  # シンボリックリンク
└── rules/
    ├── writing_rules.md
    ├── post_patterns.md
    └── ...
```

`CLAUDE.md` は `AGENTS.md` へのシンボリックリンクとして作成します。これにより Claude Code・Codex など複数のエージェントが同じ指示を参照できます。

```bash
ln -s AGENTS.md CLAUDE.md
```

Claude Code v2.1.277 以降は、プロジェクトに `CLAUDE.md` が無ければ `AGENTS.md` を直接読むため、このリンクは必須ではありません。Windows で作業する人がいる場合はシンボリックリンクが扱いにくいので、代わりに `@AGENTS.md` の1行だけを書いた `CLAUDE.md` を置きます。使い分けはスキルの中で説明しています。

### image-compressor

依存パッケージのインストール:

```bash
pip install pillow python-dotenv
```

任意設定です。出力先ディレクトリは、プロジェクトルートの `.env` で指定できます（デフォルトは `images/compressed`）。

```text
IMAGE_COMPRESS_OUTPUT_PATH=images/compressed
```

### media-transcriber

OpenAI Whisper（ローカルで動作）と ffmpeg が必要です。API キーは不要です。

```bash
pip install -U openai-whisper python-dotenv
brew install ffmpeg          # macOS
sudo apt install ffmpeg      # Ubuntu / Debian
```

任意設定です。出力先ディレクトリは、プロジェクトルートの `.env` で指定できます（デフォルトはプロジェクトルート直下）。

```text
TRANSCRIPT_OUTPUT_PATH=transcripts
```

初回実行時は、選択したモデルが `~/.cache/whisper/` にダウンロードされます（`turbo` は約 1.5GB、`large-v3` は約 3GB）。

使い方（スキルを `.claude/skills/` にインストールした場合）:

```bash
# デフォルト（Whisper の自然分割、turbo モデル）
python .claude/skills/media-transcriber/scripts/transcribe.py "meeting.mp4" --language ja

# N 秒ごとに区切る
python .claude/skills/media-transcriber/scripts/transcribe.py "interview.mp3" --language ja --segment-seconds 5

# 文（センテンス）単位で区切る
python .claude/skills/media-transcriber/scripts/transcribe.py "interview.mp3" --language ja --sentence
```

全文（タイムスタンプ付き）が出力されたあと、エージェントが内容を読んで要約を別の Markdown ファイルに書き出します。

### design-md-generator

URL モード（CSS 解析）を使う場合のみ依存パッケージが必要です。画像モードとテキスト要件モードは追加インストール不要です。

```bash
pip install requests
```

使い方は3パターン:

- URL: 「<https://example.com/> を DESIGN.md にして」
- 画像: サムネ・スクショを添付して「これを DESIGN.md 化して」
- テキスト: 「クールでポップな LP 用の DESIGN.md を作って」

生成した結果は公式の lint で検証します（Node.js が必要）:

```bash
npx -y @google/design.md lint DESIGN.md
```

出力例は [`skills/design-md-generator/references/example.md`](./skills/design-md-generator/references/example.md) を参照してください。

### knowledge-graph-init

memory MCP（[@modelcontextprotocol/server-memory](https://github.com/modelcontextprotocol/servers/tree/main/src/memory)）の事前セットアップが必要です。プロジェクトルートの `.mcp.json` に以下を追加してください:

```json
{
  "mcpServers": {
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"],
      "env": {
        "MEMORY_FILE_PATH": "/absolute/path/to/project/memory.jsonl"
      }
    }
  }
}
```

`MEMORY_FILE_PATH` は **絶対パス** で、すでに存在するディレクトリの中を指定してください。未指定だと、サーバー自身のディレクトリ内の `memory.jsonl` に保存されます。`npx` 経由ではそこは `node_modules` の中で、npx のキャッシュを消すとグラフごと消えることがあります。CLI での追加手順、Codex での設定、注意点は [`skills/knowledge-graph-init/README.md`](./skills/knowledge-graph-init/README.md) を参照してください。

セットアップ後、「知識グラフを初期化して」と依頼すると、コードベースを調査してモジュール構成と依存関係がグラフに登録されます。

## 参考リンク

- [agentskills.io](https://agentskills.io): Agent Skills の仕様
- [anthropics/skills](https://github.com/anthropics/skills)
- [vercel-labs/skills](https://github.com/vercel-labs/skills): `skills` CLI
- [flutter/skills](https://github.com/flutter/skills)
- [skills.sh](https://skills.sh)

## コントリビュート

新しいスキルの提案・改善・修正の Issue や Pull Request を歓迎します。

## ライセンス

このリポジトリは [MIT License](./LICENSE) の下で公開されています。
