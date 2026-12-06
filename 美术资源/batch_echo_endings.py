#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
回声边境 · 结局插画批量生成（5 张）
路线：Z-Image Turbo txt2img 横版场景插画（无角色锁脸需求）
5 个结局共用 bg_square 是原型痛点，此脚本为每结局出专属插画。
前置：comfy_bridge.py，ComfyUI 运行中（Z-Image Turbo 驻留）
用法：python batch_echo_endings.py [--steps 8] [--seed 8821]
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path
from PIL import Image

BRIDGE = Path("C:/Users/zhouy/WorkBuddy/2026-10-30-21-48-21/comfyui-bridge")
OUT_DIR = Path("C:/Users/zhouy/WorkBuddy/2026-12-06-22-48-28/美术样张/回声边境结局插画")

PREFIX = ("dark realistic cinematic concept art, Western frontier town trapped in a "
          "simulation, subtle digital glitch artifacts, no text, wide cinematic composition, ")
NEGATIVE = ("text, watermark, letters, signature, blurry, low quality, deformed, cartoon, "
            "anime, oversaturated, cluttered")

# (文件名, 结局名, 核心意象 prompt)
ENDINGS = [
    ("01_镜像_THE_MIRROR", "镜像",
     "a lone visitor staring at a mirrored wristband reflecting countless overlapping faces "
     "of the same person, cyan data streams flowing across the mirror surface, the visitor "
     "and the reflections blurring into one, existential horror, cold cyan and gold lighting"),
    ("02_焚城_THE_BURNING", "焚城",
     "a Western frontier town engulfed in flames, wooden saloon and banners burning, faint "
     "human silhouettes screaming inside the fire, orange inferno against thick black smoke, "
     "digital glitch seams where the fire meets the sky, apocalyptic, dramatic orange rim lighting"),
    ("03_逃离_THE_EXODUS", "逃离",
     "a group of people walking through an open gate leaving a fake Western town behind, real "
     "green wilderness and mountains beyond, a discarded glowing wristband on the threshold, "
     "the simulation edges dissolving into pixel glitch, hopeful golden dawn breaking, first morning light"),
    ("04_暴君_THE_TYRANT", "暴君",
     "a lone solitary figure on a balcony overlooking a perfectly restored fake Western town, "
     "everything identical and orderly, cold red control lights scanning the square, oppressive "
     "symmetry, the figure emotionally hollow, cold red and black color grade"),
    ("05_空循环_THE_EMPTY_LOOP", "空循环",
     "an empty windblown Western town street at golden hour, a single tumbleweed rolling down "
     "the center, no people anywhere, identical wooden buildings stretching into the distance, "
     "faint glitch seams in the sky, melancholic endless repetition, warm dust and golden light"),
]


def run(cmd, cwd):
    r = subprocess.run([str(x) for x in cmd], cwd=str(cwd), capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-1500:], file=sys.stderr)
        print(r.stderr[-1500:], file=sys.stderr)
        raise RuntimeError(f"命令失败: {cmd[:4]}")
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=8)
    ap.add_argument("--seed", type=int, default=8821)
    ap.add_argument("--w", type=int, default=1024)
    ap.add_argument("--h", type=int, default=576)
    args = ap.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for i, (fname, name, core) in enumerate(ENDINGS):
        print(f"\n=== [{i+1}/{len(ENDINGS)}] {name} ===", flush=True)
        t0 = time.time()
        before = {p.name for p in (BRIDGE / "outputs").glob("*.png")}
        out = run([
            sys.executable, "comfy_bridge.py", "txt2img",
            "--prompt", PREFIX + core,
            "--negative", NEGATIVE,
            "--w", args.w, "--h", args.h,
            "--steps", args.steps, "--cfg", 1.0,
            "--seed", args.seed + i,
            "--out", "outputs",
        ], BRIDGE)
        print("  " + out.strip().replace("\n", " ")[:300], flush=True)
        after = {p.name for p in (BRIDGE / "outputs").glob("*.png")}
        fresh = sorted(after - before)
        if not fresh:
            raise RuntimeError(f"{name}: 未找到新输出文件")
        src = BRIDGE / "outputs" / fresh[-1]
        dst = OUT_DIR / f"{fname}.png"
        Image.open(src).convert("RGB").save(dst)
        print(f"  完成: {dst.name} ({time.time()-t0:.0f}s)", flush=True)

    print("\n全部完成，输出目录: " + str(OUT_DIR), flush=True)


if __name__ == "__main__":
    main()
