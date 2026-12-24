"""Builds the core board: the two decks and everything on them.
usage: python core_board.py [cameras percent samples prefix]   cameras: overview,upf,amf,smf,back,doors"""
import bpy, os, sys, math, random
from mathutils import Vector
random.seed(4)
HERE=os.path.dirname(os.path.abspath(__file__)); BUILD=os.path.join(HERE,'..','tools','build')
FONT_DIR=os.path.join(bpy.utils.system_resource('DATAFILES'),'fonts')      # Inter, which ships with Blender
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; T=72
S.frame_start=1; S.frame_end=T; S.render.fps=24
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
ORANGE,VIOLET='#F26A1B','#6B3FD4'
def mat(n,col,rough=.5,metal=0,emit=0,trans=0,ior=1.45,alpha=1,bump=0,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']; I=p.inputs
    I['Base Color'].default_value=lin(col); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    I['IOR'].default_value=ior; I['Transmission Weight'].default_value=trans; I['Coat Weight'].default_value=coat
    if emit: I['Emission Color'].default_value=lin(col); I['Emission Strength'].default_value=emit
    N,L=m.node_tree.nodes,m.node_tree.links
    if bump:
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=9; t.inputs['Detail'].default_value=12
        tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],t.inputs['Vector'])
        r=N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=rough-.12; r.inputs['To Max'].default_value=rough+.12
        L.new(t.outputs['Fac'],r.inputs['Value']); L.new(r.outputs[0],I['Roughness'])
        b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.02
        L.new(t.outputs['Fac'],b.inputs['Height']); L.new(b.outputs[0],I['Normal'])
    if trans:  # let sunlight through the glass instead of casting a black shadow
        o=N['Material Output']; mx=N.new('ShaderNodeMixShader'); lp=N.new('ShaderNodeLightPath'); tr=N.new('ShaderNodeBsdfTransparent')
        tr.inputs[0].default_value=(.86,.88,.9,1)
        L.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); L.new(p.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    return m
M=dict(
 stone=mat('Stone','#2C2C2E',.55,bump=.25), stone2=mat('StoneEdge','#1D2025',.35), floor=mat('Concrete','#DDE0DE',.85,bump=.12),
 alu=mat('Aluminium','#C9CCD0',.32,1), dark=mat('DarkMetal','#4A4E56',.38,1), brass=mat('Steel','#9EA3AB',.25,1),
 groove=mat('Groove','#0E0F12',.7), glass=mat('Glass','#F4F8FA',.03,trans=1,ior=1.3), frost=mat('FrostedGlass','#DDE3EA',.32,trans=1,ior=1.3),
 white=mat('Ceramic','#ECEDEB',.4,coat=.3), ink=mat('Lettering','#F1F2F0',.5,emit=.35), rubber=mat('Rubber','#15161A',.6),
 orange=mat('UserData','#EE5A0C',.4,emit=.55), violet=mat('Signalling',VIOLET,.35,emit=1.9), vtext=mat('SignallingLettering','#A88CFF',.5,emit=1.0), orangeT=mat('UserDataTrack',ORANGE,.45,emit=.7), orangeU=mat('LaneUp',ORANGE,.46,emit=.71), orangeD=mat('LaneDown',ORANGE,.47,emit=.72), rule=mat('RuleStrip',VIOLET,.36,emit=1.91),
 violetT=mat('SignallingTrack','#7F55EA',.45,emit=1.5), sleeve=mat('TunnelSleeve','#FFD2B0',.12,trans=.95,ior=1.15), lilac=mat('SignallingGlass','#D3CBEE',.35,trans=.25,ior=1.3))
root={}
def coll(n):
    c=bpy.data.collections.new(n); S.collection.children.link(c); root[n]=c; return c
def put(o,c,m=None,bev=0,seg=3,name=None):
    for k in list(o.users_collection): k.objects.unlink(o)
    root[c].objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(M[m])
    if name:o.name=name
    if bev:
        b=o.modifiers.new('Bevel','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.harden_normals=True
        for f in o.data.polygons:f.use_smooth=True
    return o
def box(c,m,loc,size,bev=.03,seg=3,name=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object
    o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return put(o,c,m,bev,seg,name)
def cyl(c,m,loc,r,h,rot=(0,0,0),bev=0,v=40,name=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=v); o=bpy.context.object
    put(o,c,m,bev,2,name)
    if not bev:
        for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
    return o
def ring(c,m,loc,R,r,rot=(0,math.pi/2,0),name=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=64,minor_segments=16)
    o=bpy.context.object
    for f in o.data.polygons:f.use_smooth=True
    return put(o,c,m,name=name)
fonts={}
def text(c,s,loc,size,m='ink',bold=False,align='LEFT',rot=(0,0,0),ext=.006):
    k='Inter.woff2'
    if k not in fonts: fonts[k]=bpy.data.fonts.load(FONT_DIR+'/'+k)
    cu=bpy.data.curves.new(s,'FONT'); cu.body=s; cu.font=fonts[k]; cu.size=size; cu.align_x=align; cu.extrude=ext; cu.resolution_u=4
    cu.space_character=1.05 if bold else 1.02
    if bold: cu.offset=size*.012
    o=bpy.data.objects.new('Label '+s,cu); root[c].objects.link(o); o.location=loc; o.rotation_euler=rot; o.data.materials.append(M[m]); return o
def shell(c,m,loc,size,th=.09,bev=.12,name=None):
    """Hollow glass housing, open at the bottom."""
    o=box(c,m,loc,size,0,name=name)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.normal.z<-.5],context='FACES')
    e=[x for x in bm.edges if len(x.link_faces)==2]
    bmesh.ops.bevel(bm,geom=e,offset=bev,segments=5,profile=.5,affect='EDGES')
    for f in bm.faces:f.smooth=True
    bm.to_mesh(o.data); bm.free()
    s=o.modifiers.new('Solidify','SOLIDIFY'); s.thickness=th; s.offset=-1
    w=o.modifiers.new('WN','WEIGHTED_NORMAL'); w.keep_sharp=True
    return o
def cable(c,pts,r,m):
    cu=bpy.data.curves.new('Cable','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.resolution_u=24
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for b,p in zip(sp.bezier_points,pts): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
    for b,p in zip(sp.bezier_points,pts):
        if p[2]<-.8:
            d=Vector((1.0 if pts[-1][0]>pts[0][0] else -1.0,0,0)); b.handle_left_type=b.handle_right_type='FREE'; b.handle_left=Vector(p)-d; b.handle_right=Vector(p)+d
    o=bpy.data.objects.new('Cable',cu); root[c].objects.link(o); cu.materials.append(M[m]); return o
def track(c,pts,kind,z,w=.34):
    """Recessed metal track. Orange = solid line, violet = dashed line."""
    for a,b in zip(pts,pts[1:]):
        a,b=Vector(a),Vector(b); d=b-a; L=d.length; ang=math.atan2(d.y,d.x); mid=(a+b)/2
        def bar(m,off,ww,zz,h,l=L,along=0,bev=.008):
            n=Vector((-math.sin(ang),math.cos(ang))); u=d.normalized()
            p=mid+n*off+u*along
            o=box(c,m,(0,0,0),(l,ww,h),bev,2); o.location=(p.x,p.y,zz); o.rotation_euler.z=ang; return o
        bar('groove',0,w,z+.004,.012,L+w)
        for s in(-1,1): bar('brass',s*w/2,.035,z+.014,.034,L+w)
        if kind!='violet': bar(kind,0,.07,z+.014,.014)
        else:
            n=max(1,round(L/.42)); 
            for i in range(n): bar('violetT',0,.07,z+.014,.014,.2,(i+.5)*L/n-L/2)
def screws(c,cx,cy,z,sx,sy):
    for x in(-1,1):
        for y in(-1,1):
            cyl(c,'alu',(cx+x*sx,cy+y*sy,z+.015),.06,.035,bev=.01,v=24)
            box(c,'groove',(cx+x*sx,cy+y*sy,z+.033),(.075,.014,.006),0)
def key(o,fn):
    for f in range(1,T+2):
        fn(o,(f-1)/T); o.keyframe_insert('location',frame=f); o.keyframe_insert('scale',frame=f); 
for n in('Set','Lower deck','Upper deck','UPF','AMF','SMF','Small functions','Links','Signals'): coll(n)
Z2=3.5
# ---- set
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-.9)); o=bpy.context.object;o.scale=(200,200,1);put(o,'Set','floor',name='Ground')
# ---- decks
def deck(c,cx,cy,sx,sy,z):
    box(c,'stone',(cx,cy,z-.17),(sx,sy,.34),.05,4,name=c+' slab')
    box(c,'alu',(cx,cy,z-.4),(sx-.12,sy-.12,.09),.02)
    box(c,'stone2',(cx,cy,z-.52),(sx-.3,sy-.3,.16),.03)
    for x in(-1,1):
        for y in(-1,1): cyl(c,'alu',(cx+x*(sx/2-.32),cy+y*(sy/2-.32),z+.01),.09,.03,bev=.01,v=32)
