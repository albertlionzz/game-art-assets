# game-art-assets

游戏美术资源归档 · 财富轮回（Unity）× 回声边境（HTML/CSS/JS）

本地工具链：**ComfyUI（2D）+ Blender（3D）**，RTX 5060 Ti 8G。

## 目录结构

- `双项目优化与美术资源评估.html` — 两项目优化点与美术缺口评估报告
- `美术资源生产手册_ComfyUI+Blender.html` — 逐资产 prompt、建模规格、批处理脚本说明
- `美术样张/` — 实测产出
  - `庄家Boss_*.png` — 财富轮回 Boss 富豪 / 穷鬼（纯 txt2img 与同脸重绘对照）
  - `回声边境觉醒态/` — 8 角色觉醒态立绘（Qwen 参考图重绘）
  - `回声边境结局插画/` — 5 个结局专属横版插画（Z-Image Turbo）
- `美术资源/` — 可复用脚本与 3D 资产
  - `arena_builder.py` / `roulette_arena.fbx` — Ø24m 轮盘竞技场建模脚本与导出模型
  - `arena_preview.py` / `roulette_arena_preview.png` — 预览渲染
  - `batch_echo_awakened.py` — 觉醒态立绘批量生成
  - `batch_echo_endings.py` — 结局插画批量生成

## 关键实测结论

- 同 seed 换 prompt **无法锁脸**，需参考图重绘（img2img）或角色 LoRA。
- 参考图重绘保持五官稳定，但构图会漂移（半身→胸像特写）。
- Blender 5.x 材质节点默认名非 `Principled BSDF`，须按节点类型查找。
- Z-Image 对画面内文字控制不住，招牌会出现乱码，需后期覆盖。
