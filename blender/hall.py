"""The core as a two-storey hall: user data runs through the UPF below, signalling runs above.
Usage: python blender/hall.py                            builds the model for the page (raw-hall.glb and three baked light pictures)
       python blender/hall.py width height samples out   renders a picture instead
Coordinates here are the hall's own. On the page the hall stands in the core building at 70% size, see ROOT."""
import sys
from parts import *
from mathutils import Euler
random.seed(5); RAISED[0]=False; PICTURE=len(sys.argv)>4
SIZE,PLACE=.7,(-1.7,2.9,-.86)                                             # keep in step with H() in site/hall.js
for n,(c,ro,me,em) in {'Hall':('#343C49',.75,0,0),'HallRib':('#47505E',.6,.1,0),'Gloss':('#262C36',.24,.2,0),'Deck':('#2E3540',.35,.2,0),'Shell':('#E9EAEA',.32,.05,0),'Trim':('#59616D',.35,.6,0),
 'GlowO':('#FF7414',.4,0,2.4),'GlowV':('#6A3BFF',.4,0,4.2),'GlowT':('#0FC2AC',.4,0,2),'Packet':('#F0540C',.3,0,.5),'Amber':('#FFB52E',.3,0,.45),'GlowA':('#FFB020',.4,0,1.9),'Msg':('#7C50FF',.3,0,2),'TileV':('#8F78E8',.4,0,.9),'TileP':('#CFC6F2',.45,0,.12),'LaneUp':('#FFB020',.4,0,1.9),'LaneDown':('#FF7414',.4,0,2.4),'RuleStrip':('#6A3BFF',.4,0,4.2),'Lamp':('#FFF1DE',.4,0,5),'Screen':('#10131A',.2,0,0)}.items():
    m=bpy.data.materials.new('In'+n); m.use_nodes=True; I=m.node_tree.nodes['Principled BSDF'].inputs
    I['Base Color'].default_value=lin(c); I['Roughness'].default_value=ro; I['Metallic'].default_value=me
    if em: I['Emission Color'].default_value=lin(c); I['Emission Strength'].default_value=em
    M[n]=m
def clear(n,c,a,em):
    """See-through material that is cheap to render."""
    m=bpy.data.materials.new('In'+n); m.use_nodes=True; I=m.node_tree.nodes['Principled BSDF'].inputs
    I['Base Color'].default_value=lin(c); I['Alpha'].default_value=a; I['Roughness'].default_value=.1; I['Emission Color'].default_value=lin(c); I['Emission Strength'].default_value=em; M[n]=m
clear('Sleeve','#E8EEF8',.2,.1); clear('Pane','#BFD0E6',.1,0); clear('Curtain','#8D63FF',.25,.9); clear('Trail','#7C50FF',.5,1.6)
ROOT=empty('Hall'); ROOT.scale=(SIZE,)*3; ROOT.location=PLACE; pivots={}
def part(name,*pivot):
    """What is built next can move by itself on the page, around this point."""
    e=group(name,ROOT); pivots[e.name]=Vector(pivot); return e
still=group('Hall still',ROOT); D=6.4                                                     # D: height of the upper floor
def copy(o,x,y,z,rz=0,s=1,rx=0):
    me=o.data.copy(); c=add(me,me.materials[0].name[2:],Matrix.Translation((x,y,z))@Euler((rx,0,rz)).to_matrix().to_4x4()@Matrix.Scale(s,4)); me.materials.pop(index=1); return c
def proto(o): next(g for g in groups if g[0] is o.parent)[1].remove(o); o.parent=None; COL.objects.unlink(o); return o
def capsule(m,r,l,n=16):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=10,radius=r)
    for v in bm.verts: v.co=Vector((v.co.z+(l/2 if v.co.z>0 else -l/2 if v.co.z<0 else 0),v.co.x,v.co.y))
    me=bpy.data.meshes.new(m); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth=True
    return add(me,m)
def octa(m,r):
    me=bpy.data.meshes.new(m); me.from_pydata([(r*.8,0,0),(-r*.8,0,0),(0,r*.8,0),(0,-r*.8,0),(0,0,r),(0,0,-r)],[],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); return add(me,m)