deck('Lower deck',0,2.0,19,12.4,0)
deck('Upper deck',0,4.6,15.4,7.0,Z2)
for x in(-7.2,-2.4,2.4,7.2):
    for y in(1.55,7.65):
        cyl('Upper deck','alu',(x,y,Z2/2-.3),.1,Z2-.6,v=32); cyl('Upper deck','dark',(x,y,.05),.22,.1,bev=.02,v=32); cyl('Upper deck','dark',(x,y,Z2-.64),.18,.08,bev=.02,v=32)
for x in(-9,-4.5,0,4.5,9):
    for y in(-3.7,7.7): cyl('Lower deck','rubber',(x*.97,y,-.75),.28,.32,bev=.04)
UX,UY=1.5,-1.5; AX,AY=-4.2,3.0; SX_,SY_=.6,3.0; NX=1.5; BUS=5.0; LY=.42
def module(c,x,y,z,sx,sy,h,m='glass'):
    box(c,'dark',(x,y,z+.05),(sx+.36,sy+.36,.1),.03); box(c,'alu',(x,y,z+.15),(sx+.16,sy+.16,.12),.035,4)
    screws(c,x,y,z+.1,sx/2+.115,sy/2+.115)
    shell(c,m,(x,y,z+.21+h/2),(sx,sy,h),name=c+' housing')
