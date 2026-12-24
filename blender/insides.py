"""Builds the parts that open when you zoom in: the phone, the antenna panel, the DU, the CU and the server halls.
Everything is modelled closed. A part that moves is an empty with two properties: 'place' (which place opens it, see
site/places.js) and 'open' (how far it moves, in its own axes). The page and city.py both read them.
usage: python insides.py [preview]   preview renders each part, opened"""
import bpy, math, os, random, sys
from mathutils import Matrix, Vector
random.seed(7)
HERE=os.path.dirname(os.path.abspath(__file__)); BUILD=os.path.join(HERE,'..','tools','build')
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; Z0=-.9
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
MATS={ # name: colour, roughness, metal, emission
 'Case':('#24272C',.38,.3,0),'Metal':('#A9AEB4',.32,.85,0),'Board':('#1E3A3A',.55,.1,0),'Chip':('#2A2D33',.35,.2,0),'Shield':('#C4C8CB',.35,.7,0),'Cell':('#D9DAD7',.5,0,0),
 'White':('#F4F4F1',.4,0,0),'Pale':('#C9CCCB',.6,0,0),'Gold':('#D8AE5E',.3,.8,0),'Orange':('#F26A1B',.45,0,.5),'Violet':('#7B52DC',.4,0,.5),'Teal':('#14A89A',.4,0,.4),'Ink':('#1D2025',.5,0,0),
 'Wall':('#D3D5D3',.8,0,0),'Floor':('#EFEDE8',.8,0,0),'Fan':('#2B2E33',.5,.2,0),'Glass':('#CDBFF3',.08,0,0)}
M={}
for n,(c,ro,me,em) in MATS.items():
    m=bpy.data.materials.new('In'+n); m.use_nodes=True; I=m.node_tree.nodes['Principled BSDF'].inputs
    I['Base Color'].default_value=lin(c); I['Roughness'].default_value=ro; I['Metallic'].default_value=me
    if em: I['Emission Color'].default_value=lin(c); I['Emission Strength'].default_value=em
    if n=='Glass': I['Alpha'].default_value=.3
    M[n]=m
FONT=bpy.data.fonts.load(os.path.join(bpy.utils.system_resource('DATAFILES'),'fonts','Inter.woff2'))
COL=bpy.data.collections.new('Insides'); S.collection.children.link(COL)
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
def text(m,s,x,y,z,size,align='LEFT',rot=(math.pi/2,0,0)):
    cu=bpy.data.curves.new(s,'FONT'); cu.body=s; cu.font=FONT; cu.size=size; cu.align_x=align; cu.extrude=.008; cu.resolution_u=3; cu.offset=size*.008
    o=bpy.data.objects.new(s,cu); COL.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.materials.clear()
    from mathutils import Euler
    return add(me,m,Matrix.Translation((x,y,z))@Euler(rot).to_matrix().to_4x4())
# ---------------------------------------------------------------- phone. x right, y back, z up, seen from the front
AT=(-93.5,-17,Z0+7.6)
turn=Matrix.Translation(AT)@Matrix.Rotation(-.42,4,'Z'); phone=empty('Phone',None,turn@Matrix.Rotation(-.2,4,'X'))
W_,H_=6.68,13.48
group('Phone body',phone)
slab('Metal',0,0,W_,H_,.95,-.27,.27,.2); slab('Case',0,0,W_-.06,H_-.06,.92,.2,.36); slab('Metal',0,0,W_-.4,H_-.4,.76,.1,.2)
slab('Board',0,3.95,5.9,4.7,.35,-.02,.1); slab('Board',0,-5.55,5.9,1.55,.35,-.02,.1)                # main board at the top, small board at the foot
slab('Cell',0,-1.55,5.5,6.1,.3,-.14,.1); slab('White',0,-1.55,4.6,5.2,.2,-.16,-.13); text('Ink','Battery',-.1,-.17,-1.65,.34,'CENTER')
for x in(-1.1,.9): slab('Chip',x,-1.55,.42,6.7,.1,-.185,-.16); 
for x in(-1.1,.9):
    for z in(1.75,-4.9): slab('Gold',x,z,.62,.26,.06,-.21,-.1)
