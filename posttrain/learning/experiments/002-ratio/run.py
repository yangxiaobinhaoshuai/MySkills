import torch

# 两个单 token 回答 A、B，四次固定采样为 A A B B。
for cut in (True, False):
    logits = torch.zeros(2, requires_grad=True)
    logp = logits.log_softmax(0)[[0, 0, 1, 1]]
    old = logp.detach() if cut else logp
    ratio = (logp - old).exp()
    loss = -(ratio * torch.tensor([1., 1., -1., -1.])).mean()
    loss.backward()
    with torch.no_grad():
        logits -= 0.1 * logits.grad
    print(cut, loss.item(), logits.grad.tolist(), logits.softmax(0).tolist())
