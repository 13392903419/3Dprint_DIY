"""Launch in a NEW interactive Blender process with --factory-startup, never in a user's scene."""
import bpy, sys, argparse, runpy, traceback, math, time
from pathlib import Path
from mathutils import Vector, Euler

p = argparse.ArgumentParser()
p.add_argument('recipe', type=Path)
p.add_argument('output', type=Path)
p.add_argument('--seconds', type=float, default=2.8)
a = p.parse_args(sys.argv[sys.argv.index('--')+1:])
out = a.output.expanduser().resolve()
if bpy.app.background or bpy.data.filepath or bpy.data.is_dirty or not bpy.context.window:
    raise RuntimeError('Start a fresh GUI process with --factory-startup and no input .blend')
if out.suffix.lower() != '.blend' or out.exists():
    raise FileExistsError('Provide a new .blend path')
out.parent.mkdir(exist_ok=True,parents=True)
log = out.with_suffix('.progress.txt')
if log.exists():
    raise FileExistsError('Choose a new version, existing progress log: '+str(log))
window = bpy.context.window
scene = bpy.context.scene
for ob in list(scene.objects):
    bpy.data.objects.remove(ob,do_unlink=True)
target = bpy.data.collections.new('FIGURE')
scene.collection.children.link(target)
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.001
scene.unit_settings.length_unit='MILLIMETERS'
started=time.monotonic()

def report(text):
    line=f'{time.monotonic()-started:6.1f}s | {text}'
    print(line,flush=True)
    with log.open('a',encoding='utf8') as stream:
        stream.write(line+'\n')
    for area in window.screen.areas:
        if area.type=='VIEW_3D':
            area.header_text_set(text)
            area.tag_redraw()

def frame(yaw):
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    pts=[]
    for ob in target.all_objects:
        if ob.type in {'MESH','CURVE','SURFACE','FONT'} and not ob.hide_viewport:
            ev=ob.evaluated_get(dg)
            pts.extend(ev.matrix_world @ Vector(pt) for pt in ev.bound_box)
    if not pts:
        raise ValueError('Each stage must build real geometry in FIGURE')
    lo=Vector(map(min,zip(*pts))); hi=Vector(map(max,zip(*pts)))
    for area in window.screen.areas:
        if area.type!='VIEW_3D': continue
        v=area.spaces.active
        v.overlay.show_overlays=False
        v.shading.type='SOLID'
        v.shading.color_type='MATERIAL'
        v.shading.light='STUDIO'
        v.clip_start=.01
        v.clip_end=max(1000.,(hi-lo).length*10)
        r=v.region_3d
        r.view_perspective='ORTHO'
        r.view_location=(hi+lo)/2
        r.view_distance=max(hi-lo)*.99*max(1.,area.width/area.height)
        r.view_rotation=Euler((math.radians(87),0,math.radians(yaw)),'XYZ').to_quaternion()
        area.tag_redraw()

def steps():
    code=runpy.run_path(str(a.recipe.resolve()))
    count=0
    for item in code['build'](scene,target):
        count+=1
        label,yaw=(item,0) if isinstance(item,str) else item
        frame(yaw)
        report(f'{count:02d}   {label}   ·   {len(target.all_objects)} objects')
        yield
    if not count: raise RuntimeError('No stages yielded')
    for label,yaw in [('正面检查',0),('侧面检查',-90),('背面检查',180)]:
        frame(yaw)
        report(label)
        yield
    frame(0)
    if out.exists(): raise FileExistsError(out)
    for area in window.screen.areas:
        if area.type=='VIEW_3D':area.header_text_set(None)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True):
        raise RuntimeError('Could not save '+str(out))
    report('SAVED   '+str(out))
    yield
    for area in window.screen.areas:
        if area.type=='VIEW_3D':area.header_text_set(None)

iterator=steps()
def tick():
    try:
        if window.scene!=scene: raise RuntimeError('Scene changed during build')
        next(iterator)
        return max(1.0,a.seconds)
    except StopIteration:
        return None
    except Exception:
        err=traceback.format_exc()
        with log.open('a',encoding='utf8') as f: f.write(err)
        print(err,flush=True)
        report('STOPPED   '+err.strip().splitlines()[-1])
        return None
report('准备建模   '+out.stem)
bpy.app.timers.register(tick,first_interval=1.2)
