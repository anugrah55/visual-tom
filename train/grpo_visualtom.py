"""GRPO a small VLM on VisualToM-Gym: image-only visual false-belief / true-belief questions, exact reward.

Each training prompt is one VisualToM-Gym episode (train split: seeds 1_000+, the four training templates, belief and
mirroring drawn 50/50 per episode). The prompt is the paper's condition-A question with the multi-panel image; the
reward is the environment's own reward (vtom.core.VisualToMCore.step: 1.0 for the correct committed answer, 0.0
otherwise, hedges such as "left or right" score 0).

    accelerate launch train/grpo_visualtom.py --model Qwen/Qwen2.5-VL-3B-Instruct --max-steps 300 \
        --push-to anugrah55/visualtom-qwen2.5-vl-3b-grpo
"""
from __future__ import annotations

import argparse
import base64
import io
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "env"))
from vtom.core import VisualToMCore, sample_spec  # noqa: E402

TRAIN_SEED_BASE = 1_000


def build_dataset(n: int, seed_base: int = TRAIN_SEED_BASE):
    from datasets import Dataset

    core = VisualToMCore(); rows = []
    for i in range(n):
        seed = seed_base + i
        o = core.reset(seed=seed, split="train")
        img = Image.open(io.BytesIO(base64.b64decode(o["images"][0]))).convert("RGB")
        rows.append({
            "prompt": [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": o["text"]}]}],
            "image": img, "seed": seed, "template": o["info"]["template"], "belief": o["info"]["belief"],
            "mirror": o["info"]["mirror"],
        })
    return Dataset.from_list(rows)


_core = None


def env_reward(completions, seed, **kwargs):
    """The environment's reward for each completion: rebuild the episode from its seed and grade the answer."""
    global _core
    _core = _core or VisualToMCore()
    out = []
    for c, s in zip(completions, seed):
        text = c[0]["content"] if isinstance(c, list) else str(c)
        _core.reset(seed=int(s), split="train")
        out.append(float(_core.step(text)["reward"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-VL-3B-Instruct")
    ap.add_argument("--n-prompts", type=int, default=2_600, help="300 steps x 8 prompts per step = 2,400 used")
    ap.add_argument("--max-steps", type=int, default=300)
    ap.add_argument("--num-generations", type=int, default=8)
    ap.add_argument("--batch", type=int, default=16, help="per-device completions per micro-batch")
    ap.add_argument("--grad-accum", type=int, default=4)
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--max-completion-length", type=int, default=48)
    ap.add_argument("--lora-r", type=int, default=64, help="0 = full fine-tune")
    ap.add_argument("--beta", type=float, default=0.0)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--output-dir", default="outputs/grpo-visualtom")
    ap.add_argument("--push-to", default=None)
    ap.add_argument("--save-steps", type=int, default=50)
    ap.add_argument("--vllm-gpu-mem", type=float, default=0.3)
    ap.add_argument("--vllm-max-len", type=int, default=4096, help="prompt (~400 tokens incl. image) + answer")
    a = ap.parse_args()

    from trl import GRPOConfig, GRPOTrainer

    ds = build_dataset(a.n_prompts)
    cfg = GRPOConfig(
        output_dir=a.output_dir, use_vllm=True, vllm_mode="colocate", vllm_gpu_memory_utilization=a.vllm_gpu_mem,
        vllm_max_model_length=a.vllm_max_len,
        max_completion_length=a.max_completion_length, num_generations=a.num_generations,
        per_device_train_batch_size=a.batch, gradient_accumulation_steps=a.grad_accum, learning_rate=a.lr,
        lr_scheduler_type="constant", max_steps=a.max_steps, bf16=True, gradient_checkpointing=True,
        logging_steps=1, log_completions=True, save_steps=a.save_steps, report_to=[],
        push_to_hub=bool(a.push_to), hub_model_id=a.push_to, hub_strategy="every_save", hub_private_repo=True,
        temperature=a.temperature, beta=a.beta,
    )
    peft_config = None
    if a.lora_r > 0:
        from peft import LoraConfig

        peft_config = LoraConfig(r=a.lora_r, lora_alpha=2 * a.lora_r, lora_dropout=0.0,
                                 target_modules="all-linear", task_type="CAUSAL_LM")
    trainer = GRPOTrainer(model=a.model, reward_funcs=env_reward, train_dataset=ds, args=cfg, peft_config=peft_config)
    trainer.train()
    trainer.save_model(a.output_dir)
    if a.push_to:
        trainer.push_to_hub()


if __name__ == "__main__":
    main()