for x,z in((-1.75,5.25),(-1.75,3.7),(-.2,5.25)): cyl('Case',(x,-.2,z),(x,.1,z),.62,28); cyl('Metal',(x,-.23,z),(x,-.18,z),.5,28); cyl('Ink',(x,-.25,z),(x,-.2,z),.34,24)
slab('Chip',-.05,2.75,1.5,1.35,.1,-.16,-.02); text('White','Processor',-.05,-.17,2.68,.2,'CENTER')
for x,z,w,h in((1.7,2.55,.9,.55),(-1.75,2.35,1.0,.6),(2.35,3.2,.45,.4),(.75,3.95,.6,.5)): slab('Shield',x,z,w,h,.06,-.13,-.02)
for i in range(70):
    x,z=random.uniform(-2.75,2.75),random.uniform(1.75,6.15)
    if abs(x+.05)<.95 and abs(z-2.75)<.85 or x>.45 and z>3.7 or any(math.hypot(x-a,z-b)<.72 for a,b in((-1.75,5.25),(-1.75,3.7),(-.2,5.25))): continue
    slab(random.choice(('Gold','Pale','Chip')),x,z,random.choice((.09,.14)),random.choice((.07,.12)),.01,-.07,-.02)
slab('Metal',0,-6.55,.95,.18,.08,-.16,.1); slab('Chip',-1.9,-5.55,1.3,.7,.12,-.12,-.02); slab('Shield',1.8,-5.55,1.1,.7,.08,-.12,-.02)
for i in range(6): cyl('Ink',(1.45+i*.14,-.13,-5.55),(1.45+i*.14,-.11,-5.55),.04,8)
group('Phone modem',phone,Matrix.Translation((1.75,-.02,4.95)),'phone',(0,-1.0,0))
slab('Chip',0,0,2.05,1.9,.12,-.18,0); slab('Orange',0,0,1.8,1.65,.08,-.2,-.17); slab('Chip',0,0,1.68,1.53,.06,-.215,-.18); text('White','5G modem',0,-.225,-.05,.3,'CENTER')
for i in range(9):
    for q in(-1,1): slab('Gold',-.84+i*.21,q*.99,.09,.1,.01,-.08,0); slab('Gold',q*1.07,-.76+i*.19,.1,.08,.01,-.08,0)
group('Phone SIM',phone,Matrix.Translation((-2.65,-.1,2.2)),'phone',(-2.0,0,0))
slab('Metal',-.62,0,.14,1.75,.05,-.12,.12); slab('Metal',0,0,1.25,1.55,.1,-.05,.06,.1); slab('White',0,0,1.05,1.32,.1,-.07,.05)
slab('Gold',0,.05,.72,.72,.1,-.085,-.06); slab('White',0,.05,.03,.72,.01,-.09,-.06)
for z in(-.13,.23): slab('White',0,z,.72,.03,.01,-.09,-.06)
slab('Violet',0,.05,.26,.26,.05,-.1,-.06)
group('Phone antennas',phone,None,'phone',(0,0,0))
for x,z,w,h in((0,H_/2,2.3,.16),(0,-H_/2,2.3,.16),(-W_/2,4.9,.16,1.8),(W_/2,4.9,.16,1.8),(-W_/2,-4.9,.16,1.8),(W_/2,-4.9,.16,1.8)): slab('Orange',x,z,w,h,.07,-.23,.23)
for q in(-1,1):                                                        # millimetre-wave modules inside the two sides
    slab('Chip',q*2.98,-.2,.2,1.5,.04,-.24,.08)
    for i in range(4): slab('Orange',q*2.98,.33-i*.35,.13,.2,.02,-.255,-.23)
group('Phone screen',phone,None,'phone',(-8.7,-1.3,0))
slab('Case',0,0,W_-.14,H_-.14,.9,-.38,-.27); slab('Ink',0,0,W_-.42,H_-.42,.76,-.39,-.37)
slab('White',0,5.75,1.3,.2,.1,-.4,-.38); slab('Orange',0,2.75,5.6,3.2,.25,-.4,-.38)
me=bpy.data.meshes.new('Play'); me.from_pydata([(-.55,-.41,2.05),(.75,-.41,2.75),(-.55,-.41,3.45)],[],[(0,1,2)]); add(me,'White')
slab('White',0,.62,5.6,.32,.1,-.4,-.38); slab('Pale',-.75,-.12,4.1,.24,.1,-.4,-.38); slab('Pale',-.45,-.68,4.7,.24,.1,-.4,-.38)
for x in(-1.48,1.48): slab('Pale',x,-3.1,2.64,3.4,.25,-.4,-.38)
# the five protocol layers, standing upright beside the phone
stack=group('Phone layers',None,turn@Matrix.Translation((8.6,-1.4,0)),'phone')
stack['grow']=1
for i,(n,job) in enumerate((('SDAP','labels it'),('PDCP','seals and numbers it'),('RLC','cuts it to size'),('MAC','gives it a slot'),('PHY','turns it into radio'))):
    z=5.2-i*2.5
    box('Glass',0,0,z,4.5,3.2,.12,.03)
    for y in(-1.6,1.6): box('Metal',0,y,z,4.7,.12,.2,.03)
    for x in(-2.3,2.3): box('Metal',x,0,z,.12,3.2,.2,.03)
    box('Chip',0,-1.76,z-.02,4.7,.12,.92,.05); text('White',n,-2.15,-1.83,z+.02,.42); text('Pale',job,-2.15,-1.83,z-.33,.25)
    box('Orange' if n=='PHY' else 'Violet',0,-1.83,z+.44,4.6,.03,.05)
