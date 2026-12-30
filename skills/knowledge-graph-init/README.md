# knowledge-graph-init

アーキテクチャ知識グラフを memory MCP（[@modelcontextprotocol/server-memory](https://github.com/modelcontextprotocol/servers/tree/main/src/memory)）で管理するためのスキル。スキル本体の手順は [SKILL.md](./SKILL.md) を参照。

このスキルを使うには、事前に server-memory の MCP サーバーをプロジェクトに追加しておく必要がある。

## server-memory MCP の追加手順（Claude Code）

### 1. `.mcp.json` に設定を追加

プロジェクトルートの `.mcp.json` に以下を記載する。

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

注意点:

- `env` は各サーバー定義（`memory`）の中に書く。`mcpServers` 直下に置くと無効になる。
- `MEMORY_FILE_PATH` は**絶対パス**で指定する（`~/` で始まるパスはホームディレクトリに展開される）。相対パスはサーバーのインストールディレクトリ基準で解決されるため、プロジェクト内のファイルを指せない。
- `MEMORY_FILE_PATH` を指定しない場合、保存先はサーバーのディレクトリ内の `memory.jsonl` になる。`npx` 経由だとそこは `node_modules` の中で、サーバーの更新や npx キャッシュの削除でグラフごと消えることがあるため、必ず指定する。
- 保存先の**ディレクトリは先に作っておく**。サーバーはファイルは作るが、親ディレクトリは作らない。ディレクトリが無い間は、読み取りを含むすべてのツールがエラーになる。
- 書き込みの間だけ、保存先の隣に `memory.jsonl.lock` が作られる。複数のクライアント（Claude Code と Codex など）が同じファイルを使っても、書き込みは順番に処理される。`memory.jsonl` をコミットする場合は `*.lock` を `.gitignore` に入れておく。
- このプロジェクトでは AGENTS.md の運用ルールに従い、保存先を `memory.jsonl` とする。
- Windows では `"command": "cmd"`, `"args": ["/c", "npx", "-y", "@modelcontextprotocol/server-memory"]` の形で起動する。

グラフの大きさに上限を付けたい場合は、同じ `env` に `MEMORY_MAX_ENTITIES` / `MEMORY_MAX_RELATIONS` / `MEMORY_MAX_FILE_BYTES`（いずれも正の整数。既定は上限なし）を指定できる。

CLI で追加する場合は以下でも同じ設定になる。

```sh
claude mcp add memory --scope project \
  --env MEMORY_FILE_PATH=/absolute/path/to/project/memory.jsonl \
  -- npx -y @modelcontextprotocol/server-memory
```

#### 補足: local スコープで手早く試す場合

以下の形でも登録できる。

```sh
claude mcp add --transport stdio memory -- npx -y @modelcontextprotocol/server-memory
```

- `--transport stdio` は「ローカルでプロセスを起動し標準入出力で通信する」方式の指定。stdio はデフォルトなので省略可（リモートサーバー用の `--transport http` / `--transport sse` と区別するためのフラグ）。
- `--` 以降がサーバーの起動コマンドになる。
- ただし、この形はプロジェクト運用とは2点差分がある。
  - `--scope` 未指定のデフォルトは `local` で、設定は `~/.claude.json`（自分のユーザー設定）に保存され、リポジトリの `.mcp.json` には書かれない。チームで共有するには `--scope project` が必要。
  - `MEMORY_FILE_PATH` 未指定のため、保存先がサーバーのディレクトリ内（`node_modules` の中）の `memory.jsonl` になり、プロジェクトの `memory.jsonl` には保存されない。npx キャッシュの削除などで消えることがある。

自分のマシンだけでデフォルト保存先のまま動作を試す用途に向く。このプロジェクトの運用に組み込む場合は前述の `--scope project` + `--env` 付きの形を使うこと。

### 2. Claude Code で接続を確認

Claude Code を再起動（または新しいセッションを開始）すると、プロジェクトスコープの `.mcp.json` の初回読み込み時に承認プロンプトが表示されるので承認する。

`/mcp` コマンドで `memory` サーバーが connected になっていることを確認する。

### 3. 動作確認

セッション内で `read_graph` ツールを呼び出し、エラーなく応答が返る（初回は空のグラフ）ことを確認する。

## server-memory MCP の追加手順（Codex）

Codex CLI は MCP サーバーを `config.toml` で管理する。置き場所は2つある。

| 置き場所 | 範囲 | 補足 |
| -------- | ---- | ---- |
| `<プロジェクト>/.codex/config.toml` | そのプロジェクトだけ | **信頼済み（trusted）のプロジェクトでだけ読み込まれる**。リポジトリにコミットすればチームで共有できる |
| `~/.codex/config.toml` | 全プロジェクト共通 | `MEMORY_FILE_PATH` が1つのプロジェクトのパスに固定される |

プロジェクトごとに知識グラフを分けるなら、プロジェクトの `.codex/config.toml` に書く。

### 1. `config.toml` に設定を追加

```toml
[mcp_servers.memory]
command = "npx"
args = ["-y", "@modelcontextprotocol/server-memory"]

[mcp_servers.memory.env]
MEMORY_FILE_PATH = "/absolute/path/to/project/memory.jsonl"
```

CLI で追加する場合は以下を使う。こちらは `~/.codex/config.toml`（グローバル）に書き込まれる。

```sh
codex mcp add memory \
  --env MEMORY_FILE_PATH=/absolute/path/to/project/memory.jsonl \
  -- npx -y @modelcontextprotocol/server-memory
```

注意点:

- `MEMORY_FILE_PATH` は Claude Code と同様に**絶対パス**で指定し、Claude Code と同じ `memory.jsonl` を指せば両エージェントで同一の知識グラフを共有できる。
- プロジェクトの `.codex/config.toml` は、そのプロジェクトを信頼済みにしていないと無視される。`codex mcp list` に `memory` が出ない場合は、まず信頼の設定を確認する。
- グローバル設定に書いた場合、`MEMORY_FILE_PATH` は特定プロジェクトのパスに固定される。複数プロジェクトで使い分けるなら、プロジェクトの `.codex/config.toml` に書くか、起動時に `codex -c 'mcp_servers.memory.env.MEMORY_FILE_PATH="/path/to/other/memory.jsonl"'` のように上書きする。

### 2. 接続と動作を確認

以下で `memory` サーバーが登録されていることを確認する。

```sh
codex mcp list
codex mcp get memory
```

セッション内では `/mcp` コマンドで接続状態を確認し、`read_graph` ツールを呼び出してエラーなく応答が返る（初回は空のグラフ）ことを確認する。

## 提供されるツール

| ツール                                     | 用途                                 |
| ------------------------------------------ | ------------------------------------ |
| `create_entities` / `delete_entities`      | エンティティの登録・削除             |
| `create_relations` / `delete_relations`    | 依存関係の登録・削除                 |
| `add_observations` / `delete_observations` | エンティティへの補足情報の追加・削除 |
| `read_graph`                               | グラフ全体の取得                     |
| `search_nodes` / `open_nodes`              | エンティティの検索・参照             |

ツールのほかに、グラフ全体を読むリソース `memory://knowledge-graph` も提供される。

> 2026年12月時点の `@modelcontextprotocol/server-memory` 2.2 系で確認した内容。挙動が違う場合は[公式の README](https://github.com/modelcontextprotocol/servers/tree/main/src/memory) を参照。

## セットアップ後

「知識グラフを初期化して」と依頼すると、[SKILL.md](./SKILL.md) の手順に従ってコードベースを調査し、モジュール構成と依存関係がグラフに登録される。
