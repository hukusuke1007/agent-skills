#!/usr/bin/env python3
"""Git 履歴から、修正の多いファイルと、別ディレクトリで一緒に変わるファイルの組を出す。

作業ツリーは読まず、ブランチも切り替えない。`git log <ref>` と `git ls-tree <ref>` だけを使う。
"""

import argparse
import collections
import itertools
import os
import re
import subprocess
import sys

DEFAULT_SKIP = (
    r"(pnpm-lock|package-lock|npm-shrinkwrap|yarn\.lock|Cargo\.lock|poetry\.lock|Gemfile\.lock|go\.sum|"
    r"\.md$|\.snap$|/__generated__/|/generated/|\.generated\.|(^|/)package\.json$|\.log$|"
    r"^docs/|^design/|^vendor/|\.png$|\.jpe?g$|\.svg$)"
)
DEFAULT_TEST = r"(\.test\.|\.spec\.|_test\.|(^|/)test_|/tests?/|(^|/)e2e/|__tests__)"
DEFAULT_FIX = r"^(fix|hotfix|revert)|fix[:(]|修正|バグ|不具合"


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, capture_output=True, text=True, errors="replace"
    ).stdout


def read_commits(repo, ref, since):
    args = ["log", ref, "--no-merges", "--name-only", "--date=short", "--format=@@%H|%ad|%an|%s"]
    if since:
        args.append(f"--since={since}")
    commits = []
    for line in git(repo, *args).splitlines():
        if line.startswith("@@"):
            sha, date, author, subject = line[2:].split("|", 3)
            commits.append({"sha": sha, "date": date, "author": author, "subject": subject, "files": []})
        elif line:
            commits[-1]["files"].append(line)
    return commits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", help="Git リポジトリのパス")
    parser.add_argument("--ref", default="HEAD", help="調べるコミットやブランチ（例: origin/main）")
    parser.add_argument("--since", help="この日より後のコミットだけを数える（例: YYYY-MM-DD）")
    parser.add_argument("--min-co", type=int, default=7, help="一緒に変わった回数の下限")
    parser.add_argument("--min-conf", type=float, default=0.45, help="少ないほうの変更回数に対する割合の下限")
    parser.add_argument("--max-files", type=int, default=25, help="これより多くのファイルを変えたコミットは組の集計から除く")
    parser.add_argument("--top", type=int, default=60, help="各表に出す行数")
    parser.add_argument("--skip", default=DEFAULT_SKIP, help="除くパスの正規表現")
    parser.add_argument("--extra-skip", help="追加で除くパスの正規表現（例: ^src/）")
    parser.add_argument("--test", default=DEFAULT_TEST, help="テストと見なすパスの正規表現（集計から除く）")
    parser.add_argument("--fix", default=DEFAULT_FIX, help="修正コミットと見なす件名の正規表現")
    args = parser.parse_args()

    skip = re.compile(args.skip)
    extra_skip = re.compile(args.extra_skip) if args.extra_skip else None
    test = re.compile(args.test)
    fix = re.compile(args.fix, re.I)

    all_commits = read_commits(args.repo, args.ref, args.since)
    seen = set()
    commits = []
    for commit in all_commits:
        key = (commit["author"], commit["subject"], tuple(sorted(commit["files"])))
        if key not in seen:
            seen.add(key)
            commits.append(commit)
    duplicates = len(all_commits) - len(commits)
    existing = set(git(args.repo, "ls-tree", "-r", "--name-only", args.ref).splitlines())
    resolved = git(args.repo, "rev-parse", "--short", args.ref).strip()

    changes = collections.Counter()
    fixes = collections.Counter()
    pair_changes = collections.Counter()
    together = collections.Counter()
    fix_commits = 0

    for commit in commits:
        is_fix = bool(fix.search(commit["subject"]))
        fix_commits += is_fix
        sources = sorted(
            {
                path
                for path in commit["files"]
                if path in existing
                and not skip.search(path)
                and not test.search(path)
                and not (extra_skip and extra_skip.search(path))
            }
        )
        for path in sources:
            changes[path] += 1
            fixes[path] += is_fix
        if len(sources) > args.max_files:
            continue
        for path in sources:
            pair_changes[path] += 1
        for left, right in itertools.combinations(sources, 2):
            if os.path.dirname(left) != os.path.dirname(right):
                together[(left, right)] += 1

    print(f"# 対象: {args.ref} ({resolved})  マージを除くコミット: {len(commits)}  修正コミット（件名で判定）: {fix_commits}  除いた取り込み直し（作者・件名・ファイルが同じ）: {duplicates}")
    print()
    print("## 修正の多いファイル（修正/変更）")
    for path, count in fixes.most_common(args.top):
        if count:
            print(f"{count}/{changes[path]}\t{path}")

    rows = []
    for (left, right), count in together.items():
        if count < args.min_co:
            continue
        confidence = count / min(pair_changes[left], pair_changes[right])
        if confidence >= args.min_conf:
            rows.append((count, confidence, left, right))
    rows.sort(key=lambda row: (-row[0], -row[1]))

    print()
    print(f"## 別ディレクトリで一緒に変わるファイルの組（{len(rows)}組。回数 / 割合 / 修正の回数）")
    for count, confidence, left, right in rows[: args.top]:
        print(f"{count}\t{confidence:.2f}\tfix {fixes[left]}/{changes[left]}, {fixes[right]}/{changes[right]}\t{left}\t{right}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.stderr)