def ring(m,x,y,z,r,t,axis='X'):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=t,major_segments=40,minor_segments=10); o=bpy.context.object; me=o.data; bpy.data.objects.remove(o)
    for f in me.polygons: f.use_smooth=True
    return add(me,m,Matrix.Translation((x,y,z))@(Matrix.Rotation(math.pi/2,4,'Y' if axis=='X' else 'X') if axis!='Z' else Matrix()))
def tube(m,pts,r):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('t',cu); COL.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.materials.clear(); return add(me,m)
packet=proto(capsule('Packet',.3,.7)); sleeve=proto(capsule('Sleeve',.46,1.0)); message=proto(octa('Msg',.3))
# ---- the building
SURF={'floor':[(-27.8,-20.1,0),(24.9,-20.1,0),(24.9,13.95,0),(-27.8,13.95,0)],'wall':[(-27.8,13.95,0),(24.9,13.95,0),(24.9,13.95,15.5),(-27.8,13.95,15.5)],'deck':[(-24.7,-.5,D+.003),(24.7,-.5,D+.003),(24.7,13.7,D+.003),(-24.7,13.7,D+.003)]}
for i in range(26): box('HallRib',-26+i*2,13.8,7.7,.3,.26,15.4)
box('Deck',0,6.6,D-.3,49.4,14.2,.6,.05); box('GlowV',0,-.52,D-.3,49.2,.04,.09)
for x in(-20,-10,0,10,20): box('Trim',x,.4,(D-.6)/2,.5,.5,D-.6,.06)
for i in range(24):                                                        # server cabinets under the upper floor
    x=-23+i*2; box('Trim',x,4.6,2.5,1.8,1.6,5,.05); box('Screen',x,3.78,2.5,1.5,.06,4.6)
    for k in range(9):
        if random.random()<.35: box(random.choice(('Metal','Metal','GlowT')),x-.5+random.random()*.3,3.73,.6+k*.5,.12+random.random()*.5,.02,.05)
for x in(-15,-5,5,15): box('Lamp',x,1.2,D-.66,7,.14,.08)
for i in range(50): cyl('Trim',(-24.5+i,-.35,D),(-24.5+i,-.35,D+.9),.025,6)
cyl('Trim',(-24.6,-.35,D+.9),(24.6,-.35,D+.9),.045,8)
text('White','SIGNALLING',-23.5,-.54,D-.52,.42)
for x in(-16,-5.3,5.3,16): box('Lamp',x,13.6,14.2,6.5,.12,.16)
# ---- user data: three lanes to the internet in front, three lanes to the phone behind
UP,DOWN=[-11.2,-10.2,-9.2],[-5.6,-4.6,-3.6]                           # front edge, lane, back edge of each track
OFF,ON=-4.2,-7.6                                                         # where the wrapper comes off, and where it goes on
def flow(lanes,glow,pack,way,ring_x):
    mid=lanes[1]; box('Trim',0,mid,.12,49.5,3.5,.24,.05)
    for y in lanes[1:2]:
        box('Screen',0,y,.3,49.5,1.1,.14)
        for e in(-.55,.55): box(glow,0,y+e,.385,49.5,.035,.03)
        ring('Trim',-24.8,y,1.0,.62,.14); ring('Metal',24.6,y,1.0,.62,.14)
        x=-23.4 if PICTURE else 99
        while x<24.3:
            if not any(abs(x-g)<1.0 for g in(ring_x,)): copy(pack,x,y,.82,0 if way>0 else math.pi); x<ring_x and copy(sleeve,x,y,.82)
            x+=3.1
        for dx,m in((-.45,'Metal'),(0,glow),(.45,'Metal')): ring(m,ring_x+dx,y,.95,.55,.07 if m=='Metal' else .04)
def arrows(y,glow,way,s,x0):
    """A line on the floor that says where these lanes lead."""
    text('White',s,x0,y-.3,.03,.95,'LEFT',(0,0,0))
    for x in[-23.5+k*3 for k in range(17)]:
        if x0-1<x<x0+len(s)*.66: continue
        for e in(-1,1): box(glow,x-way*.16,y+e*.2,.03,.62,.13,.03,0,Matrix.Rotation(-way*e*.75,4,'Z'))
