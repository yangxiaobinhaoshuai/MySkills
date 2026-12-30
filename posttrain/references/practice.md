# 从排查训练现象开始

用 ~/posttrain-lab/.venv/bin/python 运行 Skill 目录下 scripts/lab.py，传 zero、ce 或 mask。默认命令如下。

```sh
~/posttrain-lab/.venv/bin/python "${CODEX_HOME:-$HOME/.codex}/skills/posttrain/scripts/lab.py" zero
```

三个实验使用 CPU 和合成数据。若环境缺失，先找已有 torch 解释器，或在 ~/posttrain-lab/ 建隔离环境并安装 torch（仅需 PyTorch 和标准库）。无法运行时明确标为手算推演。允许用户自己动手时先复制到实验目录，保持原版可比较。

## zero · 看到策略损失为零，要停训练吗？

- 只比较第一组的两行。两个动作代表两种单 token 回答，四次采样共用一对 logits。奖励不同，组内 advantage 均值为零。当前策略与旧策略数值相同，ratio 都是 1。先问“这两行参数更新会一样吗？答一样或不同即可”。
- 固定旧策略时，正负 advantage 对应不同动作，均值抵消不代表梯度抵消。错误地让分母跟着同一张图求导时，分子分母导数抵消。再看全对和全错组，检查另一种零梯度原因。
- 这是单次更新起点的简化 surrogate，不含 KL、裁剪和长度差异。多轮更新要保存采样时旧策略的值，每步重新 detach 当前值会改变目标。实际排查依次核对有效组比例、ratio、策略项梯度和参数变化，区分日志平均值与总损失。
- 迁移到 [DeepSeekMath v2 第 4.1.1–4.1.2 节](https://arxiv.org/html/2402.03300v2#S4.SS1)。找出旧策略与参考策略分别出现在哪一项。请用户选一行指出合成实验省略了什么。

## ce · 标签是 B，为什么 D 也更新？

- 让学习者猜最小概率的错误 token 的 logit 更新方向。打印梯度后用普通 SGD 减去梯度，切换标签检查 loss。区分直接优化 logits 和更新共享模型参数。
- 迁移到生成任务，检查交叉熵预测目标的移位和哪些 token 进入分母。用同一个前缀对照 teacher forcing 与 rollout。

## mask · 忽略一个标签能冻结上下文吗？

- 用极简累加代替 attention，第一项预测忽略，第二项能读取前缀。只切断第二项通往前缀的路径。让用户解释为何相同的 loss 对应不同的前缀梯度。
- 这是标量上下文的示意。迁移到 Transformer 时检查 K/V 路径、共享 embedding、参数是否冻结。区分 attention mask、loss mask 和 detach。

## 扩展练习

优先从当前 repo 的一处真实决策设计练习，例如 token 与 sequence 平均、截断、验证器误判。先做最小输入和预期断言，再读实现。用户能解释一个变体后就回到项目，无需按顺序刷完实验。