for x in(-2.3,2.3):
    for y in(-1.6,1.6): cyl('Metal',(x,y,5.2),(x,y,-7.4),.05,10)
# ---------------------------------------------------------------- antenna panel on the main mast, facing the street
BZ=Z0+.16+9.4; MX=-59.5; panel=empty('Panel',None,Matrix.Translation((MX,7.2-.86,BZ+10-1.55)))
group('Panel heat sink',panel); box('Pale',0,.14,0,.92,.08,2.9,.02)
for i in range(15): box('Pale',-.42+i*.06,.26,0,.018,.2,2.7)
group('Panel radio',panel,None,'base',(0,-1.0,0)); box('Board',0,.05,0,.84,.03,2.76,.01)
for i in range(4):
    for j in range(8): box('Shield' if (i+j)%2 else 'Chip',-.3+i*.2,.02,-1.2+j*.34,.15,.04,.25,.01)
box('Violet',0,.015,1.31,.7,.03,.05)
group('Panel filters',panel,None,'base',(0,-1.8,0)); box('Pale',0,0,0,.84,.05,2.76,.01)
for i in range(4):
    for j in range(8): cyl('Metal',(-.3+i*.2,-.03,-1.18+j*.34),(-.3+i*.2,-.05,-1.18+j*.34),.055,10)
group('Panel elements',panel,None,'base',(0,-2.7,0)); box('White',0,-.05,0,.86,.02,2.8,.01)
for i in range(4):
    for j in range(8):                                                 # crossed pairs: two elements each, 64 in all
        x,z=-.31+i*.207,-1.2+j*.343; cyl('Metal',(x,-.05,z),(x,-.1,z),.02,6)
        for q in(-1,1): box('Orange',x,-.105,z,.17,.012,.035,0,Matrix.Rotation(q*math.pi/4,4,'Y'))
group('Panel cover',panel,None,'base',(1.5,-3.1,0)); slab('White',0,0,.94,2.96,.12,-.18,-.12); slab('White',0,0,.94,2.96,.12,-.13,.1,.03)
# ---------------------------------------------------------------- distributed unit, in a cabinet on the roof
du=empty('DU',None,Matrix.Translation((MX-2.7,5.3,BZ)))
group('DU cabinet',du); h=2.5
box('White',0,.62,h/2+.1,1.8,.06,h,.02); box('White',-.87,0,h/2+.1,.06,1.25,h,.02); box('White',.87,0,h/2+.1,.06,1.25,h,.02); box('White',0,0,h+.12,1.9,1.36,.09,.03); box('Pale',0,0,.07,1.9,1.36,.14,.03)
for x in(-.78,.78): box('Metal',x,-.5,h/2+.1,.05,.05,h-.1)
door=group('DU door',du,Matrix.Translation((.87,-.62,0))); door['place']='base'; door['turn']=2.0
box('White',-.87,-.03,h/2+.1,1.72,.05,h,.02)
for i in range(6): box('Pale',-.87,-.06,.5+i*.12,1.2,.02,.04)
text('Ink','DU',-1.6,-.062,2.15,.32)
for k,(n,job,m) in enumerate((('RLC','cut and resend','Violet'),('MAC','the scheduler','Violet'),('PHY','bits to symbols','Orange'))):
    group('DU '+n,du,Matrix.Translation((0,-.02,2.05-k*.72)),'base',(0,-.42-.16*k,0))
    box('Chip',0,0,0,1.5,1.05,.5,.02); box('Case',0,-.54,0,1.62,.04,.54,.02); text('White',n,-.72,-.565,.03,.2); text('Pale',job,-.72,-.565,-.16,.115); box(m,0,-.565,.235,1.5,.015,.03)
    for i in range(6): box(m if i%2==k%2 else 'Pale',.12+i*.1,-.565,-.02,.06,.015,.16)
    for i in range(7): box('Pale',-.6+i*.2,.0,.26,.12,.8,.02)
