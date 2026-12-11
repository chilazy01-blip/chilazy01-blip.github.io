"""Render original catalog GLBs with Blender 4.3 Cycles.

blender -b -t 6 -P render_models.py -- SOURCE_ROOT OUTPUT_DIR [ASSET_ID ...]
The default uses CPU. Set STUDIO_GPU=1 and CUDA_VISIBLE_DEVICES for OptiX.
"""
import json
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

root, destination, *requested = sys.argv[sys.argv.index('--') + 1:]
destination = Path(destination)
destination.mkdir(exist_ok=True, parents=True)
catalog = json.loads(Path(__file__).with_name('examples.json').read_text())
assets = {a['id']: c['id'] for c in catalog['categories'] for a in c['examples']}


def area(name, position, power, size, center):
    light = bpy.data.lights.new(name, 'AREA')
    light.energy = power
    light.shape = 'DISK'
    light.size = size
    obj = bpy.data.objects.new(name, light)
    bpy.context.collection.objects.link(obj)
    obj.location = center + Vector(position)
    obj.rotation_euler = (center - obj.location).to_track_quat('-Z', 'Y').to_euler()


def render(key):
    source, = Path(root).glob(f'family-asset-*/{assets[key]}/3d/{key}.glb')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    points = []
    for obj in bpy.context.scene.objects:
        if obj.type == 'MESH':
            coordinates = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
            obj.data.vertices.foreach_get('co', coordinates)
            transform = np.asarray(obj.matrix_world)
            points.append(coordinates.reshape(-1, 3) @ transform[:3, :3].T + transform[:3, 3])
    vertices = np.concatenate(points)
    lo = vertices.min(axis=0)
    hi = vertices.max(axis=0)
    scale = float(max(hi - lo))
    center = Vector((lo + hi) / 2)

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    if os.getenv('STUDIO_GPU'):
        devices = bpy.context.preferences.addons['cycles'].preferences
        devices.compute_device_type = 'OPTIX'
        devices.refresh_devices()
        for device in devices.devices:
            device.use = device.type == 'OPTIX'
        if not any(d.use for d in devices.devices):
            raise RuntimeError('No OptiX device')
        scene.cycles.device = 'GPU'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    world = bpy.data.worlds.new('Studio reflections')
    scene.world = world
    world.use_nodes = True
    env = world.node_tree.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(str(Path(bpy.utils.system_resource('DATAFILES')) / 'studiolights/world/studio.exr'))
    bg = world.node_tree.nodes.get('Background')
    world.node_tree.links.new(env.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.32

    bpy.ops.mesh.primitive_plane_add(size=180 * scale, location=(center.x, center.y, lo[2] - scale * 0.001))
    mat = bpy.data.materials.new('Neutral matte floor')
    mat.diffuse_color = (.22, .25, .27, 1)
    mat.roughness = .92
    bpy.context.object.data.materials.append(mat)
    for name, pos, power, radius in [
        ('Key', (-2.2, -3, 4.0), 360, 2.7),
        ('Fill', (3, -1, 2.0), 85, 3.0),
        ('Rim', (0.5, 2.8, 3.6), 380, 2.4),
    ]:
        area(name, Vector(pos) * scale, power * scale ** 2, radius * scale, center)

    # This cabinet's drawer faces point along +X in its source model.
    view = (1, -.42, .44) if key == 'prompt_storage-and-entry_723' else (.64, -1, .55)
    direction = Vector(view).normalized()
    rotation = (-direction).to_track_quat('-Z', 'Y')
    right, up = rotation @ Vector((1,0,0)), rotation @ Vector((0,1,0))
    projected = vertices @ np.array([right, up]).T
    low, high = projected.min(axis=0), projected.max(axis=0)
    mid = (high + low) / 2
    target = center + right * (mid[0] - center.dot(right)) + up * (mid[1] - center.dot(up))
    bpy.ops.object.camera_add(location=target + direction * scale * 5)
    camera = bpy.context.object
    camera.rotation_euler = rotation.to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = max(high[0]-low[0], (high[1]-low[1]) * 4/3) * 1.17
    camera.data.clip_end = 100 * scale
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = 1200, 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'WEBP'
    scene.render.image_settings.quality = 91
    scene.render.filepath = str(destination / f'{key}.webp')
    bpy.ops.render.render(write_still=True)


for asset_id in requested or assets:
    render(asset_id)
