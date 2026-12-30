---
version: alpha
name: Kumo Notes
description: 個人と小さなチーム向けのノートアプリ。静かで集中しやすい、紙に近い画面。
colors:
  primary: "#2F5D50"
  on-primary: "#FFFFFF"
  primary-hover: "#254A40"
  secondary: "#5B6470"
  tertiary: "#C2410C"
  neutral: "#F7F5F0"
  surface: "#FFFFFF"
  on-surface: "#1F2933"
  on-surface-variant: "#52606D"
  outline: "#D9D4C7"
  error: "#B42318"
  on-error: "#FFFFFF"
typography:
  headline-display:
    fontFamily: Noto Serif JP
    fontSize: 48px
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: -0.01em
  headline-lg:
    fontFamily: Noto Serif JP
    fontSize: 32px
    fontWeight: 700
    lineHeight: 1.3
  headline-md:
    fontFamily: Noto Sans JP
    fontSize: 22px
    fontWeight: 700
    lineHeight: 1.4
  body-lg:
    fontFamily: Noto Sans JP
    fontSize: 18px
    fontWeight: 400
    lineHeight: 1.8
  body-md:
    fontFamily: Noto Sans JP
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.8
  body-sm:
    fontFamily: Noto Sans JP
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.7
  label-md:
    fontFamily: Noto Sans JP
    fontSize: 14px
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: 0.02em
rounded:
  none: 0px
  sm: 4px
  md: 8px
  lg: 16px
  full: 9999px
spacing:
  base: 8px
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 48px
  section: 96px
  gutter: 24px
  container-max: 1120px
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 240ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 160ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.label-md}"
    rounded: "{rounded.md}"
    padding: 12px
    height: 44px
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
    textColor: "{colors.on-primary}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.label-md}"
    rounded: "{rounded.md}"
    padding: 12px
    height: 44px
  button-danger:
    backgroundColor: "{colors.error}"
    textColor: "{colors.on-error}"
    typography: "{typography.label-md}"
    rounded: "{rounded.md}"
    padding: 12px
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.lg}"
    padding: 24px
  card-muted:
    backgroundColor: "{colors.neutral}"
    textColor: "{colors.on-surface-variant}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.lg}"
    padding: 16px
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.sm}"
    padding: 12px
    height: 44px
  chip:
    backgroundColor: "{colors.neutral}"
    textColor: "{colors.secondary}"
    typography: "{typography.label-md}"
    rounded: "{rounded.full}"
    padding: 8px
  link:
    textColor: "{colors.tertiary}"
    typography: "{typography.body-md}"
  hero:
    backgroundColor: "{colors.neutral}"
    textColor: "{colors.on-surface}"
    typography: "{typography.headline-display}"
    padding: 96px
  page-title:
    textColor: "{colors.on-surface}"
    typography: "{typography.headline-lg}"
  section-title:
    textColor: "{colors.on-surface}"
    typography: "{typography.headline-md}"
  lead:
    textColor: "{colors.on-surface-variant}"
    typography: "{typography.body-lg}"
  divider:
    backgroundColor: "{colors.outline}"
    height: 1px
---

# Kumo Notes Design System

## Overview

紙のノートに近い、静かで集中しやすい画面。装飾を抑え、余白と文字組みで階層を作る。

- 生成りの背景（Neutral）に白いカードを重ね、影ではなく色の差で面を分ける
- 見出しは明朝体、本文と操作部品はゴシック体。書く場所らしい落ち着きを出す
- 操作を促す色は深緑（Primary）の1色に絞る。朱色（Tertiary）はリンクと強調だけに使う
- 対象は個人と10人以下のチーム。機能の多さより、迷わず書けることを優先する

## Colors

落ち着いた深緑を主役に、生成りと墨色で支える。

