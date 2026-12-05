# Agent Skills

さまざまな開発タスクやワークフローで再利用できるエージェントスキル集です。

## インストール

このリポジトリのスキルをインストールするには、以下を実行します:

```bash
npx skills add hukusuke1007/agent-skills
```

## 更新

インストール済みのスキルを更新するには、以下を実行します:

```bash
npx skills update hukusuke1007/agent-skills
```

## 収録スキル一覧

| スキル                                                                                | 説明                                                                                                                                                                                                                                                                                                                                         |
| ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`flutter-riverpod-arch`](./flutter-riverpod-arch/SKILL.md)                           | Feature-First の Flutter アーキテクチャを、Riverpod（コード生成）・Flutter Hooks・レイヤー分割（UI → Use Case → Repository）・テストパターンで実装する。                                                                                                                                                                                     |
| [`nextjs-better-auth-postgres-docker`](./nextjs-better-auth-postgres-docker/SKILL.md) | Next.js（App Router）+ Better Auth + PostgreSQL のアプリを Docker でローカル構築し、Google Cloud Run + Cloud SQL + Secret Manager にデプロイする。                                                                                                                                                                                           |
| [`meti-ai-guideline`](./meti-ai-guideline/SKILL.md)                                   | 経済産業省・総務省「AI事業者ガイドライン」に基づいて、OK/NG判断・チェックリスト・ガイダンスを回答する。AI開発者・提供者・利用者の各立場に対応。                                                                                                                                                                                              |
| [`nano-banana-image-gen`](./nano-banana-image-gen/SKILL.md)                           | Google Gemini で画像を生成し、タイムスタンプ付きPNGを `0_images/generated/` に出力する。Gemini APIキーが必要。                                                                                                                                                                                                                               |
| [`image-compressor`](./image-compressor/SKILL.md)                                     | 複数の画像を Pillow で一括圧縮・リサイズする。デフォルトは長辺1920pxで、元のファイル名を維持（同名が存在する場合は自動で連番付与）。出力フォーマット（JPG/PNG）を指定可能。                                                                                                                                                                  |
| [`claude-md-manager`](./claude-md-manager/SKILL.md)                                   | `AGENTS.md` / `CLAUDE.md` をモジュール化して分割管理するスキル。本体は50行以下を推奨し、詳細ルールは `rules/` ディレクトリに切り出して参照リンクのみ残す。実体を `AGENTS.md` に置き `CLAUDE.md` はシンボリックリンクにすることで、Claude Code・Codex など複数AIエージェント間で指示を共通化する。                                            |
| [`design-md-generator`](./design-md-generator/SKILL.md)                               | URL・画像・テキスト要件から AI コーディングエージェント向けの `DESIGN.md`（getdesign.md / awesome-design-md 準拠の9セクション構成）を生成する。CSS解析・画像目視抽出・要件生成の3パターンに対応し、Claude Code / Cursor / Stitch / v0 にそのまま渡せる。                                                                                     |
| [`media-transcriber`](./media-transcriber/SKILL.md)                                   | 動画/音声ファイルを OpenAI Whisper（ローカル）でタイムスタンプ付きに文字起こしし、要約mdを別ファイルで書き出す。モデルは `turbo`（large-v3-turbo）がデフォルトで日本語実用十分・高速。分割粒度は自然分割／N秒ごと／文単位／単語ごとから選択可。mp3・mp4・mov・wav等に対応（内部でffmpegが動画から音声抽出）。                                |
| [`codebase-onboarding`](./codebase-onboarding/SKILL.md)                               | 言語・フレームワーク非依存で、任意のコードベースを体系的に分析し、成果物を `docs/` 配下に分割出力する。C4図・依存グラフ・ドメインモデル・機能インベントリ・ユーザー操作フロー追跡（実コードの `ファイル:行` を根拠付きで提示）・技術的負債インベントリ・新機能実装ガイド・オンボーディングガイドを生成し、新規開発者の立ち上がりを加速する。 |
| [`knowledge-graph-init`](./knowledge-graph-init/SKILL.md)                             | memory MCP（server-memory、保存先 `memory.jsonl`）にアーキテクチャ知識グラフを初期作成する。コードベースを調査し、モジュール構成と依存関係を entities / relations として登録する。「知識グラフを初期化して」といった依頼やプロジェクト初期構築の仕上げに使用。事前に server-memory MCP のセットアップが必要。                                |
| [`coding-rules`](./coding-rules/SKILL.md)                                             | AIコーディングエージェント向けの共通コーディングルール。実装・修正・リファクタリング・レビュー時に、前提確認、最小限の変更、検証に加え、意味のまとまりごとの空行と動詞＋目的語の命名によって、コメントに頼らず人間が後から読んで理解できるコードを保つ。コメントは原則書かない。                                                                               |
| [`pr-review`](./pr-review/SKILL.md) | GitHubのPRとGitLabのMRをレビューし、背景、対応前後のシーケンス図、デグレード・セキュリティ・パフォーマンス・スケーラビリティ・マイグレーション・テストの6観点の確認結果、コメント案を `tasks/reviews/` に作成する。規模、CI、マイグレーションの信号を集めるスクリプト付き。大きなPRは領域ごとにレビューエージェントへ分ける。投稿は指示があるまで行わない。`gh` が必要（GitLabは `git` と、GitLabのMCPか `glab`）。 |
| [`issue-design`](./issue-design/SKILL.md) | 実装を伴う Issue や Epic の子 Issue に着手する前に、要件と設計の設計書（対応前後のシーケンス図、DB、決めたこと、未決のこと、作業の単位）と動作確認チェックリストを `tasks/` に作る。利用者の質問と決定を受けるたびに設計書へ反映し、同じ種類の漏れをコードで全件探す。設計を終える条件（未決が空、AC とチェックリストの対応、拒否の分岐のテスト、設計のレビュー）を満たしたら実装に渡す。 |
| [`issue-implementation`](./issue-implementation/SKILL.md) | `issue-design` で固まった設計を PR 単位で実装する。`PROGRESS.md` で進み具合を管理し、PR ごとに「ブランチ → 実装 → テスト → コンテキストを持たないエージェントのレビュー → 修正 → PR」を繰り返す。CI と同じ検査を上限時間つきで流して結果を Markdown に残すスクリプトと、結果が今のコミットで全部成功しているときだけ push を許す PR ゲートのスクリプト付き。全部の PR のマージ後に動作確認を行う。 |
| [`epic-retrospective`](./epic-retrospective/SKILL.md) | 子 Issue が終わるたびに、エージェントの会話の記録・`PROGRESS.md`・レビュー結果・チェックリストから工程ごとの問題（裏づけの無い完了の報告、テストの流し忘れ、止まっていた時間、利用者の聞き直し）を取り出し、スキル・規則・スクリプトを直して Epic の指標の表に1行足す。エージェントの会話の記録（JSONL）を集計するスクリプトと、直した文書を試す場面付き。 |

