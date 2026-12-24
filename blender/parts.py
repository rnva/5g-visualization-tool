"""Shared by insides.py and closeups.py: materials, shapes, lettering, and parts that the page can move by name.
A part that opens has the property 'place' (which place opens it, see site/places.js) and one of
'open' (how far it moves, in its own axes), 'turn' (a hinge, in radians) or 'grow' (it appears)."""
import bpy, math, os, random
from mathutils import Matrix, Vector
HERE=os.path.dirname(os.path.abspath(__file__)); BUILD=os.path.join(HERE,'..','tools','build')
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; Z0=-.9
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
MATS={ # name: colour, roughness, metal, emission
 'Case':('#24272C',.38,.3,0),'Metal':('#A9AEB4',.32,.85,0),'Board':('#1E3A3A',.55,.1,0),'Chip':('#2A2D33',.35,.2,0),'Shield':('#C4C8CB',.35,.7,0),'Cell':('#D9DAD7',.5,0,0),
 'White':('#F4F4F1',.4,0,0),'Pale':('#C9CCCB',.6,0,0),'Gold':('#D8AE5E',.3,.8,0),'Orange':('#F26A1B',.45,0,.5),'Violet':('#7B52DC',.4,0,.5),'Teal':('#14A89A',.4,0,.4),'Ink':('#1D2025',.5,0,0),
 'Park':('#9DB38B',.8,0,0),'Water':('#86AEC6',.3,0,0),
 'Wall':('#D3D5D3',.8,0,0),'Floor':('#EFEDE8',.8,0,0),'Fan':('#2B2E33',.5,.2,0),'Glass':('#CDBFF3',.08,0,0)}
M={}
for n,(c,ro,me,em) in MATS.items():
    m=bpy.data.materials.new('In'+n); m.use_nodes=True; I=m.node_tree.nodes['Principled BSDF'].inputs
    I['Base Color'].default_value=lin(c); I['Roughness'].default_value=ro; I['Metallic'].default_value=me
    if em: I['Emission Color'].default_value=lin(c); I['Emission Strength'].default_value=em
    if n=='Glass': I['Alpha'].default_value=.3
    M[n]=m
FONT=bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'),'fonts','Inter.woff2'))
COL=bpy.data.collections.new('Parts'); S.collection.children.link(COL)
groups=[]; G=None
def empty(name,parent=None,matrix=None,place=None,open=None):
    e=bpy.data.objects.new(name,None); COL.objects.link(e); e.parent=parent; e.empty_display_size=.3
    if matrix: e.matrix_local=matrix
    if place: e['place']=place
    if open: e['open']=[float(v) for v in open]
    return e
def group(name,parent=None,matrix=None,place=None,open=None):
    """Starts a part: what is built next belongs to it."""
    global G
    G=(empty(name,parent,matrix,place,open),[]); groups.append(G); return G[0]
def resume(e):
    """Goes on building a part that was started earlier."""
    global G
    G=next(g for g in groups if g[0] is e)
def add(me,m,mw=None):
    o=bpy.data.objects.new(me.name,me); COL.objects.link(o); me.materials.append(M[m]); o.parent=G[0]
    if mw: me.transform(mw)
    G[1].append(o); return o
def box(m,x,y,z,sx,sy,sz,bev=0,rot=None,seg=2):
    """Box centred on x, y, z."""
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,sx*.45,sy*.45,sz*.45),segments=seg,affect='EDGES')
    me=bpy.data.meshes.new(m); bm.to_mesh(me); bm.free()
    return add(me,m,Matrix.Translation((x,y,z))@(rot or Matrix()))
def cyl(m,p,q,r,n=16):
    import bmesh
    p,q=Vector(p),Vector(q); d=q-p; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r,depth=d.length)
    me=bpy.data.meshes.new(m); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth=len(f.vertices)==4
    return add(me,m,Matrix.Translation((p+q)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4())
def rounded(w,h,r,n=8):
    return [(cx+r*math.cos(a),cz+r*math.sin(a)) for cx,cz,s in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,1),(-w/2+r,-h/2+r,2),(w/2-r,-h/2+r,3)) for a in [(s+i/n)*math.pi/2 for i in range(n+1)]]
