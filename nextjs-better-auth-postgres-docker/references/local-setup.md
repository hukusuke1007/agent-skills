# ローカル環境構築手順

Next.js App Router + Better Auth + PostgreSQL を Docker を使って構築するための手順です。

2026年12月時点の Next.js 16.5 / Better Auth 1.7 / PostgreSQL 18 / Node.js 24 / pnpm 12 で、ステップ 1〜12 を通して動作を確認しています。

## 推奨する進め方

いきなり全部 Docker に入れず、最初は `db` だけ Docker 化して、アプリはローカルで動かす方が切り分けしやすい。

```
1. Next.js プロジェクト作成
2. PostgreSQL を Docker Compose で起動
3. Better Auth を組み込む
4. Todo テーブルと CRUD を作る
5. アプリ本体を Docker 化する
```

---

## ステップ 1: Next.js プロジェクトを作成する

```bash
pnpm create next-app@latest . --ts --eslint --app --src-dir --import-alias "@/*" --use-pnpm --yes
```

- `--yes` を付けると、指定していない項目（Tailwind CSS など）は既定値で作られ、対話の質問が出ない。エージェントが実行するときは必ず付ける。
- ESLint の代わりに Biome を使う場合は `--eslint` を `--biome` に替える。
- Node.js は 20.9 以上が必要。

---

## ステップ 2: PostgreSQL を Docker Compose で起動する

`docker-compose.yaml` を作成する:

```yaml
services:
  db:
    image: postgres:18
    container_name: todo-postgres
    restart: unless-stopped
    environment:
      POSTGRES_DB: todo_app
      POSTGRES_USER: todo_user
      POSTGRES_PASSWORD: todo_pass
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U todo_user -d todo_app"]
      interval: 5s
      timeout: 5s
      retries: 10

volumes:
  postgres_data:
```

**ボリュームのマウント先に注意:**

- PostgreSQL 18 以上の公式イメージは、データを `/var/lib/postgresql/18/docker` に置く。ボリュームは `/var/lib/postgresql` にマウントする。
- PostgreSQL 17 以下のイメージを使う場合は、マウント先を `/var/lib/postgresql/data` にする。17 以下で `/var/lib/postgresql` にマウントすると、コンテナを作り直したときにデータが残らない。
- 17 以下で作った既存のボリュームを、そのまま 18 のイメージにつなぐことはできない。ローカルの開発用データなら、ボリュームを消して作り直す。

起動・確認・停止コマンド:

```bash
# 起動（healthcheck が通るまで待つ）
docker compose up -d --wait

# 確認
docker compose ps

# 停止・削除（データは残る）
docker compose down

# ボリュームごと削除（データリセット）
docker compose down -v
```

ホストの 5432 番が既に使われている場合は、`ports` を `"55432:5432"` のように変え、ステップ 4 の `DATABASE_URL` のポートも合わせる。

---

## ステップ 3: Better Auth と PostgreSQL クライアントを追加する

```bash
pnpm add better-auth pg
pnpm add -D @types/pg
```

---

## ステップ 4: 環境変数を設定する

`.env.local` を作成する:

```env
DATABASE_URL=postgres://todo_user:todo_pass@localhost:5432/todo_app
BETTER_AUTH_SECRET=replace-with-a-long-random-string
BETTER_AUTH_URL=http://localhost:3000
INTERNAL_API_BASE_URL=http://localhost:3000
```

**注意点:**

- `DATABASE_URL` のホスト名はローカル実行時は `localhost`、Compose 内の app コンテナからは `db`
- `BETTER_AUTH_SECRET` は `openssl rand -base64 32` で生成した値を使う
- `INTERNAL_API_BASE_URL` は SSR で Next.js の API を呼ぶための絶対 URL（SSR はサーバー上で動くため相対 URL 不可）
- `.env.local` はコミットしない（`create-next-app` が作る `.gitignore` は `.env*` を除外している）。値を入れないひな型を `.env.sample` として置く場合は、`.gitignore` に `!.env.sample` を足す

---

## ステップ 5: DB 接続と Better Auth のサーバー設定を作る

`src/lib/db.ts`:

```ts
import { Pool } from "pg";

export const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
});
```

`src/lib/auth.ts`:

```ts
import { betterAuth } from "better-auth";
import { nextCookies } from "better-auth/next-js";

import { pool } from "@/lib/db";

export const auth = betterAuth({
  database: pool,
  emailAndPassword: {
    enabled: true,
  },
  plugins: [nextCookies()], // 必ず plugins の最後に置く
});
```

`nextCookies()` は、Server Action から `auth.api.signInEmail` などを呼んだときに Cookie をセットするためのプラグイン。クライアントの `authClient` からしか呼ばない場合は無くても動くが、入れておくと Server Action に切り替えたときに困らない。