packetUp=proto(capsule('Amber',.3,.7))
flow(UP,'LaneUp',packetUp,1,OFF); flow(DOWN,'LaneDown',packet,-1,ON)
arrows(-13.6,'LaneUp',1,'TO THE INTERNET',-7.6); arrows(-7.45,'LaneDown',-1,'TO THE PHONE',14.2)
# ---- the UPF: numbered gates in the order a packet meets them (packet core document, section 4.4)
box('Deck',.7,UP[1],.2,23.4,4.0,.42,.12); box('GlowA',.7,UP[0]-.85,.36,23.2,.03,.06); box('Deck',.7,DOWN[1],.2,23.4,4.0,.42,.12); box('GlowO',.7,DOWN[0]-1.05,.36,23.2,.03,.06)
def gate(lanes,x,h,num,a,b,glow,high):
    y0,y1=lanes[0]-.75,lanes[2]+.75
    for y in(y0,y1): box('Shell',x,y,h/2,.85,.42,h,.1)
    box('Shell',x,lanes[1],h,.95,y1-y0+.5,.5,.12); box('GlowV',x,y0-.26,h-.02,.6,.03,.06)
    z=h+1.05 if high else 1.75; w=3.2 if high else 3.0; board(x,y0-.32,z,w,num,a,b,glow)
def board(x,y,z,w,num,a,b,glow):
    slab('Screen',x,z,w,1.55,.12,y-.1,y+.1); part('Badge '+('up' if glow=='GlowA' else 'down')+' '+num,x-w/2+.48,y-.12,z); slab(glow,x-w/2+.48,z,.66,1.1,.1,y-.13,y-.1); text('Ink',num,x-w/2+.48,y-.14,z-.24,.68,'CENTER'); resume(still)
    text('White',a,x-w/2+1.0,y-.12,z+.06,.62); text('TileP',b,x-w/2+1.0,y-.12,z-.5,.38)
HU,HD=2.9,3.9
for x,n,a,b in((-7.8,'1','PDR','find'),(OFF,'2','Wrapper','comes off'),(.2,'3','QER','limit'),(4.6,'4','URR','count'),(9,'5','FAR','send')):
    if a!='Wrapper': gate(UP,x,HU,n,a,b,'GlowA',False)
    else: board(x,UP[0]-1.15,1.75,3.2,n,a,b,'GlowA')
for x,n,a,b in((9,'1','PDR','find'),(4.6,'2','QER','limit'),(.2,'3','URR','count'),(-3.9,'4','FAR','send'),(ON,'5','Wrapper','goes on')):
    if a!='Wrapper': gate(DOWN,x,HD,n,a,b,'GlowO',True)
    else:
        board(x,DOWN[0]-1.07,HD+1.05,3.3,n,a,b,'GlowO')
        for e in(-1.3,1.3): cyl('Trim',(x+e,DOWN[0]-1.07,.4),(x+e,DOWN[0]-1.07,HD+.4),.07,8)
for lanes,x,z in((UP,-7.8,1.6),(DOWN,9,2.0)): box('Curtain',x,lanes[1],z,.05,3.3,2*z-.6)
for i in range(2 if PICTURE else 0): copy(sleeve,OFF+.5+i*.5,UP[1],1.95+i*.8,random.uniform(-.5,.5),random.uniform(.75,1),random.uniform(-.5,.5))   # taken off, on their way up
for y in DOWN[1:2]:
    for k in range(2 if PICTURE else 0): copy(sleeve,ON,y,2.0+k*1.0,0,.95)                    # new ones coming straight down
for lanes,glow,way,h in((UP,'GlowA',1,HU),(DOWN,'GlowO',-1,HD)):
    q,f=(.2,9) if way>0 else(4.6,-3.9)
    for y in lanes[1:2]:
        closed=False; a=1.1
        cyl('Trim',(q,y-.4,.4),(q,y-.4,1.5),.06,8); cyl('GlowV' if closed else 'GlowT',(q,y-.4,1.35),(q,y-.4+.8*math.cos(a),1.35+.8*math.sin(a)),.05,8)
        for e in(-1,1): box(glow,f+way*.12,y+e*.13,2.05,.52,.1,.1,0,Matrix.Rotation(-way*e*.7,4,'Z'))
        cyl('Metal',(f,y,2.1),(f,y,h),.045,8)
