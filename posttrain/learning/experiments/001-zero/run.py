"""CPU-only diagnostic examples. No model weights or training data needed."""
import argparse
import torch
import torch.nn.functional as F


def zero():
    # Each action is a one-token answer. No KL, clipping or repeated updates.
    actions = torch.tensor([0, 1, 1, 1])
    for rewards in ([1., 0., 0., 0.], [1.] * 4, [0.] * 4):
        r = torch.tensor(rewards)
        adv = (r - r.mean()) / r.std(unbiased=False).clamp_min(1e-8)
        print("rewards", rewards, "advantage", adv.tolist())
        for frozen in (True, False):
            logits = torch.zeros(2, requires_grad=True)
            logp = logits.log_softmax(0)[actions]
            old = logp.detach() if frozen else logp
            loss = -((logp - old).exp() * adv).mean()
            loss.backward()
            print("fixed old" if frozen else "shared graph",
                  f"loss={loss.item():.7f}", "grad", logits.grad.tolist())
            expected = torch.zeros(2)
            if frozen and r[0] != r[1]:
                expected = torch.tensor([-1., 1.]) * (3 ** .5 / 4)
            torch.testing.assert_close(logits.grad, expected)
            assert abs(loss.item()) < 1e-6


def ce():
    p = torch.tensor([.70, .20, .09, .01])
    for target in (1, 0):
        logits = p.log().requires_grad_()
        loss = F.cross_entropy(logits[None], torch.tensor([target]))
        loss.backward()
        print("target", "AB"[target], "loss", loss.item(), "grad", logits.grad.tolist())
        expected = p.clone()
        expected[target] -= 1
        torch.testing.assert_close(logits.grad, expected)


def mask():
    # Tiny causal model: cumulative context, no tied output embedding.
    for cut in (False, True):
        prompt = torch.tensor(0.4, requires_grad=True)
        answer = torch.tensor(0.2, requires_grad=True)
        context = prompt.detach() if cut else prompt
        scores = torch.stack([prompt, context + answer])
        logits = torch.stack([scores, -scores], dim=1)
        # Only the second next-token prediction is supervised.
        loss = F.cross_entropy(logits, torch.tensor([-100, 1]))
        loss.backward()
        print("detach context", cut, "loss", loss.item(), "prompt grad", prompt.grad.item())
        assert (prompt.grad.item() == 0) == cut


if __name__ == "__main__":
    labs = {"zero": zero, "ce": ce, "mask": mask}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", choices=labs)
    labs[parser.parse_args().lab]()
