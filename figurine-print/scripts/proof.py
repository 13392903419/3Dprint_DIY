"""Check a single, triangulated, mm, Y-up print ZIP and render the reimport in a fresh scene."""
import sys,bpy,zipfile,numpy as np,re,math,tempfile,argparse,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

parser=argparse.ArgumentParser()
parser.add_argument('zip',type=Path)
parser.add_argument('directory',type=Path)
parser.add_argument('--height',type=float,required=True)
parser.add_argument('--wall',type=float,default=1.0)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
def require(test,message):
    if not test:raise ValueError(message)
require(bpy.app.background and not bpy.data.filepath,'Run in background factory startup only')
require(args.wall>0 and args.height>0,'Check height and wall limit')
src=args.zip.resolve()
name=src.stem
require(re.fullmatch('[a-zA-Z][a-zA-Z0-9_]*',name),'Use simple ASCII basename')
out=args.directory.resolve()/name
out.mkdir(parents=True,exist_ok=False)
report={'archive':str(src),'bytes':src.stat().st_size}
def parse(lines,d,typ=float):
    data=np.fromstring(' '.join(lines),dtype=typ,sep=' ')
    require(len(data)==len(lines)*d and np.isfinite(data).all() and len(data)>0,'Malformed coordinates/indices')
    return data.reshape(-1,d)
def values(text,key):
    return [s[len(key)+1:].strip() for s in text.splitlines() if s.startswith(key+' ')]
require(src.stat().st_size<100000000,'Oversize archive')
with zipfile.ZipFile(src) as z:
    files={name+'.'+ext for ext in ['obj','mtl','png']}
    require(len(z.namelist())==3 and set(z.namelist())==files,'Expected exactly OBJ, MTL, PNG at root')
    require(max(f.file_size for f in z.infolist())<100000000 and z.testzip() is None,'ZIP size or CRC')
    raw=z.read(name+'.obj').decode()
    mtl=z.read(name+'.mtl').decode()
    png=z.read(name+'.png')
require(png[:8]==b'\x89PNG\r\n\x1a\n' and png[24:26]==b'\x08\x02','Require 8-bit RGB PNG')
require(values(raw,'mtllib')==[name+'.mtl'] and values(mtl,'map_Kd')==[name+'.png'],'Bad texture chain')
require(len(values(raw,'o'))==1 and values(raw,'usemtl')==values(mtl,'newmtl')==[name],'Require one object and one material')
require(all(not s.strip() or s.strip().split()[0] in {'newmtl','Ka','Kd','Ks','Ns','d','illum','map_Kd','#','Ni'} or s.strip().startswith('#') for s in mtl.splitlines()),'Extra material directives')
P=parse(values(raw,'v'),3)
UV=parse(values(raw,'vt'),2)
N=parse(values(raw,'vn'),3)
tri=parse([f.replace('/',' ') for f in values(raw,'f')],9,np.int32).reshape(-1,3,3)-1
require((tri>=0).all() and (tri.max((0,1))<[len(P),len(UV),len(N)]).all(),'Bad OBJ indices')
require(np.allclose(np.linalg.norm(N,axis=1),1,atol=.01),'Normals are not unit vectors')
require(UV.min()>=-1e-6 and UV.max()<=1.000001,'UV coordinates outside image')
T=UV[tri[:,:,1]]
areas=np.linalg.det(T[:,1:]-T[:,:1])
report['zero_uv']=int((abs(areas)<1e-15).sum())
F=tri[:,:,0].copy()
require(len(F)<1000000,'Simplify mesh')
Q=P[F]
cross=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0])
length=np.linalg.norm(cross,axis=1)
require(length.min()>1.e-12,'Degenerate face')
D=cross/length[:,None]
require(np.sum(Q[:,0]*cross)>0,'Inverted volume')
dim=np.ptp(P,axis=0)
report.update(width_depth_height_mm=dim[[0,2,1]].tolist(),triangles=len(F))
require(abs(dim[1]-args.height)<.01,'Incorrect height')
def keys(a,b):return a.astype(np.int64)*len(P)+b
i=F.ravel()
j=F[:,[1,2,0]].ravel()
edges=np.sort(keys(i,j))
require((np.diff(edges)>0).all() and np.array_equal(edges,np.sort(keys(j,i))),'Open edge or inconsistent orientation')
require(len(np.unique(i))==len(P),'Unused vertices')
# Walk edge-connected faces, also check vertex fans on the imported mesh below.
across=np.argsort(keys(i,j))[np.searchsorted(edges,keys(j,i))].reshape(-1,3)//3
seen=set([0])
todo=[0]
while todo:
    for v in across[todo.pop()]:
        if v not in seen:
            todo.append(v)
            seen.add(v)