slab('Screen',13.8,1.5,4.8,2.3,.12,-14.3,-14.0); text('White','UPF',13.8,-14.32,1.3,1.2,'CENTER'); text('TileP','every packet passes here',13.8,-14.32,.72,.36,'CENTER')
# ---- N4: orders ride down from the SMF to every gate
S0=(6.8,.1); NY=-1.5
box('Pane',S0[0],NY,6.9,1.3,1.3,5.2,.05)
for a in(-.6,.6):
    for b in(-.6,.6): cyl('Metal',(S0[0]+a,NY+b,4.4),(S0[0]+a,NY+b,9.5),.05,8)
tube('RuleStrip',[(S0[0],1.8,8.9),(S0[0],NY,8.9),(S0[0],NY,HD+.32),(S0[0],DOWN[1],HD+.32),(S0[0],DOWN[0]-.9,HD+.32),(S0[0],UP[2]+.75,HU+.32),(S0[0],UP[1],HU+.32)],.05)
tube('RuleStrip',[(-3.9,DOWN[1],HD+.32),(9,DOWN[1],HD+.32)],.06); tube('RuleStrip',[(-7.8,UP[1],HU+.32),(9,UP[1],HU+.32)],.06)
for z in(8.3,7.2,6.1,5.0) if PICTURE else (): box('Msg',S0[0],NY,z,.75,.07,.55,.04)
slab('Screen',S0[0]+2.1,6.0,2.5,1.2,.1,NY-.1,NY+.05); text('White','N4',S0[0]+2.1,NY-.12,6.0,.55,'CENTER'); text('TileP','rules',S0[0]+2.1,NY-.12,5.6,.32,'CENTER')
# ---- the upper floor
def plinth(x,y,w,d,h=.5): box('Shell',x,y,D+h/2,w,d,h,.12); box('GlowV',x,y-d/2-.01,D+.09,w-.3,.03,.05); return D+h
def name(x,y,s,sub=None,size=.62,z=0): text('White',s,x,y,D+.62+z if sub else D+.4+z,size,'CENTER'); sub and text('TileP',sub,x,y,D+.2+z,size*.5,'CENTER')
def plate(x,y,s,sub,w): slab('Screen',x,D+1.25,w,1.6,.12,y-.1,y+.1); text('White',s,x,y-.12,D+1.22,.84,'CENTER'); text('TileP',sub,x,y-.12,D+.7,.42,'CENTER')
phoneA=proto(slab('Screen',0,.36,.42,.72,.07,-.04,.04)); 
def phone(x,y,z,rz,m,s=1): copy(phoneA,x,y,z,rz,s); copy(LIT[m],x,y,z,rz,s)
LIT={m:proto(slab(m,0,.37,.34,.6,.05,-.055,-.035)) for m in('TileV','TileP','Packet')}
# AMF: a round reception hall, each phone in the row for its area
ax,ay=-11.2,4.0                                                          # keeps clear of the signalling track and of the back row's name plates
for k in range(5):
    r=1.95+k*.58; z=D+.35+k*.31
    for i in range(27):
        a=math.pi*(-.08+1.16*(i+.5)/27); box('Shell',ax+r*math.cos(a),ay+r*.72*math.sin(a),(D+z)/2,1.16*math.pi*r/27*math.hypot(math.sin(a),.72*math.cos(a))+.05,.7,z-D,.03,Matrix.Rotation(math.atan2(.72*math.cos(a),-math.sin(a)),4,'Z'))
    n=int(9+k*4.5)
    for i in range(n):
        if random.random()<.1: continue
        a=math.pi*(-.05+1.1*(i+.5)/n); phone(ax+r*math.cos(a),ay+r*.72*math.sin(a),z,a+math.pi/2+math.pi,'TileV' if random.random()<.3 else 'TileP',1.0)
