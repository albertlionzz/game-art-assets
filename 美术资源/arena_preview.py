import bpy, sys, math
# 复用建模脚本的场景构建（去掉导出部分）——直接 exec 主脚本但阻止导出
src = open("arena_builder.py", encoding="utf-8").read()
src = src.replace('bpy.ops.export_scene.fbx(', 'if False: bpy.ops.export_scene.fbx(')
exec(compile(src, "arena_builder.py", "exec"))
# 打光
bpy.ops.object.light_add(type='AREA', location=(10, -10, 18))
bpy.context.object.data.energy = 3000
bpy.context.object.data.size = 20
bpy.ops.object.light_add(type='AREA', location=(-12, 8, 12))
bpy.context.object.data.energy = 1500
bpy.context.object.data.size = 15
# 相机
bpy.ops.object.camera_add(location=(22, -26, 20))
cam = bpy.context.object
direction = Vector((0, 0, 0)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 38
bpy.context.scene.camera = cam
bpy.context.scene.render.engine = 'CYCLES'
bpy.context.scene.cycles.samples = 24
bpy.context.scene.render.resolution_x = 900
bpy.context.scene.render.resolution_y = 650
bpy.context.scene.render.filepath = "C:/Users/zhouy/WorkBuddy/2026-12-06-22-48-28/美术资源/roulette_arena_preview.png"
bpy.ops.render.render(write_still=True)
print("PREVIEW OK")