require(len(seen)==len(F),'More than one shell')
tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
report['intersections']=sum(1 for i,j in tree.overlap(tree) if i<j and not set(F[i]).intersection(F[j]))
vn=np.zeros_like(P)
for col in F.T:np.add.at(vn,col,cross)
vn/=np.maximum(1e-15,np.linalg.norm(vn,axis=1,keepdims=True))
thin=[]
eps=.002
for pos,dirs in [(P,vn),(Q.mean(1),D)]:
    for point,d in zip(pos,dirs):
        hit,n,idx,r=tree.ray_cast(Vector(point-eps*d),-Vector(d),args.wall)
        if r is not None and Vector(d).dot(n)<-.55 and r+eps<args.wall:
            thin.append((float(r+eps),point.tolist()))
report.update(limit_mm=args.wall,thin_samples=len(thin),thin_examples_xyz_obj=sorted(thin)[:12])
print(json.dumps(report),flush=True)
(out/'audit.json').write_text(json.dumps(report,indent=2))
# Write the three validated files by basename, never extract arbitrary paths.
with tempfile.TemporaryDirectory() as temp:
    folder=Path(temp)
    for ext,data in [('obj',raw.encode()),('mtl',mtl.encode()),('png',png)]:
        (folder/(name+'.'+ext)).write_bytes(data)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    bpy.ops.wm.obj_import(filepath=str(folder/(name+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
    ob=bpy.context.object
    require(len(scene.objects)==1 and len(ob.data.polygons)==len(F) and ob.data.uv_layers.active and len(ob.data.materials)==1,'Reimport count changed')
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    require(all(v.is_manifold for v in bm.verts),'Nonmanifold vertex fan')
    bm.free()
    nodes=ob.active_material.node_tree.nodes
    textures=[n for n in nodes if n.type=='TEX_IMAGE']
    require(len(textures)==1 and textures[0].outputs['Color'].is_linked,'Missing texture')
    image=textures[0].image
    report['pixels']=list(image.size)
    require(min(image.size)>0,'Image did not load')
    scene.render.engine='CYCLES'
    scene.cycles.samples=5
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.render.resolution_x=scene.render.resolution_y=768
    scene.render.image_settings.file_format='PNG'
    scene.world=bpy.data.worlds.new('Proof')
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.79,.81,.90,1)
    bg.inputs['Strength'].default_value=.84
    scene.view_settings.view_transform='Standard'
    h=float(max(dim))
    bpy.context.view_layer.update()
    center=ob.matrix_world @ (sum((Vector(pt) for pt in ob.bound_box),Vector())/8)
    bpy.ops.object.camera_add()
    cam=scene.camera=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=h*1.15
    cam.data.clip_end=h*10
    bpy.ops.object.light_add(type='SUN')
    key=bpy.context.object
    key.data.energy=1.28
    key.data.angle=math.radians(24)
    for label,angle in [('front',0),('side',-math.pi/2),('back',math.pi)]:
        key.rotation_euler=Vector((.45*math.cos(angle)-math.sin(angle),math.cos(angle)+.45*math.sin(angle),-.93)).to_track_quat('-Z','Y').to_euler()
        cam.location=center+Vector((math.sin(angle),-math.cos(angle),0))*h*3
        cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/(label+'.png'))
        bpy.ops.render.render(write_still=True)
report['status']='REVIEW' if report['thin_samples'] or report['intersections'] or report['zero_uv'] else 'CHECKS_PASSED'
(out/'audit.json').write_text(json.dumps(report,indent=2))
print(name, report['status'],out,flush=True)
if report['status']=='REVIEW':raise RuntimeError('Review the audit and previews before delivery')
