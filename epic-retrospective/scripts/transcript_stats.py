#!/usr/bin/env python3
"""エージェントの会話の記録から、利用者の発言、止まっていた時間、エラーを取り出す。

使い方:
  transcript_stats.py <記録.jsonl> [--from "2026-11-19 15:00"] [--to "2026-11-20 08:00"]
                      [--gap-minutes 20] [--utc-offset 9] [--all]

- 記録の形（行ごとに step_index と created_at を持つ形、timestamp と message を持つ形）は自動で見分ける。
- 時刻は --utc-offset の時差（既定は日本時間の 9）で表示する。--from と --to も同じ時差で書く。
- 発言の種類は語による下書きである。1通ずつ読んで直す（references/classification.md）。
- --all を付けると、通知（PR の更新、サブエージェントの完了）も一覧に出す。
"""
import argparse
import collections
import datetime
import json
import pathlib
import re
import sys

LOCAL = datetime.timezone(datetime.timedelta(hours=9))

STATUS = re.compile(r"状況|どうなって|どう？|動いて|うごいて|とまっ|止まっ|やり取りできます|今は")
DOUBT = re.compile(r"ほんと|ちゃんと|したの？|されてますか|やった？|本当に")
MEANING = re.compile(r"ってなに|って何|なんだっけ|なんでしょうか|どういう|どれですか|何をみれば|具体的に|わかりません|日本語で")
ACK = re.compile(r"^(はい|OK|ＯＫ|了解|おねがい|お願いします|案[A-Z]で)[。、！\s]*.{0,12}$", re.I)
NOTICE = re.compile(r"^(Delegated task|Update on pull request|Context handoff|<task-notification|<local-command|This session is being continued|\[Request interrupted)")


def to_local(stamp):
    return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(LOCAL)


def clean(text):
    inner = re.search(r"<user_request>(.*?)</user_request>", text, flags=re.S)
    if inner:
        text = inner.group(1)
    text = re.sub(r"<t3_code_instructions>.*?</t3_code_instructions>", "", text, flags=re.S)
    text = re.sub(r"<runtime_info>.*?</runtime_info>", "", text, flags=re.S)
    text = re.sub(r"<ADDITIONAL_METADATA>.*?</ADDITIONAL_METADATA>", "", text, flags=re.S)
    text = re.sub(r"<system-reminder>.*?</system-reminder>", "", text, flags=re.S)
    text = re.sub(r"</?(USER_REQUEST|user_request)>", "", text)
    text = re.sub(r"<t3_code_instructions>.*", "（前置きだけが残った発言。記録を直接読む）", text, flags=re.S)
    return re.sub(r"\s+", " ", text).strip()


def read_step_log(rows):
    events = []
    for row in rows:
        when = to_local(row["created_at"])
        if row["type"] == "USER_INPUT":
            events.append((when, "user", clean(row.get("content", ""))))
        elif row["type"] == "ERROR_MESSAGE":
            events.append((when, "error", clean(row.get("content", ""))))
        else:
            events.append((when, "agent", ""))
    return events


def read_message_log(rows):
    events = []
    for row in rows:
        stamp = row.get("timestamp")
        if not stamp or row.get("isSidechain"):
            continue
        when = to_local(stamp)
        if row.get("type") == "user" and not row.get("isMeta"):
            content = row.get("message", {}).get("content")
            if isinstance(content, list):
                content = " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
            text = clean(content or "")
            events.append((when, "user" if text else "agent", text))
        elif row.get("type") in ("assistant", "user"):
            events.append((when, "agent", ""))
    return events


def classify(text):
    if NOTICE.search(text):
        return "通知"
    if len(text) <= 40 and DOUBT.search(text):
        return "疑い・抜けの指摘"
    if len(text) <= 40 and STATUS.search(text):
        return "状況の確認"
    if len(text) <= 80 and MEANING.search(text):
        return "意味の聞き直し"
    if ACK.search(text):
        return "承認だけ"
    if DOUBT.search(text):
        return "疑い・抜けの指摘"
    return "依頼・決定・質問"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--from", dest="start")
    parser.add_argument("--to", dest="end")
    parser.add_argument("--gap-minutes", type=float, default=20)
    parser.add_argument("--utc-offset", type=float, default=9)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    global LOCAL
    LOCAL = datetime.timezone(datetime.timedelta(hours=args.utc_offset))

    path = pathlib.Path(args.file).expanduser()
    if not path.exists():
        sys.exit(f"記録が無い: {path}")
    rows = []
    for line in path.read_text(errors="replace").splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    if not rows:
        sys.exit("読める行が無い")
    events = read_step_log(rows) if "step_index" in rows[0] else read_message_log(rows)

    def bound(value):
        return datetime.datetime.strptime(value, "%Y-%m-%d %H:%M").replace(tzinfo=LOCAL) if value else None

    start, end = bound(args.start), bound(args.end)
    if end:
        end += datetime.timedelta(seconds=59)
    events = [e for e in events if (not start or e[0] >= start) and (not end or e[0] <= end)]
    events.sort(key=lambda e: e[0])
    if not events:
        sys.exit("期間の中に記録が無い")

    users = [(when, text, classify(text)) for when, kind, text in events if kind == "user" and text]
    counts = collections.Counter(kind for _, _, kind in users)
    human = sum(n for kind, n in counts.items() if kind != "通知")

    print(f"# {path.name}")
    print(f"期間: {events[0][0]:%Y-%m-%d %H:%M} 〜 {events[-1][0]:%Y-%m-%d %H:%M}（UTC{args.utc_offset:+g}）")
    print(f"\n## 利用者の発言の種類（下書き。通知を除く {human} 通）\n")
    print("| 種類 | 通 |\n| --- | --- |")
    for kind, n in counts.most_common():
        print(f"| {kind} | {n} |")

    print(f"\n## 記録が {args.gap_minutes:g} 分以上 空いた所\n")
    print("| 最後の記録 | 次の記録 | 空いた時間 | 次の記録の中身 |\n| --- | --- | --- | --- |")
    for (before, _, _), (after, kind, text) in zip(events, events[1:]):
        minutes = (after - before).total_seconds() / 60
        if minutes >= args.gap_minutes:
            label = text[:50] if kind == "user" else "（エージェントの記録）"
            print(f"| {before:%m-%d %H:%M} | {after:%m-%d %H:%M} | {int(minutes // 60)}時間{int(minutes % 60)}分 | {label} |")
    print("\n空いた時間は、利用者が席を外していた時間と、エージェントが止まっていた時間の両方を含む。前後の発言で見分ける。")

    errors = [(when, text) for when, kind, text in events if kind == "error"]
    if errors:
        print("\n## 記録に残ったエラー\n")
        for when, text in errors:
            print(f"- {when:%m-%d %H:%M} {text[:120]}")

    print("\n## 利用者の発言の一覧\n")
    print("| 時刻 | 種類（下書き） | 発言 |\n| --- | --- | --- |")
    for when, text, kind in users:
        if kind == "通知" and not args.all:
            continue
        print(f"| {when:%m-%d %H:%M} | {kind} | {text[:140].replace('|', '｜')} |")


if __name__ == "__main__":
    main()
