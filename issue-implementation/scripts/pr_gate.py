#!/usr/bin/env python3
"""push と PR の前に、検査の結果（pr_check.py の出力）がそろっているかを調べる PRゲート。

使い方:
  pr_gate.py --repo {対象} --check tasks/.../pr-check-{略称}-1.md [--require e2e]

OK になるのは、次を全部満たすときだけ（終了コード 0）。満たさないものを並べて、終了コード 1 で終わる。
- 検査の結果のファイルがある。
- 結果を取ったコミットが、今の HEAD と同じで、コミットしていない変更が無い状態で流している。
- 今の作業ツリーにも、コミットしていない変更が無い。
- 流した検査は、最後に流した結果が全部「成功」である（実行中、失敗、上限時間は NG）。
- --require の語を含む検査（E2E など）が、成功で入っている。E2E を足す・直す PR、Issue の最後の PR で付ける。
  付けないときは、--only でだけ流す検査（optional）が「流していない」でも OK にする。
"""
import argparse
import pathlib
import re
import subprocess
import sys

COMMIT = re.compile(r"のコミット `([0-9a-f]+)` で流した。(.*)")
ROW = re.compile(r"^\| `(.+)` \| ([^|]+) \| [^|]* \| [^|]*\|$")


def git(repo, *args):
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return done.stdout.strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--check", required=True)
    parser.add_argument("--require", action="append", default=[])
    args = parser.parse_args()

    repo = pathlib.Path(args.repo).resolve()
    check = pathlib.Path(args.check)
    if not check.exists():
        sys.exit(f"[pr_gate] NG: 検査の結果が無い（{check}）。pr_check.py を流す")

    head = git(repo, "rev-parse", "--short", "HEAD")
    problems = []
    if git(repo, "status", "--porcelain"):
        problems.append("今の作業ツリーに、コミットしていない変更がある")

    results = {}
    commits = []
    for line in check.read_text().splitlines():
        found = COMMIT.search(line)
        if found:
            commits.append(found.group(1))
            if "コミットしていない変更は無い" not in found.group(2):
                problems.append(f"コミット `{found.group(1)}` の結果は、コミットしていない変更がある状態で流している")
            continue
        row = ROW.match(line.strip())
        if row:
            status = row.group(2).strip()
            if status == "流していない" and row.group(1) in results:
                continue
            results[row.group(1)] = status

    if not commits:
        problems.append("結果のファイルに、流したコミットの記録が無い")
    for commit in sorted(set(commits)):
        if not (head.startswith(commit) or commit.startswith(head)):
            problems.append(f"結果を取ったコミット `{commit}` が、今の HEAD `{head}` と違う。コミットした後に流し直す")
    if not results:
        problems.append("結果の表に行が無い")
    for command, status in results.items():
        if status not in ("成功", "流していない"):
            problems.append(f"`{command}` が成功していない（{status}）")
    for word in args.require:
        if not any(word in command and status == "成功" for command, status in results.items()):
            problems.append(f"「{word}」を含む検査が、成功で入っていない")

    if problems:
        print("[pr_gate] NG（push と PR の前に直す）:")
        for problem in problems:
            print(f"  - {problem}")
        sys.exit(1)
    print(f"[pr_gate] OK: `{head}` で {len(results)} つの検査が成功している")


if __name__ == "__main__":
    main()
