#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《财富轮回》Ø24m 轮盘竞技场 —— Blender 5.3 程序化建模。

用法：
  blender -b -P arena_builder.py -- --out "C:/Users/zhouy/WorkBuddy/2026-12-06-22-48-28/美术资源/roulette_arena.fbx"

设计依据：
  - 原文档第八部分：轮盘直径 24m，红绿语义固定，2~4 个对角安全角
  - README 第三节：FateBankerBoss.safeZoneCenters 支持多个中心点
  - BossBreakWindow：coreMarker 发光核心需独立物体
  - 导出 Unity：FBX + 应用变换 + 单位 m
"""
import bpy, sys, math, argparse
from mathutils import Vector

# ---------- 参数 ----------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="C:/Users/zhouy/WorkBuddy/2026-12-06-22-48-28/美术资源/roulette_arena.fbx")
a = ap.parse_args(argv)

R = 12.0  # 轮盘半径 12m → Ø24m

# ---------- 清空场景 ----------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    for b in list(datablocks):
        if b.users == 0:
            datablocks.remove(b)


def mat(name, color, emission=0.0, metallic=0.0, roughness=0.6):
    """创建标准/自发光材质。emission>0 时设为自发光（安全区/核心用）。
    兼容 Blender 5.x：节点按类型查找，不依赖默认英文名。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def finish(obj, name, material=None, parent=None):
    obj.name = name
    obj.data.name = name + "_mesh"
    if material:
        obj.data.materials.append(material)
    if parent:
        obj.parent = parent
    return obj


# ---------- 材质 ----------
M_FLOOR   = mat("Arena_DarkFloor", (0.045, 0.05, 0.07), roughness=0.85)
M_RIM     = mat("Arena_GoldRim",   (0.72, 0.52, 0.12), metallic=0.85, roughness=0.28)
M_FELT    = mat("Arena_GreenFelt", (0.03, 0.22, 0.12), roughness=0.95)
M_WOOD    = mat("Arena_DarkWood",  (0.14, 0.09, 0.06), roughness=0.7)
M_SAFE    = mat("SafeZone_Green",  (0.12, 1.0, 0.35), emission=4.0)   # 绿圈：自发光
M_CORE    = mat("BreakCore_Red",   (1.0, 0.18, 0.12), emission=6.0)   # 破绽核心：独立物体
M_RED     = mat("Roulette_Red",    (0.62, 0.08, 0.06), roughness=0.5)
M_BLACK   = mat("Roulette_Black",  (0.02, 0.02, 0.025), roughness=0.5)
M_PILLAR  = mat("Arena_Pillar",    (0.10, 0.10, 0.13), metallic=0.4, roughness=0.5)

# ---------- 根物体（Unity 中作为 Arena 父节点） ----------
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
root = bpy.context.object
root.name = "RouletteArena_Root"

# ---------- 1. 场地底座 ----------
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R + 4, depth=0.4, location=(0, 0, -0.25))
finish(bpy.context.object, "Arena_Base", M_FLOOR, root)

# ---------- 2. 中央轮盘（Ø24m） ----------
# 盘体（呢面）
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R, depth=0.5, location=(0, 0, 0.05))
finish(bpy.context.object, "Roulette_Felt", M_FELT, root)

# 金色外圈（环形）
bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.28, major_segments=96,
                                 minor_segments=12, location=(0, 0, 0.32))
finish(bpy.context.object, "Roulette_GoldRim", M_RIM, root)

# 红黑交替格（36 格，对应轮盘数字位）——数字在 Unity 侧用 TextMeshPro 贴，避免 AI 扭曲
N = 36
for i in range(N):
    ang = 2 * math.pi * i / N
    rr = R * 0.80
    x, y = rr * math.cos(ang), rr * math.sin(ang)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.32))
    cell = bpy.context.object
    cell.dimensions = (R * 0.13, R * 0.055, 0.04)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    cell.rotation_euler.z = -ang
    finish(cell, "Roulette_Cell_%02d" % i, M_RED if i % 2 == 0 else M_BLACK, root)

# 中央转轴
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.9, depth=0.7, location=(0, 0, 0.55))
finish(bpy.context.object, "Roulette_Hub", M_RIM, root)
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.9, radius2=0.15, depth=0.8, location=(0, 0, 1.15))
finish(bpy.context.object, "Roulette_HubCap", M_RIM, root)

# ---------- 3. 破绽核心（独立物体，挂 BossBreakWindow.coreMarker） ----------
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.45, location=(0, 0, 1.8))
finish(bpy.context.object, "BreakCore", M_CORE, root)

# ---------- 4. 安全区绿圈 ×4（对角，脚本可控显隐） ----------
safe_positions = [
    (R * 0.62,  R * 0.62),
    (-R * 0.62, R * 0.62),
    (R * 0.62, -R * 0.62),
    (-R * 0.62, -R * 0.62),
]
for i, (x, y) in enumerate(safe_positions, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.6, minor_radius=0.12, major_segments=48,
                                     minor_segments=8, location=(x, y, 0.36))
    finish(bpy.context.object, "SafeZone_%d" % i, M_SAFE, root)
    # 每个安全区中心放一个空 Transform，供 safeZoneCenters 拖拽
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(x, y, 0))
    bpy.context.object.name = "SafeZoneCenter_%d" % i
    bpy.context.object.parent = root

# ---------- 5. 环形看台 + 立柱 ----------
bpy.ops.mesh.primitive_torus_add(major_radius=R + 3.2, minor_radius=0.9, major_segments=96,
                                 minor_segments=12, location=(0, 0, 0.6))
finish(bpy.context.object, "Arena_Stand", M_WOOD, root)

for i in range(8):
    ang = 2 * math.pi * i / 8 + math.pi / 8
    x, y = (R + 3.2) * math.cos(ang), (R + 3.2) * math.sin(ang)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.42, depth=5.0, location=(x, y, 2.8))
    finish(bpy.context.object, "Arena_Pillar_%d" % (i + 1), M_PILLAR, root)

# ---------- 统计 ----------
tris = sum(len(polygons.vertices) - 2 for o in bpy.data.objects if o.type == "MESH"
           for polygons in o.data.polygons)
print("[ARENA] meshes=%d tris≈%d safezones=4 core=1" %
      (sum(1 for o in bpy.data.objects if o.type == "MESH"), tris))

# ---------- 导出 FBX（Unity 单位 m，应用变换） ----------
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = root
bpy.ops.export_scene.fbx(
    filepath=a.out,
    use_selection=True,
    apply_unit_scale=True,
    apply_scale_options="FBX_SCALE_ALL",
    bake_space_transform=False,
    axis_forward="-Z",
    axis_up="Y",
    object_types={"MESH", "EMPTY"},
    add_leaf_bones=False,
)
print("[ARENA] exported ->", a.out)