cyl('Shell',(ax,ay-.6,D),(ax,ay-.6,D+1.0),1.0,40); cyl('GlowV',(ax,ay-.6,D+1.0),(ax,ay-.6,D+1.05),.92,40); part('AMF orb',ax,ay-.6,D+2.0); copy(message,ax,ay-.6,D+2.0,0,1.9); part('AMF tile',ax,ay+1.6,D+.8); phone(ax,ay+1.7,D+.36,0,'Packet',1.5); resume(still); ring('GlowV',ax,ay-.6,D+2.0,.95,.03,'Z')
plate(ax,.7,'AMF','reception',3.6)
box('Screen',-20.2,2.6,D+.06,9.6,1.0,.1); 
for e in(-.5,.5): box('GlowV',-20.2,2.6+e,D+.12,9.6,.04,.03)
for i in range(3 if PICTURE else 0): copy(message,-23.2+i*3,2.6,D+.62,0,1.15)                # messages from phones, passed on by the base station
slab('Screen',-19.6,D+.75,6.4,1.25,.1,1.5,1.7); text('White','N2',-22.3,1.48,D+.52,.6); text('TileP','messages from base stations',-21.2,1.48,D+.6,.32)
# SMF: a carousel of session cards, two tiers, one card sliding out
sx,sy=6.8,4.3; z=plinth(sx,sy,6.4,5.0)
cyl('Shell',(sx,sy,z),(sx,sy,z+3.6),.55,32); cyl('GlowV',(sx,sy,z+3.6),(sx,sy,z+3.66),.5,32)
part('SMF carousel',sx,sy,z)
for t in range(2):
    zz=z+.3+t*1.66; cyl('Trim',(sx,sy,zz-.12),(sx,sy,zz-.02),2.3,48)
    for i in range(30):
        a=2*math.pi*i/30+t*.1; m='TileV' if random.random()<.25 else 'TileP'; box(m,sx+1.45*math.cos(a),sy+1.45*math.sin(a),zz+.78,1.45,.07,1.5,.03,Matrix.Rotation(a,4,'Z'))
part('Session card',sx+.1,sy-2.8,z+1.3); box('Msg',sx+.1,sy-2.8,z+1.3,1.9,.1,1.5,.05); text('White','10.0.0.7',sx+.1,sy-2.87,z+1.45,.4,'CENTER'); text('White','session',sx+.1,sy-2.87,z+1.0,.28,'CENTER')
resume(still); plate(sx-4.6,1.6,'SMF','sessions',3.2)
# ---- the back row: nine machines
B=10.6; box('Deck',0,B+.7,D+1.3,47,4.6,2.6,.08); box('GlowV',0,B-1.62,D+2.5,46.6,.03,.06); D2=D+2.6
def label(x,a,b): text('White',a,x,B-1.13,D2+.55,.62,'CENTER'); text('TileP',b,x,B-1.13,D2+.16,.34,'CENTER')
def base(x,w): box('Deck',x,B+.3,D2+.55,w,2.8,1.1,.08); box('Shell',x,B+.3,D2+1.14,w,2.8,.1,.04); return D2+1.18
x=-19.5; z=base(x,3.6); label(x,'AUSF','checks identity')                 # two halves that fit together
for s,m in((-1,'TileV'),(1,'Shell')):
    part('AUSF left' if s<0 else 'AUSF right',x+s*.86,B,z)
    slab(m,x+s*.86,z+1.65,1.36,2.6,.3,B-.2,B+.5)
    cyl('Metal',(x+s*.86,B-.1,z+2.9),(x+s*.86,B-.1,z+3.5),.13,12)
part('AUSF match',x,B-.2,z+1.65); ring('GlowT',x,B-.3,z+1.65,.62,.06,'Y'); slab('GlowT',x,z+1.65,.09,2.4,.04,B-.24,B-.21); resume(still)
x=-15; z=base(x,3.2); label(x,'UDM','subscriber records')                  # a drum of records
part('UDM drum',x,B+.3,z)
for k in range(5):
    cyl('Shell',(x,B+.3,z+.05+k*.78),(x,B+.3,z+.7+k*.78),1.15,40)
    for i in range(18): a=-math.pi*(i+.5)/9; box('TileV' if (i*3+k)%5==0 else 'Trim',x+1.16*math.cos(a),B+.3+1.16*math.sin(a),z+.38+k*.78,.26,.05,.34,.02,Matrix.Rotation(a+math.pi/2,4,'Z'))
resume(still); x=-10.6; z=base(x,3.8); label(x,'UDR','storage')                          # a wall of drawers
box('Trim',x,B+.7,z+1.9,3.4,1.0,3.8,.06)
for i in range(6):
    for k in range(7):
        o=(i,k) in((1,4),(4,2)); o and part('UDR drawer '+str(k),x,B,z); box('TileV' if o else 'Shell',x-1.36+i*.545,B+.15-(.45 if o else 0),z+.32+k*.53,.48,.2+(.9 if o else 0),.44,.03); resume(still)