- **Primary (#2F5D50):** 深緑。主要な操作（保存、作成）と選択中の状態に使う
- **Secondary (#5B6470):** 中間の灰色。補助的なラベルやチップの文字に使う
- **Tertiary (#C2410C):** 朱色。本文中のリンクと、1画面に1か所までの強調に使う
- **Neutral (#F7F5F0):** 生成り。ページの背景と、控えめなカードの面に使う
- **Surface (#FFFFFF) / On Surface (#1F2933):** カードと入力欄の面、その上の文字
- **Outline (#D9D4C7):** 罫線と入力欄の枠
- **Error (#B42318):** 削除などの取り消せない操作と、エラーの表示

## Typography

見出しは **Noto Serif JP**、本文と操作部品は **Noto Sans JP**。

- **Headlines:** 明朝体の太字。行間を詰めて、紙面の見出しのように組む
- **Body:** 16px、行間1.8。長い文章を読み書きしやすい行間にする
- **Labels:** 14px のゴシック体、ウェイト500。ボタンとチップの文字に使う
- 1画面で使うウェイトは400、500、700の3つまで

## Layout

最大幅 1120px の中央寄せ。8px を基本単位にした余白のスケールを使う。

- セクションの間は 96px（モバイルでは 48px）
- カードの間は 24px。カードの内側の余白も 24px
- ノートの本文は1行を全角40字前後に収める

## Elevation & Depth

影はほとんど使わない。生成りの背景に白いカードを置き、色の差と 1px の罫線で面を分ける。

- 通常のカード: 影なし、`1px solid` の Outline
- 浮かせる面（メニュー、ダイアログ）だけ `0 8px 24px rgba(31, 41, 51, 0.12)` を使う

## Shapes

角は控えめに丸める。

- 入力欄は 4px、ボタンは 8px、カードは 16px
- チップとアバターだけ完全な丸（`full`）にする
- 1つの面の中で、丸い角と直角を混ぜない

## Motion & Micro-interaction

動きは短く、目立たせない。

- ホバーや押下の変化は 120ms で終える
- メニューやダイアログは 240ms で現れ、160ms で消える
- 繰り返す動きと、飾りだけの動きは入れない。`prefers-reduced-motion` を尊重する

## Voice & Content Strategy

- **Tone of voice:** 落ち着いた、簡潔な言葉。感嘆符と宣伝めいた言い回しを使わない
- **Terminology:** 「ノート」（「メモ」「ドキュメント」と書かない）、「ノートブック」（「フォルダ」と書かない）
- **Button and action labels:** 結果を表す動詞にする（「保存する」「ノートを作る」）。「OK」「送信」は使わない
- **Empty, loading, and error states:** 空の一覧には、何が入る場所かと、最初の1件を作る操作を書く。エラーには、何が失敗したかと、次にできる操作を書く
- **Numbers, dates, and units:** 日付は `2026年12月30日`、一覧では「3分前」のような相対表記

## Components

- **Buttons:** 高さ 44px。主要な操作は `button-primary`、それ以外は枠線つきの `button-secondary`。削除は `button-danger`
- **Cards:** 白い面に 16px の角丸と 1px の罫線。控えめな情報は `card-muted`
- **Input fields:** 高さ 44px、4px の角丸。フォーカス時は枠を Primary の 2px にする
- **Chips:** 生成りの面に灰色の文字、完全な丸。タグの表示に使う
- **Links:** 朱色の文字に下線。ホバーで下線を消さない

## Do's and Don'ts

- Do: 主要な操作のボタンは1画面に1つにする
- Do: 面の区別は影ではなく、背景色と罫線でつける
- Do: 文字と背景のコントラスト比を 4.5:1 以上に保つ
- Don't: Primary と Tertiary を同じ部品の中で並べない
- Don't: グラデーションと、強い影を使わない
- Don't: 見出し以外に明朝体を使わない

## Responsive Behavior

- **Breakpoints:** モバイル 〜599px、タブレット 600〜1023px、デスクトップ 1024px〜
- **Touch targets:** 押せる要素は 44×44px 以上
- **Collapsing strategy:** カードの列は 3 → 2 → 1。サイドバーは 1023px 以下でドロワーにする

## Agent Prompt Guide

- 「`button-primary` を使った保存ボタンを作って。高さ 44px、ホバーで `button-primary-hover`」
- 「ノートの一覧をカードで作って。`card` を 24px 間隔で並べ、モバイルでは1列にする」
- 新しい部品を足すときは、先にこのファイルの `components` にトークンを足してから実装する

**Source:** テキスト要件から生成（2026-12、推定値を含まない架空の例）