# ---- UPF: tunnel mouth, gates, exit
module('UPF',UX,UY,0,4.6,2.4,1.65)
box('UPF','white',(UX,UY,.25),(4.2,2.0,.08),.03)
for s in(-1,1):
    y=UY+s*LY
    box('UPF','groove',(UX,y,.293),(4.2,.36,.012),.004); box('UPF','orangeU' if s<0 else 'orangeD',(UX,y,.3),(4.2,.06,.014),.004)
    for k,(R,r) in enumerate([(.36,.055),(.34,.03),(.34,.03)]): ring('UPF','alu' if k==0 else 'orange',(UX-1.95+k*.14,y,.66),R,r)
    for k in range(4):
        gx=UX-1.12+k*.74; w=.33 if k!=2 else .25
        for q in(-1,1): box('UPF','dark',(gx,y+q*w,.66),(.1,.07 if k!=2 else .16,.8),.02)
        box('UPF','alu',(gx,y,1.1),(.14,.78,.1),.025)
        if k==0: box('UPF','orange',(gx-.075,y,1.1),(.012,.6,.035),0); box('UPF','orange',(gx,y-w+.045,.66),(.03,.02,.6),0)
        if k==1:
            a=cyl('UPF','orange',(gx+.02,y,1.24),.13,.05,v=3); a.rotation_euler.z=-math.pi/2; a.scale=(1,1.25,1)
        if k==2:
            ring('UPF','alu',(gx,y,1.24),.13,.022); n=box('UPF','orange',(gx-.02,y+.03,1.27),(.02,.02,.13),0); n.rotation_euler.x=-.6
        if k==3:
            for q in range(4): cyl('UPF','ink' if q<3 else 'orange',(gx,y-.18+q*.12,1.22),.085,.1,(math.pi/2,0,0),bev=.01,v=20)
    ring('UPF','alu',(UX+1.92,y,.66),.36,.055)
for k,(a,b) in enumerate([('PDR','find'),('FAR','send'),('QER','limit'),('URR','count')]):
    gx=UX-1.12+k*.74; o=box('UPF','dark',(gx,UY-.88,.5),(.66,.035,.4),.015); o.rotation_euler.x=-.3
    st=box('UPF','rule',(gx,UY-.885+.055,.685),(.66,.04,.035),.008); st.rotation_euler.x=-.3
    text('UPF',a,(gx-.28,UY-.925,.46),.19,bold=True,rot=(math.pi/2-.3,0,0),ext=.003); text('UPF',b,(gx-.28,UY-.952,.345),.125,rot=(math.pi/2-.3,0,0),ext=.003)
# rule receiver where N4 lands
box('UPF','dark',(UX,UY+.0,1.93),(.9,.7,.08),.03); box('UPF','violet',(UX,UY,1.975),(.55,.12,.02),.005)
# ---- AMF: reception desk, one tile per phone, grouped in areas
module('AMF',AX,AY,Z2,3.3,2.4,1.35)
z=Z2+.25
mover=None
for a in range(3):
    ax=AX-1.0+a*1.0
    box('AMF','white',(ax,AY,z+.03+a*.12),(.88,1.9,.1+a*.24),.03)
    top=z+.08+a*.24
    for i in range(3):
        for j in range(6):
            p=(ax-.27+i*.27,AY-.75+j*.3,top+.1)
            if a==0 and (i,j)==(1,1): mover=[p]; continue
            if a==1 and (i,j)==(1,3): mover.append(p); continue
            if random.random()<.12: continue
            on=random.random()<.16
            b=box('AMF','violet' if on else 'lilac',p,(.19,.05,.26),.015,2); b.rotation_euler.x=-.3