x=-6; z=base(x,3.6); label(x,'PCF','house rules')                         # rule plates
box('Trim',x,B+.75,z+1.7,3.2,.2,3.4,.05)
for k in range(5):
    box('Metal',x,B+.35,z+.12+k*.68,3.2,.8,.06); out=k==2
    for i in range(3): out and i==1 and part('PCF plate',x,B,z); box('Msg' if out and i==1 else 'TileP' if (i+k)%3 else 'Shell',x-1.02+i*1.02,B+.2-(.6 if out and i==1 else 0),z+.45+k*.68,.9,.1,.52,.03); resume(still)
x=-1.8; z=base(x,3.2); label(x,'CHF','charging')                          # a meter
slab('Shell',x,z+1.6,2.8,3.0,.3,B-.1,B+.8); slab('Screen',x,z+2.3,2.3,.8,.1,B-.16,B-.05); text('GlowO','07:41',x,B-.17,z+2.08,.6,'CENTER')
for i in range(4): cyl('TileP' if i%2 else 'Metal',(x-.85+i*.57,B-.45,z+.85),(x-.85+i*.57,B+.1,z+.85),.24,20)
x=3.4; z=base(x,7.2); label(x-1.6,'NRF','who can help?')                      # the wall of names
slab('Screen',x,z+2.1,7.0,4.1,.15,B+.2,B+.5)
part('NRF find',0,0,0); resume(still)
N=['AMF 1','AMF 2','SMF 1','SMF 2','UDM 1','UDM 2','PCF 1','PCF 2','AUSF 1','AUSF 2','NSSF','CHF 1','CHF 2','NEF','UPF 1','UPF 2','UPF 3','SCP','NWDAF','SEPP']
for i,s in enumerate(N):
    a,b=x-2.55+(i%4)*1.7,z+3.7-(i//4)*.77; hot=i in(3,12); slab('Msg' if hot else 'TileP',a,b,1.55,.62,.08,B+.13,B+.2); text('White' if hot else 'Ink',s,a-.66,B+.12,b-.11,.27); box('GlowT',a+.6,B+.1,b,.13,.05,.13,.03)
x=11.4; z=base(x,3.8); label(x,'NSSF','picks a slice')                     # points that choose one of three lanes
for i,m in enumerate(('GlowO','GlowT','GlowV')):
    e=x+(i-1)*1.25; tube(m,[(x,B-.8,z+.15),(x,B-.3,z+.5),(e,B+.3,z+1.4),(e,B+.6,z+3.4)],.1); slab('Shell',e,z+3.5,.95,.8,.12,B+.4,B+.8); 
part('NSSF chooser',x,B-.1,z+.75); copy(message,x,B-.1,z+.75,0,1.1); resume(still)
x=15.7; z=base(x,3.4); label(x,'SCP','directs calls')                      # a switchboard star
cyl('Trim',(x,B+.3,z),(x,B+.3,z+1.6),.16,12)
part('SCP star',x,B+.3,z+2.2)
for i in range(10):
    a=2*math.pi*i/10; p=(x+1.4*math.cos(a),B+.3-.3*math.sin(a*2),z+2.2+1.4*math.sin(a)); cyl('GlowV' if i%3==0 else 'Metal',(x,B+.3,z+2.2),p,.045,8); copy(ball,*p) if 'ball' in globals() else None
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=.6); o=bpy.context.object; me=o.data; bpy.data.objects.remove(o); add(me,'TileV',Matrix.Translation((x,B+.3,z+2.2)))
resume(still); x=20; z=base(x,3.6); label(x,'NWDAF','analytics')                          # living bars
for i,h in enumerate((1.1,1.7,1.4,2.3,2.0,2.9,3.6)): part(f'NWDAF bar {i}',x-1.35+i*.45,B+.3,z); box('GlowV' if i==6 else 'TileV' if i>3 else 'TileP',x-1.35+i*.45,B+.3,z+h/2,.34,.7,h,.04)
resume(still)
# ---- two guarded doors to the outside
for y,a,b,m in((2.4,'NEF','for apps','GlowT'),(6.6,'SEPP','other operators','GlowV')):
    x=22; plinth(x,y,3.6,2.0,.3); slab('Shell',x,D+2.0,3.0,3.5,.5,y-.4,y+.4,.42); box('Curtain',x,y,D+1.9,2.2,.04,2.8); text('White',a,x,y-.42,D+3.32,.36,'CENTER') if False else slab('Screen',x,D+4.15,2.6,.8,.1,y-.45,y-.2); text('White',a,x-1.1,y-.47,D+4.0,.46); text('TileP',b,x+1.15,y-.47,D+4.02,.23,'RIGHT')
