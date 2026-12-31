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

## 接续学习

[任务清单](posttrain/learning/TASKS.md)记录未完成的练习和复测条件。[当前进度](posttrain/learning/CURRENT.md)指向下一题。用 `$posttrain 继续` 接续，或用 `$posttrain 考我` 做一次变式练习。

换设备时在仓库根目录执行 `git pull --ff-only`。首次安装请使用上面的软链接，避免复制出独立的记录副本。结束时可说“保存进度并同步到 GitHub”。本地记录不会自动推送。

本仓库公开，posttrain/learning/ 包含个人学习资料、作答摘要、论文笔记和小实验。虚拟环境留在 ~/posttrain-lab/。请勿提交密钥、私密材料、模型和原始日志。其他使用者请指定自己的学习目录。

### posttrain 跨设备学习

已安装旧版的另一台电脑需要先在干净的 MySkills 仓库执行一次 `git pull --ff-only`，确认 Skill 软链接指向该仓库，并能用 Git 访问 origin/main。之后每次实际调用 `$posttrain` 开始时检查远端，写入后由助手审核并提交脱敏笔记。公开范围包括学习进度、教法观察、按日摘要和论文笔记。实验目录需单独确认。可说“本次离线”跳过同步。没有后台同步，切换电脑前留意远端确认。分叉时先核对两端记录。

`python3 posttrain/scripts/review.py` 可只读查看复测候选。复测依据独立作答、实验和迁移证据，按学习日计算。详见 [教学规则](posttrain/references/adapt.md)。