mv=box('AMF','violet',mover[0],(.2,.06,.28),.015,2,name='AMF moving phone tile'); mv.rotation_euler.x=-.3
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def fmv(o,t):
    k=ease((t-.1)/.3)-ease((t-.6)/.3); a,b=Vector(mover[0]),Vector(mover[1]); o.location=a.lerp(b,k)+Vector((0,0,.45*math.sin(math.pi*k)))
key(mv,fmv)
# ---- SMF: session cards on a rail
module('SMF',SX_,SY_,Z2,3.3,2.4,1.35)
box('SMF','white',(SX_,SY_,z),(2.9,2.0,.08),.03)
for q in(-1,1): cyl('SMF','alu',(SX_,SY_+.25+q*.42,z+.14),.035,2.7,(0,math.pi/2,0),v=20)
def card(i,x,y):
    e=bpy.data.objects.new(f'Session card {i}',None); root['SMF'].objects.link(e); e.location=(x,y,z+.55); e.empty_display_size=.1
    act=i==4
    for m,l,s in(('violet' if act else 'lilac',(0,0,0),(.055,1.05,.72)),('ink',(-.032,.2,.2),(.008,.5,.06)),('ink',(-.032,.12,.05),(.008,.66,.03)),('ink',(-.032,.2,-.05),(.008,.5,.03)),('alu',(0,0,-.37),(.09,1.1,.06))):
        o=box('SMF',m,l,s,.012,2); o.parent=e
    e.rotation_euler.y=-.16; return e
for i in range(8):
    e=card(i,SX_-1.2+i*.34,SY_+.25)
    if i==4: key(e,lambda o,t,x=SX_-1.2+i*.34:setattr(o,'location',(x,SY_+.25-.38*(ease((t-.05)/.25)-ease((t-.65)/.25)),z+.55+.12*(ease((t-.05)/.25)-ease((t-.65)/.25)))))
# ---- small functions, quiet back row
def icon(n,x,y,z):
    c='Small functions'
    if n=='AUSF': ring(c,'alu',(x,y,z+.5),.16,.035,(math.pi/2,0,0)); box(c,'lilac',(x,y,z+.28),(.46,.2,.36),.04)
    if n=='UDM':
        for k in range(3): cyl(c,'lilac',(x,y,z+.18+k*.2),.27,.14,bev=.03)
    if n=='PCF':
        for k in range(4): box(c,'lilac',(x,y,z+.15+k*.15),(.56,.4,.07),.015)
    if n=='NRF':
        for i in range(4):
            for k in range(3): box(c,'violet' if (i,k)==(2,1) else 'lilac',(x-.24+i*.16,y,z+.2+k*.18),(.12,.08,.12),.015)
    if n=='UDR':
        for k in range(3):
            box(c,'lilac',(x,y,z+.17+k*.19),(.6,.46,.165),.02); box(c,'alu',(x,y-.24,z+.17+k*.19),(.2,.03,.035),.01)
    if n=='CHF':
        box(c,'lilac',(x,y,z+.2),(.68,.44,.24),.03)
        for k in range(4): cyl(c,'ink' if k<3 else 'violet',(x-.225+k*.15,y,z+.43),.13,.13,(0,math.pi/2,0),bev=.015,v=24)
    if n=='SCP':
        cyl(c,'violet',(x,y,z+.36),.12,.16,bev=.02)
        for k in range(6):
            a=k*math.pi/3; b=box(c,'alu',(x+.17*math.cos(a),y+.17*math.sin(a),z+.36),(.22,.03,.03),.005); b.rotation_euler.z=a
            cyl(c,'lilac',(x+.3*math.cos(a),y+.3*math.sin(a),z+.36),.075,.12,bev=.015)
        cyl(c,'alu',(x,y,z+.17),.035,.24)
    if n=='NWDAF':
        for k,h in enumerate((.18,.3,.24,.46)): box(c,'violet' if k==3 else 'lilac',(x-.255+k*.17,y,z+.08+h/2),(.12,.2,h),.015)
    if n in('NEF','SEPP'):
        for q in(-1,1): box(c,'alu',(x,y+q*.3,z+.35),(.12,.1,.6),.02)
        box(c,'alu',(x,y,z+.68),(.16,.74,.1),.025)
        if n=='NEF': d=box(c,'lilac',(x+.17,y+.2,z+.34),(.4,.04,.52),.012); d.rotation_euler.z=.35
        else:
            for q in range(4): cyl(c,'violet',(x,y-.18+q*.12,z+.34),.025,.56,v=16)
    if n=='AF':
        box(c,'lilac',(x,y,z+.36),(.6,.08,.46),.03); box(c,'violet',(x-.12,y-.045,z+.45),(.22,.012,.12),.004); box(c,'ink',(x+.03,y-.045,z+.27),(.46,.012,.04),0)
    if n=='NSSF':
        for k in range(3): box(c,'lilac',(x,y-.2+k*.2,z+.18+k*.08),(.62,.12,.12+k*.16),.02)