# ---- signalling: a glowing track with branches, and requests flying between the functions
box('Screen',0,8.1,D+.05,47,.8,.1)
for e in(-.38,.38): box('GlowV',0,8.1+e,D+.11,47,.035,.03)
for x in(-19.5,-15,-10.6,-6,-1.8,3.4,11.4,15.7,20): box('GlowV',x,8.7,D+.1,.05,.9,.03)
for x in(-17,-3,9,18) if PICTURE else (): copy(message,x,8.1,D+.5,0,.75)
AM,SM=(ax,ay-.6,D+2.2),(sx,sy,D+5.2); top=lambda x,h=4.4:(x,B,D2+h+.9)
for a,b,h,ks in() if not PICTURE else((AM,top(-19.5),2.6,(.6,)),(top(-19.5),top(-15,4.6),1.6,(.5,)),(AM,SM,2.6,(.5,)),(SM,top(-6),2.2,(.5,)),(AM,top(11.4),4.6,(.5,))):
    a,b=Vector(a),Vector(b); f=lambda u:a.lerp(b,u)+Vector((0,0,4*h*u*(1-u))); tube('Trail',[f(i/40) for i in range(41)],.028)
    for k in ks:
        copy(message,*f(k),0,1.15); tube('GlowV',[f(max(0,k-.13)+i/12*.13) for i in range(13)],.055)
# ---- the fibres that arrive through the left wall (page coordinates turned into the hall's own)
back=lambda *p:tuple((v-o)/SIZE for v,o in zip(p,PLACE))
for y,lane in((-1.45,DOWN[1]),(-1.85,UP[1])): tube('LaneDown' if lane==DOWN[1] else 'LaneUp',[back(-21.6,y,-.6),back(-20.8,y,-.5),(-25.6,lane,.6),(-24.8,lane,.82)],.16)
tube('GlowV',[back(-21.6,-.75,-.6),back(-20.9,-.75,-.4),(-26.2,2.6,2),(-26.2,2.6,5.6),(-25.6,2.6,D+.4),(-24.8,2.6,D+.4)],.12)
for y in(UP[1],DOWN[1]): tube('Trim',[(24.6,y,.82),(25.2,y,.82),back(16.3,-1.5,-1.4)],.2)
# ---- the phone and two base stations, shown only in the step-by-step sequences
def station(name,x,y,label):
    p=back(x,y,-.86); part(name,*p); x,y,_=p
    box('Shell',x,y,.2,3.6,2.6,.4,.12); box('GlowV',x,y-1.31,.2,3.3,.03,.05); cyl('Trim',(x,y,.4),(x,y,5.6),.16,16); box('Trim',x+1.1,y+.3,1.1,.9,1.1,1.4,.08)
    for a in(0,2.094,4.189): box('Shell',x+.62*math.sin(a),y-.62*math.cos(a),4.7,.7,.2,2.1,.07,Matrix.Rotation(a,4,'Z'))
    slab('Screen',x-.4,.95,2.5,.9,.1,y-1.0,y-.85); text('White',label,x-.4,y-1.02,.8,.38,'CENTER')
if not PICTURE:
    station('Seq gnb',-17.8,-7.4,'Base station'); station('Seq gnb2',-12.6,-7.4,'Base station 2')
    p=back(-17.8,-10,-.86); part('Seq phone',*p); x,y,_=p
    box('Shell',x,y,.15,2.0,1.4,.3,.1); slab('Case',x,1.75,1.4,2.8,.2,y-.12,y+.12); slab('Packet',x,1.8,1.2,2.3,.12,y-.15,y-.1); slab('White',x,1.95,.42,.42,.05,y-.17,y-.14)
