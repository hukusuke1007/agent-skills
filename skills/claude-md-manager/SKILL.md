---
name: claude-md-manager
description: "AGENTS.md / CLAUDE.mdの作成・編集・整理を行うスキル。CLAUDE.mdを50行以下を推奨とし、詳細ルールはrules/やスキルにモジュール化して分割管理する。以下のリクエストで使用する: (1)「CLAUDE.mdを作って」「AGENTS.mdを整理して」などCLAUDE.mdの新規作成・編集、(2)「ルールを追加して」「rules/に分割して」などルールの追加・分離、(3)「ディレクトリ構成を更新して」など参照の更新、(4) 新しいディレクトリやルールファイルを作成した後のCLAUDE.md反映。"
license: MIT
metadata:
  author: shohei
  version: "1.1.0"
---

# CLAUDE.md Manager

AGENTS.md / CLAUDE.mdをモジュール化して分割管理するためのスキル。

実体は `AGENTS.md` 側に置く。`AGENTS.md` は Claude Code・Codex など複数のAIエージェントが読む共通のファイル名で、同じ指示内容を共有できる。以下で「CLAUDE.md」と書いている箇所は、この実体を指す。

## AGENTS.md を Claude Code に読ませる方法

Claude Code は v2.1.277 以降、作業ディレクトリとその上位に `CLAUDE.md`（`.claude/CLAUDE.md` と `CLAUDE.local.md` を含む）が1つも無いときに `AGENTS.md` を直接読む。1つでもあると `CLAUDE.md` だけを読み、`AGENTS.md` は読まない。そのため、次のどれかで `AGENTS.md` の内容が必ず読まれる状態にする。

| 方法 | 使う場面 |
| --- | --- |
| `CLAUDE.md` を `AGENTS.md` へのシンボリックリンクにする（`ln -s AGENTS.md CLAUDE.md`） | 既定。古いバージョンの Claude Code を使う人や `CLAUDE.local.md` を置く人がいても、同じ内容が読まれる |
| `CLAUDE.md` に `@AGENTS.md` と書く | Windows で作業する人がいる場合（シンボリックリンクの作成に管理者権限か開発者モードが要り、Git の設定によってはリンクが1行のテキストファイルとして取り出される）。Claude Code だけに向けた指示を足したい場合（`@AGENTS.md` の下に書く） |
| `AGENTS.md` だけを置く | 使う人が全員 v2.1.277 以降で、`CLAUDE.md` と `CLAUDE.local.md` をどこにも置かない場合 |

- すでにシンボリックリンクか `@AGENTS.md` があるプロジェクトは、そのままでよい（内容が二重に読まれることはない）。新しく作る前に、今どの方法になっているかを確認する
- シンボリックリンクの `CLAUDE.md` には Edit / Write で書き込めない。編集は `AGENTS.md` に対して行う
- サブディレクトリにも置く場合は、ルートと同じ方法にそろえる。ルートに `CLAUDE.md` があると、サブディレクトリに `AGENTS.md` だけを置いても Claude Code には読まれない
- 設定したら、Claude Code の `/context all` で Memory files に出ていることを確認する

## 基本原則

- AGENTS.md / CLAUDE.mdは50行以下を推奨（公式の目安は1ファイル200行以下）。詳細は `rules/` やスキルにモジュール化して分割する
- CLAUDE.mdにはパスと目的の参照のみ記載する
- 参照先は `@パス` ではなく、バッククォートで囲んだパスで書く。`@パス` で取り込んだファイルは本体と一緒に毎回読み込まれるため、本体を短くしてもコンテキストの消費は減らない
- `rules/` は、必要なときにエージェントが読みに行くファイルの置き場。Claude Code の `.claude/rules/` は別のもので、Claude Code だけが自動で読み込む（`paths` を指定したルールは、該当するファイルを扱うときに読み込む）。複数のエージェントで共有するルールは `rules/` に置く

## CLAUDE.mdの構成

以下のセクションを必要に応じて含める。

1. タイトル・概要（1〜2行）
2. ディレクトリ構成（サブディレクトリがあれば）
3. ルール（参照リンク）
4. その他、そのディレクトリ固有の設定

## 記載フォーマット

### ディレクトリ構成セクション

```markdown
## ディレクトリ構成

- `ディレクトリ名/` — 責務の説明。どういう時に使うか
```

例:

```markdown
- `docs/` — 外部参考資料。ガイドライン参照や資料確認時に使う
- `rules/` — 投稿パターン・記事ルール・日々のルーティン
- `posts/` — 投稿の下書き・記録（日付フォルダで管理）
```

単体ファイルも同じ形式:

```markdown
- `ME.md` — 代表者・会社プロフィール。自己紹介が必要な時に参照する
```

### ルールセクション

```markdown
## ルール

- `rules/ファイル名.md` — そのルールの目的
```

例:

```markdown
- `rules/post_patterns.md` — 投稿パターン集・禁止表現・作成ルール
- `rules/writing_rules.md` — 文章の書き方ルール
```

## ワークフロー

### CLAUDE.mdの新規作成

1. 実体を `AGENTS.md` として作り、「AGENTS.md を Claude Code に読ませる方法」のどれかを設定する
2. そのディレクトリの責務を1〜2行で記述する
3. サブディレクトリがあれば「ディレクトリ構成」セクションを追加する
4. rules/ があれば「ルール」セクションを追加する
5. 50行以下を推奨。超える場合はモジュール化を検討する

### ルール追加時

1. 詳細なルールは `rules/ファイル名.md` に書く
2. CLAUDE.mdの「ルール」セクションに `ファイルパス` — 目的 の1行を追加する
3. CLAUDE.mdに詳細を直接書かない

### 行数超過時の対処

1. 詳細な説明を `rules/` に切り出す
2. CLAUDE.mdには参照リンクのみ残す
3. 重複する記述を統合する

古くなった指示や、ファイル同士で食い違う指示を探すときは、Claude Code の `/doctor prompt-audit` も使える（結果は提案で、適用を頼むまでファイルは変わらない）。

### 新しいルールファイルやディレクトリを作成した時

1. そのディレクトリの CLAUDE.md に `パス` — 説明 の1行を追加する
2. ルートの AGENTS.md にも反映が必要か確認し、必要なら追加する
   - 新しいトップレベルディレクトリ → AGENTS.md の「ディレクトリ構成」に追加
   - サブディレクトリやルールファイル → 該当ディレクトリの CLAUDE.md に追加

## 参考資料

- <https://code.claude.com/docs/en/memory> — Claude Code公式ドキュメント（200行以下が目安、`AGENTS.md` の読み込み、`@path` インポート、`.claude/rules/` 分割）
- <https://agents.md/> — AGENTS.md の公式サイト
- <https://addyosmani.com/blog/agents-md/> — 階層型アーキテクチャ、`rules/` 分割、最小限の記述を推奨
- <https://www.humanlayer.dev/blog/writing-a-good-claude-md> — 300行未満推奨、ファイル参照によるモジュール化
- <https://nyosegawa.com/posts/harness-engineering-best-practices-2026/> — 50行以下推奨、モジュール分割、削減基準の解説

## 注意事項

- CLAUDE.mdに詳細なルールや手順を直接書かない
- 「`パス` — 説明」の形式を必ず守る
- ルートのAGENTS.mdには「作業前に対応ディレクトリのCLAUDE.mdとrules/を必ず読むこと」と明記する
- 新しいファイルやディレクトリを作成したら、必ず対応するCLAUDE.md / AGENTS.mdを更新する