# ---------------------------------------------------------------- central unit, in a regional building near the edge of the city
cu=group('CU',None,Matrix.Translation((-45.25,5.9,Z0+.16)))
box('Floor',0,0,.06,5.2,4.9,.12); box('Wall',0,2.35,1.6,5.2,.2,3.2); 
for x in(-2.5,2.5): box('Wall',x,0,1.0,.2,4.9,2.0)
box('Wall',-1.62,-2.35,.36,1.5,.2,.6); box('Wall',1.62,-2.35,.36,1.5,.2,.6)
for x,m,n,job in((-1.15,'Violet','CU-CP','connections'),(1.15,'Orange','CU-UP','packets')):
    box('Case',x,.55,1.5,1.4,1.2,2.8,.04)
    for k in range(7): box('Chip',x,-.06,.75+k*.3,1.22,.05,.24,.02); box(m,x+.38,-.09,.75+k*.3,.3,.02,.05); box('Pale',x-.3,-.09,.75+k*.3,.4,.02,.03)
    box('Ink',x,-.1,3.2,1.5,.1,.72,.02); text('White',n,x,-.16,3.2,.34,'CENTER'); text('Pale',job,x,-.16,2.94,.2,'CENTER')
    cyl(m,(x,-.5,.16),(x,-6.2,.16),.07,10); cyl(m,(x,-6.2,.16),(x,-6.2,-1.1),.07,10)
cyl('Violet',(-.45,.55,2.3),(.45,.55,2.3),.06,10); text('Ink','E1',0,.45,2.42,.3,'CENTER')
# ---------------------------------------------------------------- server halls: racks, and roofs that slide back
for place,x,y,w,d,h in(('edge',44,-12,10,8,3.4),('regional',57,7,16,12,4.4),('national',77,28,26,18,5.4)):
    top=Z0+.5+h
    group('Racks '+place,None,Matrix.Translation((x,y,Z0+.5)))
    rows=int((d-1.5)/2.4); n=int((w-2)/1.0)
    for r in range(rows):
        yy=-(rows-1)*1.2+r*2.4
        for i in range(n):
            xx=-(n-1)*.5+i; box('Case',xx,yy,h*.36,.94,1.05,h*.72)
            for k in range(3): box('Orange' if random.random()<.28 else 'Pale',xx+.1,yy-.535,h*(.2+k*.2),.55,.02,.07)
        box('Metal',0,yy,h*.72+.12,n,.3,.08)
    group('Roof '+place,None,Matrix.Translation((x,y,top)),'internet',(-w*1.06 if place=='national' else w*1.06,0,1.2))
    box('Floor',0,0,.06,w-.4,d-.4,.12)
    nx,ny=int(w/3),int(d/3)
    for i in range(nx):
        for j in range(ny):
            a,b=-w/2+w*(i+.5)/nx,-d/2+d*(j+.5)/ny; box('Metal',a,b,.47,2.0,2.0,.7); cyl('Fan',(a,b,.82),(a,b,.94),.75,18)
# ---------------------------------------------------------------- one mesh per part
tris=0
for e,objs in groups:
    if not objs: continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=o.data.name=e.name+' mesh'
    o.data.calc_loop_triangles(); tris+=len(o.data.loop_triangles)
print('INSIDES TRIS',tris,flush=True)
bpy.ops.export_scene.gltf(filepath=BUILD+'/raw-insides.glb',export_format='GLB',export_animations=False,export_extras=True)
FONT.pack()
def pose(k):
    """0 closed, 1 opened."""
    for e in COL.objects:
        if 'open' in e: e.matrix_local=e.matrix_local@Matrix.Translation(Vector(e['open'])*k)
        if 'turn' in e: e.matrix_local=e.matrix_local@Matrix.Rotation(e['turn']*k,4,'Z')
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/insides.blend')
if 'preview' in sys.argv:
    pose(1); w=S.world=bpy.data.worlds.new('World'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.92,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
    sd=bpy.data.lights.new('Sun','SUN'); sd.energy=3.6; sd.angle=.05; so=bpy.data.objects.new('Sun',sd); S.collection.objects.link(so); so.rotation_euler=Vector((.72,.5,-.62)).to_track_quat('-Z','Y').to_euler()
    r=S.render; r.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=16; S.cycles.use_denoising=True; r.resolution_x,r.resolution_y=960,720; S.view_settings.view_transform='Khronos PBR Neutral'
    for n,t,dr,dist in(('phone',(-93.5,-18,6.5),(-.45,-1,.22),34),('panel',(-59.8,4.6,17.1),(-1,-.75,.3),9),('du',(-62.2,4.6,9.9),(-.35,-1,.35),7.5),('cu',(-45.2,5.2,.9),(-.3,-1,.75),13),('halls',(58,8,2),(-.5,-1,.8),90)):
        cd=bpy.data.cameras.new(n); c=bpy.data.objects.new(n,cd); S.collection.objects.link(c); v=Vector(dr).normalized()*dist; c.location=Vector(t)+v; c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); cd.lens=45; cd.clip_end=500
        S.camera=c; r.filepath=f'{BUILD}/in_{n}.png'; bpy.ops.render.render(write_still=True)