`src/lib/session.ts`（サーバー側でセッションを取得するユーティリティ）:

```ts
import { headers } from "next/headers";

import { auth } from "@/lib/auth";

export async function getCurrentSession(requestHeaders?: Headers) {
  return auth.api.getSession({
    headers: requestHeaders ?? (await headers()),
  });
}
```

---

## ステップ 6: Better Auth の API ルートを追加する

`src/app/api/auth/[...all]/route.ts`:

```ts
import { auth } from "@/lib/auth";
import { toNextJsHandler } from "better-auth/next-js";

export const { GET, POST } = toNextJsHandler(auth);
```

---

## ステップ 7: Better Auth のテーブルを作成する

```bash
pnpm dlx auth@latest migrate --yes
```

- Better Auth の CLI は `auth` パッケージになった。以前の `@better-auth/cli` は 1.4 系で更新が止まっているので使わない。
- `--yes` は確認の質問を省く。エージェントや CI から実行するときに付ける。
- CLI は `src/lib/auth.ts` を読み込み、`.env.local` の `DATABASE_URL` を使う。実行前に PostgreSQL コンテナが起動していることを確認する。
- プラグインを足すなどして Better Auth の設定を変えたら、もう一度実行する。

テーブル確認:

```bash
docker compose exec db psql -U todo_user -d todo_app -c '\dt'
```

`user` / `session` / `account` / `verification` の4つが作られていれば成功。

---

## ステップ 8: クライアント側の認証ユーティリティを作る

`src/lib/auth-client.ts`:

```ts
import { createAuthClient } from "better-auth/react";

export const authClient = createAuthClient();
export const { signIn, signOut, signUp, useSession, getSession } = authClient;
```

---

## ステップ 9: Todo テーブルを追加する

`sql/init/001_create_todos.sql` を作成して管理する:

```sql
create table if not exists todos (
  id uuid primary key default uuidv7(),
  user_id text not null references "user" (id) on delete cascade,
  title text not null,
  completed boolean not null default false,
  created_at timestamptz not null default now()
);

create index if not exists todos_user_id_created_at_idx on todos (user_id, created_at desc);
```

- `uuidv7()` は PostgreSQL 18 で追加された、時刻順に並ぶ UUID。17 以下では `gen_random_uuid()` を使う（13 以降は標準で入っており、`pgcrypto` 拡張は要らない）。
- `user_id` は Better Auth の `user` テーブルを参照する。`user` は予約語なので二重引用符で囲む。Better Auth のテーブルを先に作っておくこと（ステップ 7）。

実行:

```bash
docker compose exec -T db psql -U todo_user -d todo_app < sql/init/001_create_todos.sql
```

確認:

```bash
docker compose exec db psql -U todo_user -d todo_app -c '\dt'
docker compose exec db psql -U todo_user -d todo_app -c '\d todos'
```

---

## ステップ 10: ディレクトリ構成

```
src/
  app/
    sign-in/
    sign-up/
    todos/
    api/
      auth/[...all]/
      todos/
        [id]/
        _lib/
          todos.ts     # CRUD ロジック（requireCurrentUserId 等）
  components/
    auth-form.tsx
    sign-out-button.tsx
    todo-app.tsx
  lib/
    auth.ts
    auth-client.ts
    db.ts
    session.ts         # getCurrentSession ユーティリティ
sql/
  init/
    001_create_todos.sql
```

`src/app/api/todos/_lib/todos.ts` に CRUD ロジックをまとめる例:

```ts
import { pool } from "@/lib/db";
import { getCurrentSession } from "@/lib/session";

export async function requireCurrentUserId() {
  const session = await getCurrentSession();
  if (!session?.user) throw new Error("Unauthorized");
  return session.user.id;
}

export async function listTodosForCurrentUser() {
  const userId = await requireCurrentUserId();
  const { rows } = await pool.query(
    `select id, user_id, title, completed, created_at
     from todos where user_id = $1 order by created_at desc`,
    [userId],
  );
  return rows;
}
```

### ページの保護

認証が必要なページは、ページ（Server Component）か Route Handler の中で `getCurrentSession()` を呼んで確かめる。

```tsx
import { redirect } from "next/navigation";

import { getCurrentSession } from "@/lib/session";

export default async function TodosPage() {
  const session = await getCurrentSession();
  if (!session) redirect("/sign-in");
  // ...
}
```

Next.js 16 では `middleware.ts` が `proxy.ts` に変わった（関数名も `proxy`）。`proxy.ts` で Cookie の有無だけを見てリダイレクトする方法は、未ログインの利用者を早めに振り分けるためのもので、認可の代わりにはならない。データを返す場所では必ずセッションを確かめる。

---

## ステップ 11: アプリを Docker 化する

認証と CRUD が動いてから Dockerfile を作る。