## Issue 開発のプロセス（issue-design → issue-implementation → epic-retrospective）

3つのスキルは、1つの Issue（または Epic の子 Issue）を、設計、実装、振り返りの順に進めるためのものである。前のスキルの成果物を、次のスキルが読む。振り返りでスキルや規則を直し、次の子 Issue で同じ指標を比べる。

### 全体の流れ

```mermaid
flowchart TD
    Issue["Issue / Epic の子 Issue"] --> D1

    subgraph Design["issue-design（設計）"]
        D1["コードを読み、今の作りを確かめる<br/>変える箇所は呼び出し元まで全件挙げる"] --> D2["設計書 README.md と<br/>動作確認チェックリストを書く"]
        D2 --> D3{"未決のことが残っている？"}
        D3 -- "残っている" --> D4["利用者が質問・決定する<br/>設計書に反映し、同じ種類の漏れを探す"]
        D4 --> D3
        D3 -- "空" --> D5["事前の試し（未知の環境依存があるときだけ）<br/>設計のレビュー（別のエージェント）"]
    end

    D5 --> G1{"設計を終える条件を満たす？"}
    G1 -- "満たさない" --> D4
    G1 -- "満たす" --> I1

    subgraph Impl["issue-implementation（実装）"]
        I1["PROGRESS.md を作り<br/>作業の単位を PR の一覧に写す"] --> I2["PR ごとの手順<br/>（下の図）"]
        I2 --> I3{"全部の PR がマージされた？"}
        I3 -- "まだ" --> I2
        I3 -- "された" --> I4["動作確認<br/>（実装とは別のモデルがチェックリストを埋める）"]
        I4 --> I5{"不具合がある？"}
        I5 -- "直す" --> I2
        I5 -- "無い・次の Issue に回す" --> I6["PROGRESS.md と設計書を締める"]
    end

    I6 --> R1

    subgraph Retro["epic-retrospective（振り返り）"]
        R1["前回の改善が効いたかを確かめる"] --> R2["会話の記録を集計する<br/>（transcript_stats.py）"]
        R2 --> R3["工程ごとの問題を1件1行にし<br/>最も早く防げた工程と直す場所を決める"]
        R3 --> R4["利用者が入れる改善を決める"]
        R4 --> R5["スキル・規則・スクリプトを直し<br/>試しの場面で確かめる"]
        R5 --> R6["振り返りの記録と<br/>feedback-loop.md の指標に1行足す"]
    end

    R6 -. "直したスキルと規則で" .-> Next["次の子 Issue"]
    Next -.-> D1
```