SMALL=[('AUSF',-6.2),('UDM',-4.8),('UDR',-3.4),('PCF',-1.6),('CHF',-.2),('NRF',1.6),('NSSF',3.0),('SCP',4.4),('NWDAF',6.2)]
H=1.25
box('Small functions','stone',(0,6.66,Z2+H/2),(14.2,2.5,H),.05,4,name='Back step')
box('Small functions','alu',(0,5.405,Z2+.09),(14.0,.03,.05),.008)
def small(n,x,y,z):
    c='Small functions'
    box(c,'dark',(x,y,z+.05),(1.26,1.1,.1),.03); box(c,'alu',(x,y,z+.12),(1.16,1.0,.05),.02)
    icon(n,x,y,z+.1); shell(c,'glass',(x,y,z+.15+.45),(1.06,.9,.9),.06,.08,name=n+' housing')
for n,x in SMALL:
    small(n,x,7.1,Z2+H); text('Small functions',n,(x,6.12,Z2+H+.004),.34,bold=True,align='CENTER')
for a,x0_,x1_ in(('Identity',-6.2,-3.4),('Rules and billing',-1.6,-.2),('Finding and routing',1.6,4.4),('Analytics',6.2,6.2)):
    text('Small functions',a,((x0_+x1_)/2,5.62,Z2+H+.004),.23,m='vtext',align='CENTER'); box('Small functions','violetT',((x0_+x1_)/2,5.96,Z2+H+.004),(x1_-x0_+1.1,.02,.01),0)
# doors to the outside, on the right edge of the upper deck
for n,y,b in(('SEPP',3.95,'Guard to other operators'),('NEF',2.35,'Door for applications')):
    small(n,6.75,y,Z2); text('Small functions',n,(5.95,y+.02,Z2+.004),.38,bold=True,align='RIGHT'); text('Small functions',b,(5.95,y-.33,Z2+.004),.21,align='RIGHT')
# an application, outside the core on its own stand
AFX=10.7
box('Small functions','stone',(AFX,2.35,(Z2-.9)/2-.02),(1.5,1.5,Z2+.86),.05,4,name='AF stand'); small('AF',AFX,2.35,Z2-.02)
text('Small functions','AF',(AFX,1.592,Z2-.42),.36,bold=True,align='CENTER',rot=(math.pi/2,0,0)); text('Small functions','Application',(AFX,1.592,Z2-.72),.2,align='CENTER',rot=(math.pi/2,0,0))
# ---- links
for s in(-1,1):
    y=UY+s*LY
    L_='orangeU' if s<0 else 'orangeD'; track('Links',[(-9.4,y),(UX-2.5,y)],L_,0); track('Links',[(UX+2.5,y),(9.4,y)],L_,0)