# ---- light
def lamp(kind,name,loc,tgt,power,color,size):
    d=bpy.data.lights.new(name,kind); d.energy=power; d.color=color
    if kind=='AREA': d.size=size
    o=bpy.data.objects.new(name,d); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
w=S.world=bpy.data.worlds.new('World'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.36,.5,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
lamp('AREA','Key',(-22,-30,34),(0,0,5),15000,(1,.92,.82),14); lamp('AREA','Upper',(6,-6,27),(0,9,8),11000,(.86,.88,1),18); lamp('AREA','Lower',(-4,-29,14),(0,-8,1),4600,(1,.9,.8),12)
r=S.render; c=S.cycles; r.engine='CYCLES'; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.max_bounces=6; c.transparent_max_bounces=16; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
S.view_settings.view_transform='Khronos PBR Neutral'
# parts turn around their own points
for e,objs in groups:
    if e.name in pivots:
        e.location=pivots[e.name]
        for o in objs: o.data.transform(Matrix.Translation(-pivots[e.name]))
def surfaces(gloss):
    out={}
    for n,v in SURF.items():
        me=bpy.data.meshes.new(n); me.from_pydata(v,[],[(0,1,2,3)]); u=me.uv_layers.new(); u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); me.update()
        o=bpy.data.objects.new('Light '+n,me); S.collection.objects.link(o); o.matrix_world=ROOT_M; me.materials.append(M[{'floor':'Gloss','wall':'Hall','deck':'Deck'}[n]]); out[n]=o
    return out
bpy.context.view_layer.update(); ROOT_M=ROOT.matrix_world.copy()
# the lights are placed in the hall's own coordinates, like everything else
for o in [o for o in bpy.data.objects if o.type=='LIGHT']:
    o.matrix_world=ROOT_M@o.matrix_world; k=SIZE; o.scale=(1,1,1); o.data.size*=k; o.data.energy*=k*k
flat=surfaces(True)
if PICTURE:
    W0,H0,SAMPLES,OUT=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    cd=bpy.data.cameras.new('Wide'); o=bpy.data.objects.new('Wide',cd); S.collection.objects.link(o); a,b=Vector((-9,-45,25)),Vector((.4,-1.9,4.3))
    o.location=ROOT_M@a; o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler(); cd.lens=33.5; S.camera=o; c.samples=SAMPLES; r.resolution_x,r.resolution_y=W0,H0; r.filepath=OUT; bpy.ops.render.render(write_still=True); print('DONE',flush=True)
else:
    import numpy as np
    for e,objs in groups:
        if e.name.startswith('Seq '):
            for o in objs: o.hide_render=True
    glow={n:M[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for n in('LaneUp','LaneDown','RuleStrip','GlowV','GlowO','GlowA','GlowT')}; was={n:i.default_value for n,i in glow.items()}
    for n,i in glow.items(): i.default_value*=7                             # the page adds no light of its own from glowing parts, so bake a generous amount
    r.bake.use_pass_glossy=False; r.bake.margin=4; c.samples=96
    for n,(w,h) in dict(floor=(1024,660),wall=(1024,300),deck=(1024,296)).items():
        img=bpy.data.images.new(n,w,h,float_buffer=True); m=M[{'floor':'Gloss','wall':'Hall','deck':'Deck'}[n]]; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img; m.node_tree.nodes.active=t
        others=[o for k,o in flat.items() if k!=n]; bpy.ops.object.select_all(action='DESELECT'); flat[n].select_set(True); bpy.context.view_layer.objects.active=flat[n]; bpy.ops.object.bake(type='COMBINED')
        a=np.empty(w*h*4,'f'); img.pixels.foreach_get(a); a=np.clip(a,0,1); a=np.where(a<=.0031308,a*12.92,1.055*np.power(a,1/2.4)-.055); a[3::4]=1; j=bpy.data.images.new(n+' out',w,h); j.pixels.foreach_set(a.astype('f')); j.file_format='JPEG'; j.filepath_raw=f'{BUILD}/hall-{n}.jpg'; j.save(quality=88); m.node_tree.nodes.remove(t); print('BAKED',n,flush=True)
    for n,i in glow.items(): i.default_value=was[n]
    for o in list(flat.values()): bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
    finish('hall')