### PR ごとの手順（issue-implementation）

検査は CI と同じ範囲を `pr_check.py` で流し、その結果が今のコミットで全部成功しているときだけ、`pr_gate.py` が push を許す。マージは利用者が行う。

```mermaid
sequenceDiagram
    actor User as 利用者
    participant Agent as 実装するエージェント
    participant Reviewer as レビューのエージェント
    participant Check as pr_check.py
    participant Gate as pr_gate.py
    participant Remote as GitHub / GitLab

    Agent->>Agent: ブランチを切り、実装し、変えた範囲のテストを流す
    Agent->>Reviewer: コミットと狙いを渡す（自分の結論は渡さない）
    Reviewer-->>Agent: 指摘（重要度、ファイルと行、根拠）
    Agent->>Agent: 高と中の指摘を確かめて直し、コミットする
    Agent->>Check: CI と同じ検査を全件流す（バックグラウンド）
    Check-->>Agent: pr-check-*.md（検査ごとの結果の表）
    Agent->>Gate: 結果のファイルを渡す
    Gate-->>Agent: OK（今のコミットで全部成功）／NG（理由の一覧）
    Agent->>Remote: OK のときだけ push して PR を出す
    Agent->>User: 報告（流した検査の表、流していないもの、決めてほしいこと）
    User->>Remote: レビューしてマージする
    User->>Agent: 「マージしたので次へ」
```

### 成果物と、それを読むスキル

| 成果物 | 置き場所 | 作るスキル | 読むスキル |
| --- | --- | --- | --- |
| 設計書 | `tasks/{リポジトリ}-{Epic番号}/{リポジトリ}-{Issue番号}/README.md` | `issue-design` | `issue-implementation`、`epic-retrospective` |
| 動作確認チェックリスト | 設計書と同じ場所 | `issue-design`（実装の後に `issue-implementation` が埋める） | `issue-implementation`、`epic-retrospective` |
| 進み具合 `PROGRESS.md` | 設計書と同じ場所 | `issue-implementation` | `epic-retrospective` |
| 検査の結果 `pr-check-{略称}-{n}.md` | 設計書と同じ場所 | `issue-implementation`（`pr_check.py`） | `issue-implementation`（`pr_gate.py`） |
| レビュー結果 | `tasks/reviews/{リポジトリ}-{Issue番号}-{略称}/review.md` | `issue-design`、`issue-implementation` | `epic-retrospective` |
| 振り返りの記録 | 設計書と同じ場所の `{略称}-retrospective.md` | `epic-retrospective` | 次の回の `epic-retrospective` |
| 指標の表 `feedback-loop.md` | Epic のディレクトリ | `epic-retrospective` | 次の回の `epic-retrospective` |

### 頼み方の例

| 場面 | 頼み方 | 使われるスキル |
| --- | --- | --- |
| 着手する | 「#1234 の設計をして」 | `issue-design` |
| 設計を詰める | 「Q2 は案 A で」「この場合はどうなる？」 | `issue-design` |
| 実装に入る | 「設計が固まったので実装して」 | `issue-implementation` |
| 次の PR へ | 「マージしたので次へ」 | `issue-implementation` |
| 振り返る | 「この Issue の振り返りをして」 | `epic-retrospective` |

`issue-design` と `issue-implementation` は、レビューの観点とひな形に `pr-review` を、実装の規則に `coding-rules` を使う（入っていなければ使わずに進める）。

## セットアップ手順

### meti-ai-guideline

`references/` ディレクトリは著作権の都合上、このリポジトリには **含まれていません**。経産省サイトからPDFをダウンロードして、手動でセットアップする必要があります。

