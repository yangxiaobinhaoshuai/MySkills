# MySkills

Personal Codex skills for terminal configuration and related workflows.

## Skills

- `posttrain` 提供中文后训练实践课、论文阅读和实验指导。

- `obsidian-sensitive-vault`: manages a personal Obsidian vault as a search-first sensitive-records system with Inbox-first capture and shallow structure.
- `wezterm-config`: edits WezTerm configuration in `~/.wezterm.lua`.
- `ghostty-config`: edits Ghostty configuration files and looks up options from the official Ghostty docs.
- `rime-config`: edits Rime input method `.custom.yaml` patch files (鼠鬚管 / 小狼毫 / iBus-Rime / fcitx5-Rime); bundles the official Rime wiki as references.

## Usage

Copy a skill directory into your Codex skills directory:

```sh
cp -R ghostty-config ~/.codex/skills/
```

Then invoke it by name, for example:

```text
Use $ghostty-config to make Ghostty transparent.
```

## 在另一台电脑上使用 posttrain

在仓库根目录运行以下命令（macOS 或 Linux）。软链接让本地 Skill 随仓库更新。若入口已存在，请先检查原有安装。

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
test -e "$skills/posttrain" || ln -s "$PWD/posttrain" "$skills/posttrain"
```

在新会话中输入 `$posttrain 今天有十分钟`。仅运行微型实验时需要 PyTorch，可复用现有环境，或用 Python 3.12 和 uv 创建环境。

```sh
mkdir -p ~/posttrain-lab
uv venv --python 3.12 ~/posttrain-lab/.venv
uv pip install --python ~/posttrain-lab/.venv/bin/python torch
~/posttrain-lab/.venv/bin/python posttrain/scripts/lab.py zero
```

个人学习记录和实验数据保存在各台电脑的 `~/posttrain-lab/`，不随本仓库同步。