`next.config.ts`:

```ts
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
};

export default nextConfig;
```

`.dockerignore`（必ず作る。無いとホストの `node_modules` と `.env.local` がイメージに入る）:

```
node_modules
.next
.git
.env*
Dockerfile
docker-compose*.yaml
README.md
```

`Dockerfile`:

```dockerfile
FROM node:24-alpine AS base
WORKDIR /app
RUN corepack enable pnpm

FROM base AS deps
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml* .npmrc* ./
RUN pnpm install --frozen-lockfile

FROM base AS builder
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ENV NODE_ENV=production
RUN pnpm build

FROM node:24-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
ENV PORT=3000
ENV HOSTNAME="0.0.0.0"

COPY --from=builder --chown=node:node /app/public ./public
COPY --from=builder --chown=node:node /app/.next/standalone ./
COPY --from=builder --chown=node:node /app/.next/static ./.next/static

USER node
EXPOSE 3000
CMD ["node", "server.js"]
```

- ベースイメージは Node.js 24（LTS）。`corepack enable pnpm` は、`package.json` の `packageManager` に書かれた版の pnpm を使う。
- Node.js 25 以降のイメージには Corepack が入っていない。26 以降を使う場合は `RUN corepack enable pnpm` を `RUN npm install -g pnpm@<packageManager と同じ版>` に替える。
- `HOSTNAME="0.0.0.0"` を指定しないと、コンテナの外からつながらないことがある。
- 実行は root ではなく `node` ユーザーで行う。
- `NEXT_PUBLIC_` で始まる環境変数はビルド時に埋め込まれる。使う場合は `builder` ステージに `ARG` / `ENV` で渡す。`DATABASE_URL` や `BETTER_AUTH_SECRET` は実行時に渡すもので、イメージには入れない。

---

## ステップ 12: 本番想定の Compose を作る

`docker-compose.yaml` に `app` サービスを追加する:

```yaml
services:
  app:
    build:
      context: .
    container_name: todo-app
    depends_on:
      db:
        condition: service_healthy
    environment:
      DATABASE_URL: postgres://todo_user:todo_pass@db:5432/todo_app
      BETTER_AUTH_SECRET: ${BETTER_AUTH_SECRET:?BETTER_AUTH_SECRET を設定してください}
      BETTER_AUTH_URL: http://localhost:3000
      INTERNAL_API_BASE_URL: http://app:3000
    ports:
      - "3000:3000"

  db:
    image: postgres:18
    container_name: todo-postgres
    restart: unless-stopped
    environment:
      POSTGRES_DB: todo_app
      POSTGRES_USER: todo_user
      POSTGRES_PASSWORD: todo_pass
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U todo_user -d todo_app"]
      interval: 5s
      timeout: 5s
      retries: 10

volumes:
  postgres_data:
```

起動:

```bash
docker compose --env-file .env.local up --build
```

`--env-file .env.local` は、Compose ファイルの `${BETTER_AUTH_SECRET}` に `.env.local` の値を入れるための指定。秘密の値を Compose ファイルに直接書かない。

ブラウザで確認: `http://localhost:3000`

コマンドで確認する場合:

```bash
curl -i -X POST http://localhost:3000/api/auth/sign-up/email \
  -H 'Content-Type: application/json' \
  -H 'Origin: http://localhost:3000' \
  -d '{"name":"Test User","email":"test@example.com","password":"correct-horse-battery"}'
```

`200` と `set-cookie: better-auth.session_token=...` が返れば、アプリから DB までつながっている。

---

## 開発時のクイックスタート

```bash
docker compose up -d --wait db           # PostgreSQL だけ起動
pnpm install
pnpm dlx auth@latest migrate --yes       # Better Auth テーブル作成
pnpm dev                                 # 開発サーバー起動
```

日時をサーバーとクライアントで揃えたい場合は、`package.json` の `dev` スクリプトを `TZ=Etc/UTC next dev` にする。

app + db をまとめて起動する場合:

```bash
docker compose --env-file .env.local up --build
```

---

## 参考

- Better Auth Installation: <https://better-auth.com/docs/installation>
- Better Auth Next.js Integration: <https://better-auth.com/docs/integrations/next>
- Better Auth PostgreSQL: <https://better-auth.com/docs/adapters/postgresql>
- Better Auth CLI: <https://better-auth.com/docs/concepts/cli>
- Next.js Deploying (Docker): <https://nextjs.org/docs/app/getting-started/deploying>
- Next.js `output: "standalone"`: <https://nextjs.org/docs/app/api-reference/config/next-config-js/output>
- Next.js 公式の Docker 例: <https://github.com/vercel/next.js/tree/canary/examples/with-docker>
- PostgreSQL 公式イメージ（`PGDATA` とボリューム）: <https://hub.docker.com/_/postgres>