track('Links',[(-7.6,AY),(AX-1.85,AY)],'violet',Z2)
track('Links',[(-6.9,BUS),(6.9,BUS)],'violet',Z2)
for x in(AX,SX_): track('Links',[(x,AY+1.42),(x,BUS)],'violet',Z2)
for n,x in SMALL: track('Links',[(x,BUS),(x,5.25)],'violet',Z2,.24)
track('Links',[(6.75,BUS),(6.75,4.62)],'violet',Z2,.24)
track('Links',[(6.0+.75,3.3),(6.75,2.98)],'violet',Z2,.24)
box('Links','alu',((7.45+AFX-.7)/2,2.35,Z2+.02),(AFX-.7-7.4,.34,.07),.02)
for k in range(5): box('Links','violetT',(7.65+k*.45,2.35,Z2+.06),(.2,.07,.014),.004)
# N4 rail: off the deck edge, down into the UPF
track('Links',[(NX,SY_-1.42),(NX,1.15)],'violet',Z2)
R=[(NX,1.2,Z2+.12),(NX,.6,Z2+.12),(NX,UY+.45,Z2+.12)]
box('Links','alu',(NX,(1.2+UY)/2,Z2+.02),(.5,1.2-UY+.3,.08),.03)
[box('Links','violetT',(NX,1.0-k*.42,Z2+.066),(.07,.2,.014),.004) for k in range(6)]
box('Links','groove',(NX,(1.2+UY)/2,Z2+.06),(.2,1.2-UY+.1,.008),0)
for q in(-1,1): box('Links','alu',(NX+q*.2,UY,(Z2+1.95)/2),(.07,.16,Z2-1.95),.02)
for k in range(4): box('Links','violetT',(NX,UY+.03,2.15+k*.36),(.06,.02,.2),.004)
box('Links','dark',(NX,UY+.05,(Z2+1.95)/2),(.34,.03,Z2-1.95),.005)
# ports and fibre leaving the model
def port(x,y,z,s,m):
    box('Links','dark',(x,y,z+.12),(.42,.62,.3),.04); ring('Links',m,(x+s*.24,y,z+.12),.13,.03); cyl('Links','rubber',(x+s*.36,y,z+.12),.1,.3,(0,math.pi/2,0),bev=.02)
    cable('Links',[(x+s*.45,y,z+.12),(x+s*1.3,y,z-.1),(x+s*2.3,y-.1,-.6 if z<1 else z*.42),(x+s*4.2,y-.3,-.81),(x+s*30,y-1,-.81)] if s>0 else ([(-9.8,y,.12),(-10.6,y,-.05),(-11.6,y,-.4),(-12.7,y,-.45)] if z<1 else [(-7.95,y,3.62),(-8.9,y,3.35),(-10,y,1.4),(-11.3,y,-.25),(-12.7,y,-.45)]),.075,'rubber')
for s in(-1,1): port(-9.35,UY+s*LY,0,-1,'orange'); port(9.35,UY+s*LY,0,1,'orange')
port(-7.5,AY,Z2,-1,'violet'); port(7.55,3.95,Z2,1,'violet')
# ---- radio side: base station and phone, drawn small because the core is the subject
for n in('Radio side',): coll(n)
rs='Radio side'; GX,GY=-13.7,.5; PX=-18.2
box(rs,'stone',(GX,GY,-.45),(2.2,6.2,.86),.05,4,name='Base station stand'); box(rs,'alu',(GX,GY,-.02),(2.0,6.0,.05),.02)
def station(GY):
    cyl(rs,'alu',(GX,GY,1.9),.11,3.8,v=32); cyl(rs,'dark',(GX,GY,.08),.36,.14,bev=.03)
    for k in range(3):
        a=k*2*math.pi/3+math.pi; ca,sa=math.cos(a),math.sin(a)
        b=box(rs,'white',(GX+.42*ca,GY+.42*sa,3.0),(.16,.5,1.35),.05,4); b.rotation_euler.z=a
        b=box(rs,'dark',(GX+.3*ca,GY+.3*sa,3.0),(.14,.36,.8),.02); b.rotation_euler.z=a
        b=box(rs,'alu',(GX+.16*ca,GY+.16*sa,3.0),(.3,.08,.08),.01); b.rotation_euler.z=a
    box(rs,'white',(GX-.1,GY+1.7,.62),(1.0,1.2,1.2),.05,4,name='Cabinet')
    for k in range(6): box(rs,'dark',(GX-.1,GY+1.09,.3+k*.13),(.7,.02,.05),0)
    box(rs,'violet',(GX+.2,GY+1.085,1.12),(.12,.02,.05),0)
