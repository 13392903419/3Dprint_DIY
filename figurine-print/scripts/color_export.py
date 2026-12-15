"""Generate a candidate, then use proof.py on the ZIP. Run inside disposable background Blender."""
import argparse, bpy, sys, re, zipfile, math
from mathutils import Vector
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('name')
p.add_argument('directory',type=Path)
p.add_argument('--height',type=float,required=True,help='finished height, mm')
p.add_argument('--collection',default='FIGURE')
p.add_argument('--shell',help='pre-reinforced, aligned mesh object instead of automatic voxel union')
p.add_argument('--resolution',type=int,choices=[1024,2048,4096,8192],default=4096)
p.add_argument('--voxel',type=float,help='mm per voxel at finished scale, default 1/400 of height')
p.add_argument('--cage',type=float,help='projection cage offset, mm')
p.add_argument('--faces',type=int,default=160000)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if not bpy.app.background or not bpy.data.filepath:raise RuntimeError('Open a source blend in background mode')
name=a.name
if not re.fullmatch('[A-Za-z][A-Za-z0-9_]*',name):raise ValueError('Use an ASCII letter then letters, digits or _')
if not math.isfinite(a.height) or a.height<=0:raise ValueError('Supply positive height in mm')
folder=a.directory.expanduser().resolve()
folder.mkdir(exist_ok=True,parents=True)
stage=folder/name
archive=folder/(name+'.zip')
if archive.exists() or stage.exists():raise FileExistsError('Use a fresh version or output directory')
stage.mkdir()
scene=bpy.context.scene
collection=bpy.data.collections[a.collection]
shell=bpy.data.objects[a.shell] if a.shell else None
view=bpy.context.view_layer
view.update()
graph=bpy.context.evaluated_depsgraph_get()
original=list(scene.objects)
def clone(ob):
    ev=ob.evaluated_get(graph)
    data=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=graph)
    cp=bpy.data.objects.new('PrintCopy',data)
    scene.collection.objects.link(cp)
    cp.matrix_world=ev.matrix_world.copy()
    for slot,old in zip(cp.material_slots,ev.material_slots):slot.material=old.material
    return cp

sources=[]
for ob in list(collection.all_objects):
    if ob==shell or ob.hide_render:continue
    if ob.instance_type=='COLLECTION':raise ValueError('Realize collection instances before printing')
    if ob.type not in {'MESH','CURVE','SURFACE','FONT'}:continue
    if ob.name not in view.objects or ob.hide_viewport:raise ValueError('Inspect hidden source: '+ob.name)
    copy=clone(ob)
    if not len(copy.data.polygons):raise ValueError('Missing faces: '+ob.name)
    if not copy.material_slots or any(not m.material for m in copy.material_slots):
        raise ValueError('Assign all base colors: '+ob.name)
    sources.append(copy)
if not sources:raise ValueError('No printable geometry')
target=clone(shell) if shell else None
for ob in original:ob.hide_render=True
view.update()
def active(ob,others=()):
    bpy.ops.object.select_all(action='DESELECT')
    for o in [ob,*others]:o.select_set(True)
    view.objects.active=ob
def bounds(obs):
    pts=[o.matrix_world@Vector(c) for o in obs for c in o.bound_box]
    return Vector(map(min,zip(*pts))), Vector(map(max,zip(*pts)))
