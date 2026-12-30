# Agent Skills

**English** | [日本語](./README.ja.md)

A collection of reusable [agent skills](https://agentskills.io) for Claude Code, Codex, and other AI coding agents.

> [!NOTE]
> Most skills are written in Japanese (the `SKILL.md` body, the prompts they expect, and the documents they produce). `flutter-riverpod-arch` is written in English.

## What you get

Each diagram reads left to right: what you start with, the skill (blue), and what it leaves you with. They show what each skill is built to produce, not measured results.

### From an issue to a merged change

Three skills form a loop, and `change-impact-detection` feeds it. The design is settled before any code is written, each pull request goes out only after its checks pass, and what went wrong in one issue is fixed in the skills, rules and scripts before the next one starts. The full flow is in [docs/issue-development-process.md](./docs/issue-development-process.md) (Japanese).

```mermaid
flowchart LR
    Issue(["An issue"]) --> Design["issue-design"]
    Design --> DesignOut["Design doc and verification checklist<br/>No open questions left before coding"]
    DesignOut --> Impl["issue-implementation"]
    Impl --> ImplOut["One PR per unit of work<br/>Pushed only when every check has passed<br/>Verified after the last merge"]
    ImplOut --> Retro["epic-retrospective"]
    Retro --> RetroOut["Problems found in each phase<br/>Skills, rules and scripts fixed"]
    RetroOut -. "the next issue starts<br/>from the improved setup" .-> Design
    History(["Git history"]) --> Impact["change-impact-detection"]
    Impact --> ImpactOut["Tests, type checks and lint rules<br/>that fail when a paired change is missed"]
    ImpactOut -. "becomes an issue" .-> Design

    classDef skill fill:#dbeafe,stroke:#2563eb,color:#111827
    class Design,Impl,Retro,Impact skill
```

### Working on a codebase

```mermaid
flowchart LR
    A1(["A PR or MR to review"]) --> S1["pr-review"] --> O1["Review notes with diagrams<br/>Draft comments, posted only when you say so"]
    A2(["Any coding task"]) --> S2["coding-rules"] --> O2["Small, verified changes<br/>Code readable without comments"]
    A3(["An unfamiliar codebase"]) --> S3["codebase-onboarding"] --> O3["Architecture docs in docs/<br/>backed by file:line references"]
    A4(["A codebase and the memory MCP server"]) --> S4["knowledge-graph-init"] --> O4["Modules and their dependencies<br/>stored as a knowledge graph"]
    A5(["A long AGENTS.md or CLAUDE.md"]) --> S5["claude-md-manager"] --> O5["A main file of about 50 lines<br/>Details split into rules/"]
    A6(["A Flutter feature to add"]) --> S6["flutter-riverpod-arch"] --> O6["Code and tests that follow<br/>UI → Use Case → Repository"]
    A7(["A new web app with sign-in"]) --> S7["nextjs-better-auth-postgres-docker"] --> O7["A local Docker setup<br/>Steps to deploy to Cloud Run"]

    classDef skill fill:#dbeafe,stroke:#2563eb,color:#111827
    class S1,S2,S3,S4,S5,S6,S7 skill
```

### Design, media and compliance

```mermaid
flowchart LR
    B1(["A URL, an image or written requirements"]) --> T1["design-md-generator"] --> P1["A DESIGN.md checked<br/>with the official linter"]
    B2(["A text prompt"]) --> T2["nano-banana-image-gen"] --> P2["Generated or edited PNG images"]
    B3(["Large images"]) --> T3["image-compressor"] --> P3["Resized and compressed copies"]
    B4(["A video or audio file"]) --> T4["media-transcriber"] --> P4["A transcript with timestamps<br/>A summary in a separate file"]
    B5(["A question about using AI in business"]) --> T5["meti-ai-guideline"] --> P5["An OK/NG answer based on the guideline<br/>Checklists"]

    classDef skill fill:#dbeafe,stroke:#2563eb,color:#111827
    class T1,T2,T3,T4,T5 skill
```

## Install

Install every skill in this repository:

```bash
npx skills add hukusuke1007/agent-skills
```

Install only the skills you need, or list what is available without installing:

```bash
npx skills add hukusuke1007/agent-skills --skill pr-review --skill coding-rules
npx skills add hukusuke1007/agent-skills --list
```

## Update

```bash
# Update all installed skills
npx skills update

# Update only the skills installed from this repository
npx skills update --source hukusuke1007/agent-skills
```

> [!IMPORTANT]
> In December 2026 every skill moved from the repository root into [`skills/`](./skills). If `npx skills update` cannot find a skill you installed before that, install it again with `npx skills add hukusuke1007/agent-skills`.

## Skills

All skills live in [`skills/`](./skills), one directory per skill.

### Development workflow

| Skill | What it does |
| --- | --- |
| [`issue-design`](./skills/issue-design/SKILL.md) | Before starting an issue (or a child issue of an epic), writes a design document (before/after sequence diagrams, database changes, decisions, open questions, units of work) and a verification checklist under `tasks/`. Updates the design every time you answer a question or make a decision, and hands off to implementation only when the exit conditions are met. |
| [`issue-implementation`](./skills/issue-implementation/SKILL.md) | Implements a design from `issue-design` one pull request at a time: branch → implement → test → review by an agent without context → fix → PR, tracked in `PROGRESS.md`. Includes a script that runs the same checks as CI with a time limit, and a PR gate script that allows a push only when every check passed on the current commit. |
| [`epic-retrospective`](./skills/epic-retrospective/SKILL.md) | After each child issue, extracts problems per phase (unsupported "done" reports, skipped tests, idle time, questions the user had to repeat) from agent transcripts, `PROGRESS.md`, review results and the checklist, then fixes the skills, rules and scripts and adds a row to the epic's metrics table. Includes a script that aggregates agent transcripts (JSONL). |
| [`change-impact-detection`](./skills/change-impact-detection/SKILL.md) | Aggregates Git history to find frequently fixed files and pairs of files that must change together, verifies them against the current code, and proposes checks (tests, types, lint) that fail when an agent misses one. Includes the aggregation script. |
| [`pr-review`](./skills/pr-review/SKILL.md) | Reviews GitHub pull requests and GitLab merge requests. Writes the background, before/after sequence diagrams, findings from six viewpoints (regression, security, performance, scalability, migration, tests) and draft comments to `tasks/reviews/`. Nothing is posted until you say so. Requires `gh` (for GitLab: `git` and either the GitLab MCP server or `glab`). |
| [`coding-rules`](./skills/coding-rules/SKILL.md) | Common coding rules for AI coding agents: confirm assumptions, keep changes minimal, verify, and keep code readable through blank lines and naming instead of comments. |

### Codebase understanding and agent setup

| Skill | What it does |
| --- | --- |
| [`codebase-onboarding`](./skills/codebase-onboarding/SKILL.md) | Analyzes any codebase, whatever the language or framework, and writes the results to `docs/`: C4 diagrams, dependency graph, domain model, feature inventory, user-flow traces backed by `file:line` references, technical-debt inventory, feature implementation guide and onboarding guide. |
| [`knowledge-graph-init`](./skills/knowledge-graph-init/SKILL.md) | Builds an initial architecture knowledge graph in the memory MCP server (`@modelcontextprotocol/server-memory`), registering modules and their dependencies as entities and relations. Requires the memory MCP server (see [Setup](#knowledge-graph-init)). |
| [`claude-md-manager`](./skills/claude-md-manager/SKILL.md) | Keeps `AGENTS.md` / `CLAUDE.md` small and modular: the main file stays under about 50 lines and detailed rules move to `rules/`. `AGENTS.md` holds the content, so several agents share the same instructions. |

### Framework guides

| Skill | What it does |
| --- | --- |
| [`flutter-riverpod-arch`](./skills/flutter-riverpod-arch/SKILL.md) | Feature-first Flutter architecture with Riverpod 3 (code generation), Flutter Hooks, a UI → Use Case → Repository layering, and testing patterns. Targets Flutter 3.50 / Dart 3.14. |
| [`nextjs-better-auth-postgres-docker`](./skills/nextjs-better-auth-postgres-docker/SKILL.md) | Builds a Next.js 16 (App Router) + Better Auth + PostgreSQL 18 app locally with Docker, and deploys it to Google Cloud Run with Cloud SQL and Secret Manager. |

### Design and media

| Skill | What it does |
| --- | --- |
| [`design-md-generator`](./skills/design-md-generator/SKILL.md) | Generates a `DESIGN.md` for AI coding agents from a URL (CSS analysis), an image, or written requirements. Follows [Google's DESIGN.md format](https://github.com/google-labs-code/design.md) (design tokens in YAML front matter plus sections in a fixed order) and validates the result with the official linter. |
| [`nano-banana-image-gen`](./skills/nano-banana-image-gen/SKILL.md) | Generates and edits images with Google Gemini's native image generation (Nano Banana) and saves timestamped PNG files to `images/generated/`. Requires a Gemini API key. |
| [`image-compressor`](./skills/image-compressor/SKILL.md) | Compresses and resizes several images at once with Pillow. The long edge defaults to 1920px, file names are kept (a number is added on collision), and the output format (JPG/PNG) can be chosen. |
| [`media-transcriber`](./skills/media-transcriber/SKILL.md) | Transcribes video and audio files locally with OpenAI Whisper, with timestamps, then writes a summary to a separate Markdown file. The default model is `turbo`; segments can be natural, every N seconds, per sentence, or per word. |

### Compliance

| Skill | What it does |
| --- | --- |
| [`meti-ai-guideline`](./skills/meti-ai-guideline/SKILL.md) | Answers OK/NG questions and produces checklists and guidance based on Japan's AI Guidelines for Business (AI事業者ガイドライン, METI and MIC), for AI developers, providers and business users. The guideline text is not included (see [Setup](#meti-ai-guideline)). |

## Issue development process

`issue-design` → `issue-implementation` → `epic-retrospective` take a single issue through design, implementation and retrospective. The flow is illustrated in [docs/issue-development-process.md](./docs/issue-development-process.md) (Japanese).

## Setup

Skills not listed here need no setup. Paths such as `skills/<name>/` below are paths in this repository; after installation the skill is in your agent's skills directory (for example `.claude/skills/<name>/`).

### meti-ai-guideline

The `references/` directory is **not included** in this repository for copyright reasons. Download the PDFs and set them up yourself.

1. Download these three PDFs from the [Ministry of Internal Affairs and Communications page](https://www.soumu.go.jp/main_sosiki/kenkyu/ai_network/02ryutsu20_04000019.html) (lists every version) or the [METI page for version 1.2](https://www.meti.go.jp/shingikai/mono_info_service/ai_shakai_jisso/20260331_report.html):
   - AI事業者ガイドライン（本編）: the main guideline
   - AI事業者ガイドライン活用の手引き: the usage guide
   - AI事業者ガイドライン チェックリスト（別添7）: the checklist (Appendix 7)

2. Extract the text with `pdftotext` and arrange it as follows:

   ```text
   skills/meti-ai-guideline/references/
   ├── common_guidelines.md
   ├── ai_developer.md
   ├── ai_provider.md
   ├── ai_user.md
   ├── checklist.md
   └── usage_guide.md
   ```

3. Add the source to the top of each file:

   ```text
   出典: AI事業者ガイドライン（第X.X版）総務省・経済産業省, YYYY年MM月DD日
   ```

### nano-banana-image-gen

Requires Python 3.11 or later and a Google Gemini API key. Add the following to `.env` in your project root:

```text
GEMINI_API_KEY=your_api_key_here
GENERATED_IMAGE_OUTPUT_PATH=images/generated
# Optional. Defaults to gemini-nano-banana-3
# GEMINI_IMAGE_MODEL=gemini-nano-banana-3
```

Install the dependencies:

```bash
pip install -U google-genai pillow python-dotenv
```

#### Keep `.env` away from the AI

AI coding tools such as Claude Code and Cursor may read `.env` and send its contents, including API keys, to the LLM provider. To prevent this in Claude Code, add the following to `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Read(.env)", "Read(.env.*)"]
  }
}
```

Also add it to `.gitignore` so that secrets are not committed by mistake:

```text
.env
.env.*
!.env.sample
```

### claude-md-manager

To keep `AGENTS.md` / `CLAUDE.md` from growing, the main file should stay **under about 50 lines**. Longer rules and procedures go into separate Markdown files under `rules/`, and the main file keeps only one line per file in the form `- path — purpose`.

```text
.
├── AGENTS.md               # Under about 50 lines: paths and purposes only
├── CLAUDE.md -> AGENTS.md  # Symbolic link
└── rules/
    ├── writing_rules.md
    ├── post_patterns.md
    └── ...
```

Create `CLAUDE.md` as a symbolic link to `AGENTS.md` so that Claude Code, Codex and other agents read the same instructions:

```bash
ln -s AGENTS.md CLAUDE.md
```

Claude Code v2.1.277 and later also reads `AGENTS.md` directly when the project has no `CLAUDE.md`, so the link is optional there. If someone works on Windows, where symbolic links are awkward, use a `CLAUDE.md` that contains the single line `@AGENTS.md` instead. The skill explains when to use which.

### image-compressor

Install the dependencies:

```bash
pip install pillow python-dotenv
```

Optional: choose the output directory in `.env` in your project root (the default is `images/compressed`).

```text
IMAGE_COMPRESS_OUTPUT_PATH=images/compressed
```

### media-transcriber

Requires OpenAI Whisper (runs locally) and ffmpeg. No API key is needed.

```bash
pip install -U openai-whisper python-dotenv
brew install ffmpeg          # macOS
sudo apt install ffmpeg      # Ubuntu / Debian
```

Optional: choose the output directory in `.env` in your project root (the default is the project root).

```text
TRANSCRIPT_OUTPUT_PATH=transcripts
```

The selected model is downloaded to `~/.cache/whisper/` on first use (`turbo` is about 1.5GB, `large-v3` about 3GB).

Usage, when the skill is installed in `.claude/skills/`:

```bash
# Default: Whisper's natural segments, turbo model
python .claude/skills/media-transcriber/scripts/transcribe.py "meeting.mp4" --language ja

# One segment every N seconds
python .claude/skills/media-transcriber/scripts/transcribe.py "interview.mp3" --language ja --segment-seconds 5

# One segment per sentence
python .claude/skills/media-transcriber/scripts/transcribe.py "interview.mp3" --language ja --sentence
```

After the full transcript is written, the agent reads it and writes the summary to a separate Markdown file.

### design-md-generator

Only the URL mode (CSS analysis) needs a dependency. The image mode and the requirements mode need nothing extra.

```bash
pip install requests
```

Three ways to use it:

- URL: "Turn <https://example.com/> into a DESIGN.md"
- Image: attach a thumbnail or screenshot and ask "Turn this into a DESIGN.md"
- Text: "Create a DESIGN.md for a cool, pop landing page"

The result is validated with the official linter (needs Node.js):

```bash
npx -y @google/design.md lint DESIGN.md
```

See [`skills/design-md-generator/references/example.md`](./skills/design-md-generator/references/example.md) for an example of the output.

### knowledge-graph-init

Requires the memory MCP server ([@modelcontextprotocol/server-memory](https://github.com/modelcontextprotocol/servers/tree/main/src/memory)). Add it to `.mcp.json` in your project root:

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

Set `MEMORY_FILE_PATH` to an **absolute path** whose directory already exists. Without it, the graph is saved to `memory.jsonl` inside the server's own directory, which is under `node_modules` when run with `npx` and can disappear when the npx cache is cleared. See [`skills/knowledge-graph-init/README.md`](./skills/knowledge-graph-init/README.md) (Japanese) for the CLI setup, Codex and other notes.

After setup, ask the agent to initialize the knowledge graph ("知識グラフを初期化して"). It examines the codebase and registers the modules and their dependencies.

## References

- [agentskills.io](https://agentskills.io): the Agent Skills specification
- [anthropics/skills](https://github.com/anthropics/skills)
- [vercel-labs/skills](https://github.com/vercel-labs/skills): the `skills` CLI
- [flutter/skills](https://github.com/flutter/skills)
- [skills.sh](https://skills.sh)

## Contributing

Issues and pull requests that propose new skills, improvements or fixes are welcome.

## License

Released under the [MIT License](./LICENSE).
