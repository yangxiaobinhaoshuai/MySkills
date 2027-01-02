## 当前问题
T015 · 从 causal LM 的 logits 中取出实际生成 token 的条件 logp。

## 证据
已选自研 GRPO，先用 PyTorch + Transformers。T015 待实现。

## 下次行动
审查 T015 的 token 对齐和梯度，再接真实模型采样。

## 复习线索
在同一次测试里复查 T004 交叉熵与 T005 梯度路径。T009 放入损失单测。