lo,hi=bounds(sources)
scale=(hi.z-lo.z)/a.height
step=(a.voxel if a.voxel is not None else a.height/400)*scale
if scale<=0 or step<=0 or not math.isfinite(step) or max(hi-lo)/step>1300:raise ValueError('Check model size and voxel step')
if target is None:
    duplicates=[]
    for ob in sources:
        cp=ob.copy()
        cp.data=ob.data.copy()
        cp.data.materials.clear()
        scene.collection.objects.link(cp)
        duplicates.append(cp)
    target=duplicates[0]
    active(target,duplicates[1:])
    if len(duplicates)>1:bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    target.data.remesh_voxel_size=step
    target.data.use_remesh_preserve_volume=True
    print('Remesh: step in mm',step/scale,flush=True)
    bpy.ops.object.voxel_remesh()
    if len(target.data.polygons)*2>a.faces:
        mod=target.modifiers.new('Print reduction','DECIMATE')
        mod.ratio=a.faces/(len(target.data.polygons)*2)
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
else:
    active(target)
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
if not len(target.data.polygons):raise ValueError('Empty shell')
target.data.materials.clear()
while target.data.uv_layers:target.data.uv_layers.remove(target.data.uv_layers[0])
target.data.uv_layers.new(name='PrintUV')
target.name='PrintTarget'
bpy.ops.object.shade_smooth()
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(65),island_margin=.0035,correct_aspect=False)
bpy.ops.object.mode_set(mode='OBJECT')
# Rewire only in this disposable process. Preserve the linked base color including image/attribute inputs.
materials={slot.material for o in sources for slot in o.material_slots}
for m in materials:
    if not m.node_tree:raise ValueError('Need a node material: '+m.name)
    tree=m.node_tree
    output=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    node=output.inputs['Surface'].links[0].from_node
    if node.type!='BSDF_PRINCIPLED':raise ValueError('Convert to Principled BSDF: '+m.name)
    base=node.inputs['Base Color']
    emit=tree.nodes.new('ShaderNodeEmission')
    if base.is_linked:tree.links.new(base.links[0].from_socket,emit.inputs['Color'])
    else:emit.inputs['Color'].default_value=base.default_value
    tree.links.new(emit.outputs[0],output.inputs['Surface'])
mat=bpy.data.materials.new('PrintAlbedo')
target.data.materials.append(mat)
img=bpy.data.images.new(name,width=a.resolution,height=a.resolution,alpha=False)
img.colorspace_settings.name='sRGB'
tree=mat.node_tree
tex=tree.nodes.new('ShaderNodeTexImage')
tex.image=img
tree.nodes.active=tex
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=1
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
active(target,sources)
offset=a.cage*scale if a.cage is not None else 2.5*step
if offset<=0:raise ValueError('Expect positive cage offset')
print('Baking albedo',len(sources),'source objects',flush=True)
result=bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,use_clear=True,
    cage_extrusion=offset,max_ray_distance=offset*2.5,margin=max(2,a.resolution//512),margin_type='EXTEND')
if 'FINISHED' not in result:raise RuntimeError('Bake failed')
img.filepath_raw=str(stage/(name+'.png'))
img.file_format='PNG'
img.save()
active(target)
view.update()
lo,hi=bounds([target])
target.location-=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
view.update()
obj=stage/(name+'.obj')
bpy.ops.wm.obj_export(filepath=str(obj),export_selected_objects=True,global_scale=a.height/(hi.z-lo.z),
    forward_axis='NEGATIVE_Z',up_axis='Y',export_uv=True,export_normals=True,export_colors=False,
    export_triangulated_mesh=True,export_materials=False)
text=obj.read_text()
if '\nusemtl ' in text or '\nf ' not in text:raise ValueError('Inspect OBJ output')
text=re.sub(r'^o .*$',f'o {name}',text,flags=re.M)
text=text.replace('\nf ',f'\nusemtl {name}\nf ',1)
obj.write_text(f'mtllib {name}.mtl\n'+text)
(stage/(name+'.mtl')).write_text(f'newmtl {name}\nKa 0 0 0\nKd 1 1 1\nKs 0 0 0\nd 1\nillum 1\nmap_Kd {name}.png\n')
files=[stage/(name+'.'+ext) for ext in ['obj','mtl','png']]
if any(x.stat().st_size>=100000000 for x in files):raise ValueError('Reduce polygon count or texture size')
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
    for f in files:z.write(f,f.name)
print('CANDIDATE',archive,'Run proof.py before delivery')
