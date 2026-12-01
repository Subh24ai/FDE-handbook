import time, torch, numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from peft import LoraConfig, get_peft_model
from data import LABELS, TRAIN, TEST
torch.manual_seed(0)
labels = list(LABELS); name = "distilbert-base-multilingual-cased"
dev = "mps" if torch.backends.mps.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(name)
def batch(rows):
    enc = tok([q for q, _ in rows], padding=True, truncation=True, max_length=64, return_tensors="pt")
    return {k: v.to(dev) for k, v in enc.items()}, torch.tensor([labels.index(l) for _, l in rows]).to(dev)
def evaluate(model):
    model.eval(); X, y = batch(TEST)
    with torch.no_grad():
        t = time.time(); pred = model(**X).logits.argmax(-1); dt = time.time() - t
    return (pred == y).float().mean().item(), dt / len(TEST) * 1000
def train(model, epochs, lr):
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
    X, y = batch(TRAIN); t = time.time()
    for ep in range(epochs):
        model.train(); loss = torch.nn.functional.cross_entropy(model(**X).logits, y)
        opt.zero_grad(); loss.backward(); opt.step()
    return time.time() - t, loss.item()
for mode in ["lora", "full"]:
    torch.manual_seed(0)
    base = AutoModelForSequenceClassification.from_pretrained(name, num_labels=len(labels))
    if mode == "lora":
        cfg = LoraConfig(r=8, lora_alpha=16, lora_dropout=0.1, target_modules=["q_lin", "v_lin"], task_type="SEQ_CLS")
        model = get_peft_model(base, cfg)
    else:
        model = base
    model.to(dev)
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad); total = sum(p.numel() for p in model.parameters())
    acc0, _ = evaluate(model)
    secs, loss = train(model, epochs=40 if mode == "lora" else 20, lr=2e-3 if mode == "lora" else 5e-5)
    acc, ms = evaluate(model)
    print(f"{mode:5s} trainable={trainable:,} of {total:,} ({trainable/total:.2%})  before={acc0:.2f}  after={acc:.2f}  "
          f"train={secs:.1f}s  final_loss={loss:.3f}  infer={ms:.1f} ms/query on {dev}")