def slab(m,x,z,w,h,r,y0,y1,hole=0):
    """Rounded plate standing in the x-z plane between y0 (front) and y1. hole: wall thickness, for a frame."""
    a=rounded(w,h,r); n=len(a); V=[(x+p,y,z+q) for y in(y0,y1) for p,q in a]; F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    if hole:
        b=rounded(w-2*hole,h-2*hole,max(.02,r-hole)); k=2*n; V+=[(x+p,y,z+q) for y in(y0,y1) for p,q in b]
        for i in range(n): j=(i+1)%n; F+=[(k+j,k+i,k+n+i,k+n+j),(j,i,k+i,k+j),(n+i,n+j,k+n+j,k+n+i)]
    else: F+=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    me=bpy.data.meshes.new(m); me.from_pydata(V,[],F); me.update()
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    return add(me,m)
RAISED=[True]                          # raised letters; flat ones need far fewer triangles
def text(m,s,x,y,z,size,align='LEFT',rot=(math.pi/2,0,0)):
    cu=bpy.data.curves.new(s,'FONT'); cu.body=s; cu.font=FONT; cu.size=size; cu.align_x=align; cu.extrude=.008 if RAISED[0] else 0; cu.resolution_u=3; cu.offset=size*.008
    o=bpy.data.objects.new(s,cu); COL.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.materials.clear()
    from mathutils import Euler
    return add(me,m,Matrix.Translation((x,y,z))@Euler(rot).to_matrix().to_4x4())
def finish(name):
    """Joins each part into one mesh, exports raw-<name>.glb and saves <name>.blend."""
    tris=0
    for e,objs in groups:
        if not objs: continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=o.data.name=e.name+' mesh'
        o.data.calc_loop_triangles(); tris+=len(o.data.loop_triangles)
    COL.name=name.capitalize(); print(name.upper(),'TRIS',tris,flush=True)
    bpy.ops.export_scene.gltf(filepath=f'{BUILD}/raw-{name}.glb',export_format='GLB',export_animations=False,export_extras=True)
    FONT.pack(); bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/{name}.blend')
def preview(views,prefix):
    """Quick pictures with every part opened. views: name, target, direction to the camera, distance."""
    for e in COL.objects:
        if 'open' in e: e.matrix_local=e.matrix_local@Matrix.Translation(Vector(e['open']))
        if 'turn' in e: e.matrix_local=e.matrix_local@Matrix.Rotation(e['turn'],4,'Z')
    w=S.world=bpy.data.worlds.new('World'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.92,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
    sd=bpy.data.lights.new('Sun','SUN'); sd.energy=3.6; sd.angle=.05; so=bpy.data.objects.new('Sun',sd); S.collection.objects.link(so); so.rotation_euler=Vector((.72,.5,-.62)).to_track_quat('-Z','Y').to_euler()
    r=S.render; r.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=16; S.cycles.use_denoising=True; r.resolution_x,r.resolution_y=960,720; S.view_settings.view_transform='Khronos PBR Neutral'
    for n,t,dr,dist in views:
        cd=bpy.data.cameras.new(n); c=bpy.data.objects.new(n,cd); S.collection.objects.link(c); v=Vector(dr).normalized()*dist; c.location=Vector(t)+v; c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); cd.lens=45; cd.clip_end=500
        for e in COL.objects:                                           # one exhibit at a time
            top=e
            while top.parent: top=top.parent
            e.hide_render=top.name.startswith('Show ') and top.name!='Show '+n
        S.camera=c; r.filepath=f'{BUILD}/{prefix}_{n}.png'; bpy.ops.render.render(write_still=True)
