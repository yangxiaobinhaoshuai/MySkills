## 当前问题
GRPO policy loss 接近零时，如何判断训练还有没有信号？

## 证据
用户选 D，要求讲解。助教已演示 experiments/002-ratio/run.py，零 loss 时梯度可以非零。尚未独立验证。

## 下次行动
先接续 TASKS.md 中的 T002（暂停，未回答），再按精力进入 T003。

## 复习线索
在检查策略梯度时复用交叉熵的方向判断。将逐 token 的 loss 和每个回答共享的 advantage 放在同一张表中。
