#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
回声边境 · 觉醒态立绘批量生成
路线：现有立绘 → ComfyUI 输入目录 → Qwen-Image 2.1 参考图重绘 → 归档
前置：qwen_edit_plus_wf.py / comfy_bridge.py（在 bridge 目录），ComfyUI 运行中
用法：python batch_echo_awakened.py [--characters mara seven ...] [--steps 25]
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path
from PIL import Image

BRIDGE = Path("C:/Users/zhouy/WorkBuddy/2026-10-30-21-48-21/comfyui-bridge")
COMFY_INPUT = Path("D:/download/ComfyUI_windows_portable_nvidia/ComfyUI_windows_portable/ComfyUI/input")
SRC_DIR = Path("C:/Users/zhouy/WorkBuddy/2026-12-06-22-48-28/.analysis/echo-frontier/imgs")
OUT_DIR = Path("C:/Users/zhouy/WorkBuddy/2026-12-06-22-48-28/美术样张/回声边境觉醒态")
ALL_CHARS = ["mara", "seven", "daisy", "doc", "hollis", "kane", "reverend", "rosa"]

PROMPT = (
    "Keep the EXACT same character from the reference image: identical facial features, "
    "same hairstyle and hair color, same face shape, same scars or marks, same costume, "
    "same pose and same background composition. Transform ONLY the character's state "
    "into AWAKENED: eyes glowing with intense cyan-teal supernatural light, bright "
    "digital glitch scan lines and RGB distortion fragments streak across the face, hair "
    "and shoulders, faint holographic displacement around the eyes, cool cyan rim lighting "
    "blended with the original scene lighting, heavier chiaroscuro, more menacing "
    "otherworldly expression, same dark realistic cinematic painting style with subtle "
    "glitch art, subtle film grain, vertical portrait"
)
NEGATIVE = (
    "different person, changed face, changed hairstyle, modern clothing, cartoon, anime, "
    "low quality, blurry, deformed hands, extra fingers"
)


def run(cmd, cwd):
    print("  $ " + " ".join(str(x) for x in cmd), flush=True)
    r = subprocess.run([str(x) for x in cmd], cwd=str(cwd), capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:], file=sys.stderr)
        print(r.stderr[-2000:], file=sys.stderr)
        raise RuntimeError(f"命令失败: {cmd[0]}")
    return r.stdout


def prepare_ref(char):
    src = SRC_DIR / f"{char}.webp"
    if not src.exists():
        raise FileNotFoundError(src)
    im = Image.open(src).convert("RGB")
    ref = COMFY_INPUT / f"echo_{char}_ref.png"
    im.save(ref)
    return ref.name, im.size


def generate(char, ref_name, steps, seed):
    wf_name = f"echo_{char}_awakened_wf.json"
    prefix = f"echo_{char}_awakened"
    run([
        sys.executable, "qwen_edit_plus_wf.py",
        "--ref", ref_name,
        "--prompt", PROMPT,
        "--negative", NEGATIVE,
        "--w", 768, "--h", 1152,
        "--steps", steps, "--cfg", 1.0, "--seed", seed,
        "--prefix", prefix, "--out", wf_name,
    ], BRIDGE)
    before = {p.name for p in (BRIDGE / "outputs").glob("*.png")}
    run([
        sys.executable, "comfy_bridge.py", "run",
        "--workflow", wf_name, "--out", "outputs",
    ], BRIDGE)
    after = {p.name for p in (BRIDGE / "outputs").glob("*.png")}
    fresh = sorted(after - before)
    if not fresh:
        raise RuntimeError(f"{char}: 未找到新输出文件")
    return BRIDGE / "outputs" / fresh[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--characters", nargs="+", default=ALL_CHARS)
    ap.add_argument("--steps", type=int, default=25)
    ap.add_argument("--seed", type=int, default=4401)
    args = ap.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for i, char in enumerate(args.characters):
        print(f"\n=== [{i+1}/{len(args.characters)}] {char} 觉醒态 ===", flush=True)
        t0 = time.time()
        ref_name, size = prepare_ref(char)
        print(f"  参考图: {ref_name} {size[0]}x{size[1]}", flush=True)
        src_png = generate(char, ref_name, args.steps, args.seed + i)
        dst = OUT_DIR / f"{char}_觉醒态.png"
        Image.open(src_png).convert("RGB").save(dst)
        print(f"  完成: {dst} ({time.time()-t0:.0f}s)", flush=True)

    print("\n全部完成，输出目录: " + str(OUT_DIR), flush=True)


if __name__ == "__main__":
    main()