station(GY)
G2=-7.5; box(rs,'stone',(GX,G2,-.45),(2.2,6.2,.86),.05,4,name='Base station 2 stand'); box(rs,'alu',(GX,G2,-.02),(2.0,6.0,.05),.02); station(G2)
text(rs,'Base station 2',(GX,G2-3.112,-.62),.3,bold=True,align='CENTER',rot=(math.pi/2,0,0))
for y in(UY-LY,UY+LY): cable('Links',[(-9.8,y,.12),(-10.5,y-.5,-.1),(-11.3,y-2.6,-.62),(-12.0,y-4.3,-.62),(-12.7,y-5,-.45)],.075,'rubber')
cable('Links',[(-7.95,3,3.62),(-9.0,2.7,2.9),(-10.4,1.4,-.2),(-11.1,-.8,-.81),(-11.7,-3.4,-.81),(-12.7,-5.2,-.5)],.075,'rubber')
coll('Phone rig')
box('Phone rig','stone',(PX,GY,-.45),(2.4,2.4,.86),.05,4,name='Phone stand')
ph=bpy.data.objects.new('Phone',None); root['Phone rig'].objects.link(ph); ph.location=(PX,GY,1.32); ph.rotation_euler=(-.2,0,-.12)
for m,l,z_,bv in(('dark',(0,0,0),(1.3,.16,2.6),.07),('ink',(0,-.082,0),(1.16,.008,2.4),0),('dark',(0,-.088,.0),(1.12,.006,2.36),0),('orange',(0,-.094,.35),(.92,.006,.62),0),('ink',(0,-.094,-.2),(.92,.006,.07),0),('lilac',(-.12,-.094,-.38),(.68,.006,.06),0),('lilac',(-.2,-.094,-.52),(.52,.006,.06),0)):
    o=box('Phone rig',m,l,z_,bv,4); o.parent=ph
text(rs,'Base station',(GX,GY-3.112,-.62),.34,bold=True,align='CENTER',rot=(math.pi/2,0,0)); text('Phone rig','Phone',(PX,GY-1.212,-.62),.38,bold=True,align='CENTER',rot=(math.pi/2,0,0))
# ---- lettering
def lab(c,x,y,z,a,b,s=.62):
    text(c,a,(x,y,z+.004),s,bold=True); text(c,b,(x,y-s*.62,z+.004),s*.42)
lab('UPF',UX-2.4,UY-1.95,0,'UPF','User plane function: forwards the packets',.72)
lab('AMF',AX-1.75,1.22,Z2,'','',.4)
def plate(c,x,a,b,w):
    # sloped nameplate at the front edge of the module
    o=box(c,'dark',(x,1.42,Z2+.16),(w,.62,.05),.02); o.rotation_euler.x=.55
    n=Vector((0,-math.sin(.55),math.cos(.55))); u=Vector((0,math.cos(.55),math.sin(.55))); p=Vector((x-w/2+.14,1.42,Z2+.16))+n*.027
    text(c,a,p-u*.15,.46,bold=True,rot=(.55,0,0)); text(c,b,p-u*.11+Vector((1.35,0,0)),.215,rot=(.55,0,0))
plate('AMF',AX,'AMF','Access and mobility',3.6)
plate('SMF',SX_-.6,'SMF','Sessions',2.45)
text('Links','N3  base station',(-8.6,UY-1.15,.004),.38); text('Links','N6  internet',(5.2,UY-1.15,.004),.38)
text('Links','N2',(-7.1,AY-.62,Z2+.004),.36); text('Links','N4',(NX+.36,UY-.05,Z2-.62),.46,m='vtext',bold=True,rot=(math.pi/2,0,0))
text('Lower deck','USER DATA',(-8.6,-3.75,.004),.34,m='orangeT',bold=True); text('Upper deck','SIGNALLING',(2.35,1.35,Z2+.004),.34,m='vtext',bold=True)
# ---- moving signals
def along(pts):
    P=[Vector(p) for p in pts]; L=[(b-a).length for a,b in zip(P,P[1:])]; tot=sum(L)
    def f(t):
        d=(t%1)*tot
        for a,b,l in zip(P,P[1:],L):
            if d<=l: return a.lerp(b,d/l)
            d-=l
        return P[-1]
    return f,tot
def fade(t,e=.03): return max(.001,min(1,t/e,(1-t)/e))
def capsule(name,m,r,l):
    o=cyl('Signals',m,(0,0,0),r,l,bev=0,v=32); o.data.transform(__import__('mathutils').Matrix.Rotation(math.pi/2,4,'Y'))
    b=o.modifiers.new('Bevel','BEVEL'); b.width=r*.98; b.segments=8; b.limit_method='ANGLE'
    for f in o.data.polygons:f.use_smooth=True
    o.name=name; return o
x0,x1=-9.1,9.1; N=6
def height(x): # rise from track to the gate centre inside the UPF
    a=ease((x-(UX-3.6))/1.1)-ease((x-(UX+2.5))/1.1); return .19+.47*a
