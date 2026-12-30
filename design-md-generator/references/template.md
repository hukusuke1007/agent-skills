---
version: alpha
name: {{ProjectName}}
description: {{一行の説明: 何のプロダクトで、どんな印象か}}
colors:
  primary: "{{#RRGGBB}}"
  on-primary: "{{#RRGGBB}}"
  primary-hover: "{{#RRGGBB}}"
  secondary: "{{#RRGGBB}}"
  tertiary: "{{#RRGGBB}}"
  neutral: "{{#RRGGBB}}"
  surface: "{{#RRGGBB}}"
  on-surface: "{{#RRGGBB}}"
  on-surface-variant: "{{#RRGGBB}}"
  outline: "{{#RRGGBB}}"
  error: "{{#RRGGBB}}"
  on-error: "{{#RRGGBB}}"
typography:
  headline-display:
    fontFamily: {{FontName}}
    fontSize: {{48px}}
    fontWeight: {{700}}
    lineHeight: {{1.2}}
    letterSpacing: {{-0.01em}}
  headline-lg:
    fontFamily: {{FontName}}
    fontSize: {{32px}}
    fontWeight: {{700}}
    lineHeight: {{1.3}}
  headline-md:
    fontFamily: {{FontName}}
    fontSize: {{22px}}
    fontWeight: {{700}}
    lineHeight: {{1.4}}
  body-lg:
    fontFamily: {{FontName}}
    fontSize: {{18px}}
    fontWeight: {{400}}
    lineHeight: {{1.8}}
  body-md:
    fontFamily: {{FontName}}
    fontSize: {{16px}}
    fontWeight: {{400}}
    lineHeight: {{1.8}}
  body-sm:
    fontFamily: {{FontName}}
    fontSize: {{14px}}
    fontWeight: {{400}}
    lineHeight: {{1.7}}
  label-md:
    fontFamily: {{FontName}}
    fontSize: {{14px}}
    fontWeight: {{500}}
    lineHeight: {{1.4}}
    letterSpacing: {{0.02em}}
rounded:
  none: 0px
  sm: {{4px}}
  md: {{8px}}
  lg: {{16px}}
  full: 9999px
spacing:
  base: {{8px}}
  xs: {{4px}}
  sm: {{8px}}
  md: {{16px}}
  lg: {{24px}}
  xl: {{48px}}
  section: {{96px}}
  gutter: {{24px}}
  container-max: {{1120px}}
motion:
  state-change:
    duration: {{120ms}}
    delay: 0ms
    timingFunction: {{ease-out}}
  surface-enter:
    duration: {{240ms}}
    delay: 0ms
    timingFunction: {{cubic-bezier(0.2, 0, 0, 1)}}
  surface-exit:
    duration: {{160ms}}
    delay: 0ms
    timingFunction: {{cubic-bezier(0.3, 0, 1, 1)}}
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.label-md}"
    rounded: "{rounded.md}"
    padding: {{12px}}
    height: {{44px}}
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
    textColor: "{colors.on-primary}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.label-md}"
    rounded: "{rounded.md}"
    padding: {{12px}}
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.lg}"
    padding: {{24px}}
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.sm}"
    padding: {{12px}}
---

# {{ProjectName}} Design System

## Overview

{{見た目と雰囲気の全体像を2〜3文で。遊び心があるのか堅いのか、詰まっているのか余白が多いのか}}

- {{特徴1: 背景と文字の関係}}
- {{特徴2: 主役にする要素（写真・文字組みなど）}}
- {{特徴3: 形と装飾の方針}}
- {{対象の利用者と、優先すること}}

## Colors

{{配色の考え方を1文で}}

- **Primary ({{#RRGGBB}}):** {{色の呼び名}}。{{使う場所}}
- **Secondary ({{#RRGGBB}}):** {{色の呼び名}}。{{使う場所}}
- **Tertiary ({{#RRGGBB}}):** {{色の呼び名}}。{{使う場所}}
- **Neutral ({{#RRGGBB}}):** {{色の呼び名}}。{{使う場所}}
- **Surface ({{#RRGGBB}}) / On Surface ({{#RRGGBB}}):** {{面と、その上の文字}}
- **Outline ({{#RRGGBB}}):** {{罫線・枠}}
- **Error ({{#RRGGBB}}):** {{エラーと取り消せない操作}}

## Typography

{{使う書体と、その役割を1文で}}

- **Headlines:** {{書体・ウェイト・組み方}}
- **Body:** {{サイズ・行間}}
- **Labels:** {{ボタンやチップの文字}}
- {{和欧混植やウェイトの数などの原則}}

## Layout

{{グリッドと余白の方針を1文で}}

- {{セクション間の余白（デスクトップ / モバイル）}}
- {{カード間・カード内の余白}}
- {{最大幅と1行の長さ}}

## Elevation & Depth

{{面の重なりをどう表すか。影を使うのか、色の差や罫線で表すのか}}

- {{通常の面の表し方}}
- {{浮かせる面（メニュー、ダイアログ）の影の値}}

## Shapes

{{角の丸みの方針を1文で}}

- {{部品ごとの角丸（入力欄 / ボタン / カード）}}
- {{完全な丸を使う部品}}

## Motion & Micro-interaction

{{動きの方針を1文で}}

- {{ホバー・押下の変化の長さ}}
- {{面が現れる・消える動き}}
- {{入れない動き。`prefers-reduced-motion` の扱い}}

## Voice & Content Strategy

- **Tone of voice:** {{2〜3語の形容と、避ける言い回し}}
- **Terminology:** {{プロダクト内の用語と、使わない言い換え}}
- **Button and action labels:** {{ラベルの付け方}}
- **Empty, loading, and error states:** {{空の状態とエラーの書き方}}
- **Numbers, dates, and units:** {{日付・数値・単位の書き方}}

## Components

- **Buttons:** {{高さ、種類の使い分け、状態}}
- **Cards:** {{面、角丸、罫線や影}}
- **Input fields:** {{高さ、枠、フォーカス時}}
- **{{その他の部品}}:** {{方針}}

## Do's and Don'ts

- Do: {{守ること1}}
- Do: {{守ること2}}
- Do: {{守ること3}}
- Don't: {{しないこと1}}
- Don't: {{しないこと2}}
- Don't: {{しないこと3}}

## Responsive Behavior

- **Breakpoints:** {{モバイル / タブレット / デスクトップの境界}}
- **Touch targets:** {{押せる要素の最小サイズ}}
- **Collapsing strategy:** {{列の減らし方、ナビゲーションの畳み方}}

## Agent Prompt Guide

- {{そのまま使える依頼文の例1（部品名とトークン名を入れる）}}
- {{そのまま使える依頼文の例2}}
- {{新しい部品を足すときの手順}}

**Source:** {{入力元（URL / 画像 / テキスト要件）}}（{{抽出方法}}、{{YYYY-MM}}）