1. [経済産業省のページ](https://www.meti.go.jp/shingikai/mono_info_service/ai_shakai_jisso/20260331_report.html) から以下のPDFをダウンロードします:
   - AI事業者ガイドライン（本編）
   - AI事業者ガイドライン活用の手引き
   - AI事業者ガイドライン チェックリスト 別添7

2. `pdftotext` でテキストを抽出し、以下のように配置します:

   ```text
   meti-ai-guideline/references/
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

Google Gemini APIキーが必要です。プロジェクトルートの `.env` に以下を追加してください:

```text
GEMINI_API_KEY=your_api_key_here
GENERATED_IMAGE_OUTPUT_PATH=images/generated
```

依存パッケージのインストール:

```bash
pip install google-genai pillow python-dotenv
```

#### セキュリティ注意: `.env` をAIから保護する

Claude Code や Cursor などのAIコーディングツールは、`.env` ファイルを自動的に読み込み、APIキーを含む内容をLLMプロバイダーに送信してしまう可能性があります。これを防ぐため、`settings.json` に以下を追加してください:

```json
// .claude/settings.json
{
  "permissions": {
    "deny": ["Read(.env)", "Read(.env.*)"]
  }
}
```

また、シークレットを誤ってコミットしないように `.gitignore` にも追加しましょう:

```text
# .gitignore
.env
.env.*
!.env.sample
```

### claude-md-manager

`AGENTS.md` / `CLAUDE.md` の肥大化を防ぐため、本体ファイルは **50行以下を推奨**（公式は200行以下）しています。それを超える詳細なルールや手順は `rules/` ディレクトリ配下に個別のMarkdownファイルとして切り出し、本体には `-` パス`— 目的` の1行だけを残す運用です。

```text
.
├── AGENTS.md            # 50行以下。パスと目的の参照のみ
├── CLAUDE.md -> AGENTS.md  # シンボリックリンク
└── rules/
    ├── writing_rules.md
    ├── post_patterns.md
    └── ...
```

`CLAUDE.md` は `AGENTS.md` へのシンボリックリンクとして作成します。これにより Claude Code・Codex など複数のAIエージェントが同じ指示内容を共通で参照できます。

```bash
ln -s AGENTS.md CLAUDE.md
```

### image-compressor

任意設定です。出力先ディレクトリをカスタマイズしたい場合は、プロジェクトルートの `.env` に以下を追加してください（デフォルトは `0_images/compressed`）:

```text
IMAGE_COMPRESS_OUTPUT_PATH=0_images/compressed
```

依存パッケージのインストール:

```bash
pip install pillow python-dotenv
```

### media-transcriber

OpenAI Whisper（ローカル）とffmpegが必要です。

```bash
pip install -U openai-whisper python-dotenv
brew install ffmpeg  # macOS。Linuxは apt install ffmpeg
```

任意設定。出力先ディレクトリをカスタマイズしたい場合は、プロジェクトルートの `.env` に以下を追加します（デフォルトはプロジェクトルート直下）:

```text
# 例: transcripts/ 配下に出したい場合
TRANSCRIPT_OUTPUT_PATH=transcripts
```

初回実行時は選択したモデルが `~/.cache/whisper/` にダウンロードされます。`turbo` は約1.5GB、`large-v3` は約3GB。API不要・完全ローカル動作・APIキー不要。

使い方:

```bash
# デフォルト（Whisper自然分割、turboモデル）
python .claude/skills/media-transcriber/scripts/transcribe.py "meeting.mp4" --language ja

# N秒ごとに区切る
python .claude/skills/media-transcriber/scripts/transcribe.py "interview.mp3" --language ja --segment-seconds 5

# 文（センテンス）単位で区切る
python .claude/skills/media-transcriber/scripts/transcribe.py "interview.mp3" --language ja --sentence
```

全文md（タイムスタンプ付き）が出力されたあと、Claude自身が内容を読んで要約mdを別ファイルで書き出します。

### design-md-generator

URL モード（CSS解析）を使う場合のみ依存パッケージが必要です。画像モード・テキスト要件モードは Claude 側で完結するため、追加インストール不要です。

```bash
pip install requests
```

使い方は3パターン:

- URL: 「<https://example.com/> を DESIGN.md にして」
- 画像: サムネ・スクショを添付して「これを DESIGN.md 化して」
- テキスト: 「クールでポップな LP 用の DESIGN.md を作って」

出力例は [`design-md-generator/references/examples/neverjp_inc.md`](./design-md-generator/references/examples/neverjp_inc.md) を参照してください。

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

`MEMORY_FILE_PATH` は**絶対パス**で指定してください（未指定だと npm パッケージ内部の `memory.json` に保存されてしまいます）。CLI での追加手順や注意点の詳細は [`knowledge-graph-init/README.md`](./knowledge-graph-init/README.md) を参照してください。

セットアップ後、「知識グラフを初期化して」と依頼すると、コードベースを調査してモジュール構成と依存関係がグラフに登録されます。

## 参考リンク

- [https://agentskills.io](https://agentskills.io)
- [https://github.com/anthropics/skills](https://github.com/anthropics/skills)
- [https://github.com/vercel-labs/skills](https://github.com/vercel-labs/skills)
- [https://github.com/flutter/skills](https://github.com/flutter/skills)
- [https://skills.sh](https://skills.sh)

## コントリビュート

新しいスキルの提案・改善・修正のIssueやPull Requestを歓迎します。

## ライセンス

このリポジトリは [MIT License](./LICENSE) の下で公開されています。