for s in(-1,1):
    for i in range(N):
        def pos(t,i=i,s=s):
            u=(i+t+(.5 if s>0 else 0))/N; u%=1
            if s>0:u=1-u
            return x0+(x1-x0)*u,u
        def fc(o,t): x,u=pos(t); o.location=(x,UY+s*LY,height(x)); o.scale=(fade(u),)*3
        def fs(o,t):
            x,u=pos(t); o.location=(x,UY+s*LY,height(x)); k=max(.001,1-ease((x-(UX-2.05))/.45))*fade(u); o.scale=(k,k,k)
        key(capsule(f'Packet {s}{i}','orange',.13,.62),fc)
        # GTP-U sleeve: exists only on N3, removed (or added) at the tunnel mouth
        t_=cyl('Signals','sleeve',(0,0,0),.21,.8,v=40); t_.data.transform(__import__('mathutils').Matrix.Rotation(math.pi/2,4,'Y')); t_.name=f'GTP-U sleeve {s}{i}'
        q=t_.modifiers.new('B','BEVEL'); q.width=.08; q.segments=4; q.limit_method='ANGLE'
        key(t_,fs)
zt=Z2+.2
route=[(-7.2,AY,zt),(AX,AY,zt+.0),(AX,BUS,zt),(SX_,BUS,zt),(SX_,SY_,zt),(NX,SY_,zt),(NX,UY-.0,zt+.05),(NX,UY-.12,2.15)]
f_,tot=along(route)
for i in range(4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.01); o=bpy.context.object; bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=.2,radius2=0,depth=.24,location=(0,0,.12)); a=bpy.context.object
    bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=.2,radius2=0,depth=.24,location=(0,0,-.12),rotation=(math.pi,0,0)); b=bpy.context.object
    a.select_set(True); bpy.context.view_layer.objects.active=a; bpy.ops.object.join(); a=bpy.context.object
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY'); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    put(a,'Signals','violet',.02,2,name=f'Signalling message {i}')
    def fd(o,t,i=i): u=((i+t)/4)%1; o.location=f_(u); o.scale=(fade(u,.02)*1.15,)*3
    key(a,fd)
for ac in bpy.data.actions:
    try: cs=ac.fcurves
    except AttributeError: cs=[c for l in ac.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]
    for c in cs:
        for k in c.keyframe_points:k.interpolation='LINEAR'
# ---- light: one low sun, upper left
sd=bpy.data.lights.new('Sun','SUN'); sd.energy=3.1; sd.angle=math.radians(7); sd.color=(1,.95,.88)
so=bpy.data.objects.new('Sun',sd); root['Set'].objects.link(so); so.rotation_euler=Vector((.62,.48,-.72)).to_track_quat('-Z','Y').to_euler()
ad=bpy.data.lights.new('Softbox','AREA'); ad.energy=900; ad.size=16; ad.color=(.93,.96,1)
ao=bpy.data.objects.new('Softbox',ad); root['Set'].objects.link(ao); ao.location=(-6,-14,15); ao.rotation_euler=(Vector((0,1,1))-ao.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('World'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.86,.88,.91,1); bg.inputs[1].default_value=.55
def cam(n,loc,tgt,lens,fstop=None):
    cd=bpy.data.cameras.new(n); o=bpy.data.objects.new(n,cd); root['Set'].objects.link(o); o.location=loc; d=Vector(tgt)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cd.lens=lens
    if fstop: cd.dof.use_dof=True; cd.dof.focus_distance=d.length; cd.dof.aperture_fstop=fstop
    return o
C=dict(back=cam('Supporting functions',(-4.0,-6.5,15.0),(.5,5.4,4.3),36,1.2), doors=cam('Doors',(1.5,-6.5,9.5),(8.0,2.9,4.0),44,.5), overview=cam('Overview',(-9.5,-34,25.5),(-3.6,1.6,.6),45),
 upf=cam('UPF close-up',(-4.6,-9.6,5.4),(1.2,-1.4,.9),50,.35), amf=cam('AMF close-up',(-9.4,-4.6,9.0),(-3.6,3.0,4.1),50,.35), smf=cam('SMF close-up',(-3.4,-4.9,8.7),(1.5,2.6,4.0),50,.35))
S.camera=C['overview']
r=S.render; r.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
cy.max_bounces=12; cy.transmission_bounces=10; cy.transparent_max_bounces=12; cy.caustics_reflective=cy.caustics_refractive=False; cy.sample_clamp_indirect=6; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02
S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=0
r.resolution_x,r.resolution_y=1920,1080
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    # usage: view scale samples out
    for v in a[0].split(',') if a else []:
        S.camera=C[v]; r.resolution_percentage=int(a[1]); cy.samples=int(a[2]); r.use_persistent_data=True; S.frame_set(20); r.filepath=f'{BUILD}/{a[3]}_{v}.png'; bpy.ops.render.render(write_still=True)
    for f in fonts.values(): f.pack()                         # so the lettering shows on any computer
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/core-board.blend')
