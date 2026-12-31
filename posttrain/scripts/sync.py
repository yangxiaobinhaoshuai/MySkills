"""Sync reviewed learning notes only, from either checkout or the skill symlink."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
BASE = "posttrain/learning/"
REMOTE = "refs/remotes/origin/main"
PENDING = "refs/posttrain/pending"
NOTES = re.compile(r"(?:PROFILE|CURRENT|TASKS|COACH)\.md|sessions/\d{4}-\d{2}(?:-\d{2})?\.md|papers/[\w.-]+\.md")


def git(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, text=True,
                            capture_output=True, timeout=40,
                            env={**os.environ, "GIT_TERMINAL_PROMPT": "0",
                                 "GIT_SSH_COMMAND": "ssh -o BatchMode=yes -o ConnectTimeout=10"})
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "git " + args[0] + " 失败")
    return result.stdout.strip()


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def check():
    require(Path(git("rev-parse", "--show-toplevel")).resolve() == ROOT, "仓库路径异常")
    require(git("branch", "--show-current") == "main", "当前不是 main")
    for flag in ([], ["--push"]):
        url = git("remote", "get-url", *flag, "--all", "origin")
        require(url in ("git@github.com:yangxiaobinhaoshuai/MySkills.git",
                        "https://github.com/yangxiaobinhaoshuai/MySkills.git",
                        "https://github.com/yangxiaobinhaoshuai/MySkills"), "origin 地址不符")
    for marker in ("MERGE_HEAD", "REBASE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD",
                   "rebase-merge", "rebase-apply", "sequencer"):
        require(not (ROOT / git("rev-parse", "--git-path", marker)).exists(), "Git 操作尚未完成")


def save(names):
    require(not git("diff", "--cached", "--name-only"), "已有暂存内容，未提交")
    paths = []
    for name in names:
        path = ROOT / BASE / name
        require(NOTES.fullmatch(name) and path.resolve() == path and path.is_file(),
                f"不在笔记范围内或路径异常 {name}")
        require(path.stat().st_size <= 256 * 1024, "笔记过大，请先检查")
        content = path.read_text(encoding="utf-8")
        require(not re.search(r"-----BEGIN [^\n]*PRIVATE KEY-----|(?:sk-|ghp_|github_pat_)[\w-]{16,}|"
                              r"(?i:password|api[_-]?key|access[_-]?token)\s*[:=]\s*\S+|"
                              r"/(?:Users|home)/[^/\s]+/|[\w.+-]+@[\w.-]+\.\w+", content),
                f"{name} 可能含敏感内容，请先脱敏")
        paths.append(BASE + name)
    git("add", "--", *paths)
    if git("diff", "--cached", "--name-only", "--", *paths):
        git("commit", "--only", "-m", "Update posttrain learning notes", "--", *paths)
        git("update-ref", PENDING, "HEAD")
        print("已本地提交", git("rev-parse", "--short", "HEAD"), flush=True)


def sync():
    git("fetch", "--no-tags", "origin", "refs/heads/main:" + REMOTE)
    head = git("rev-parse", "HEAD")
    upstream = git("rev-parse", REMOTE)
    ahead, behind = map(int, git("rev-list", "--left-right", "--count", head + "..." + upstream).split())
    if behind:
        require(not ahead, "两端都有提交，保留双方记录，需核对合并")
        require(not git("diff", "--cached", "--name-only"), "已有暂存内容，暂缓快进")
        require(not git("status", "--porcelain", "--", BASE, ":(exclude)" + BASE + "experiments/**"),
                "有未提交的学习笔记，暂缓快进")
        git("merge", "--ff-only", "--no-autostash", "--no-overwrite-ignore", upstream)
    if ahead:
        require(git("for-each-ref", "--format=%(objectname)", PENDING) == head,
                "存在非自动同步提交，未推送")
        for commit in git("rev-list", upstream + ".." + head).splitlines():
            require(git("show", "-s", "--format=%s", commit) == "Update posttrain learning notes"
                    and len(git("show", "-s", "--format=%P", commit).split()) == 1,
                    "存在其他提交，未推送")
            files = git("diff", "--no-renames", "--name-only", "-z", commit + "^", commit)
            require(files and all(p.startswith(BASE) and NOTES.fullmatch(p[len(BASE):])
                                  for p in files.rstrip("\0").split("\0")), "提交中含非笔记文件")
        git("push", "--no-follow-tags", "origin", head + ":refs/heads/main")
        require(git("ls-remote", "origin", "refs/heads/main").split()[0] == head,
                "远端提交待核对")
        git("update-ref", "-d", PENDING, head)
    print("已核对 origin/main", git("rev-parse", "--short", "HEAD"))
    if git("status", "--porcelain", "--", BASE):
        print("仍有本地未提交的学习文件，请检查，未自动纳入")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["start", "save"])
    parser.add_argument("notes", nargs="*")
    args = parser.parse_args()
    try:
        check()
        if args.action == "save":
            require(args.notes, "需要本次已检查的笔记路径")
            save(args.notes)
        sync()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        sys.exit(f"同步未确认，请保留本地进度。{error}")
