"""Builds the city slice around the core board: city, gap, core building and the internet halls.
Units match core_board.py. The core board sits at the origin, inside the open core building.
usage: python city.py [cameras percent samples prefix]   cameras: city,street,mast,core"""
import bpy, math, os, random, sys
from mathutils import Vector, Matrix
random.seed(11)
HERE=os.path.dirname(os.path.abspath(__file__)); BUILD=os.path.join(HERE,'..','tools','build')
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
Z0=-.9                                  # street level
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
MATS={ # name: colour, roughness, metal, emission
 'CityA':('#E6E4DE',.8,0,0),'CityB':('#D3D5D3',.8,0,0),'CityC':('#C2C5C6',.75,0,0),'CityD':('#EFEDE8',.7,0,0),'CityE':('#B4AFA7',.8,0,0),
 'CityStreet':('#94999C',.9,0,0),'CityPave':('#D9DAD7',.85,0,0),'CityLine':('#F2F2EF',.7,0,0),'CityWindow':('#6F8494',.1,.45,0),'CityLit':('#FFDDA3',.4,0,.9),
 'CityRoof':('#D0D1CE',.9,0,0),'CityMetal':('#8D9299',.4,.8,0),'CityDark':('#2B2E33',.5,.2,0),'CityLeaf':('#9DAD8D',.9,0,0),'CityLeaf2':('#B3BF9F',.9,0,0),'CityGrass':('#BCC6AC',.95,0,0),
 'CityTrunk':('#7E7468',.9,0,0),'CityWater':('#8FB0BA',.08,.1,0),'CityBase':('#C9CAC6',.85,0,0),'CityBase2':('#A5A7A5',.9,0,0),'CityWhite':('#F6F6F4',.35,0,0),
 'CityOrange':('#F26A1B',.45,0,.7),'CityViolet':('#6B3FD4',.45,0,1.2),'CityGlass':('#DCE6EC',.05,0,0)}
M={}
for n,(c,ro,me,em) in MATS.items():
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; I=N['Principled BSDF'].inputs
    I['Base Color'].default_value=lin(c); I['Roughness'].default_value=ro; I['Metallic'].default_value=me
    if em: I['Emission Color'].default_value=lin(c); I['Emission Strength'].default_value=em
    if n=='CityGlass': I['Alpha'].default_value=.22
    M[n]=m
SHIFT=-7                                # the whole city moves left, to leave a gap before the core
G={n:([],[]) for n in MATS}             # vertices and faces, collected per material
def poly(m,pts):
    V,F=G[m]; k=len(V); V.extend(pts); F.append(tuple(range(k,k+len(pts))))
def box(m,x,y,z,sx,sy,sz,rot=0,bottom=False,top=None):
    """Box standing on z."""
    c,s=math.cos(rot),math.sin(rot); P=lambda a,b,h:(x+a*c-b*s,y+a*s+b*c,z+h)
    a,b=sx/2,sy/2; q=[(-a,-b),(a,-b),(a,b),(-a,b)]
    for i in range(4):
        u,v=q[i],q[(i+1)%4]; poly(m,[P(*u,0),P(*v,0),P(*v,sz),P(*u,sz)])
    poly(top or m,[P(*u,sz) for u in q])
    if bottom: poly(m,[P(*u,0) for u in reversed(q)])
def tube(m,p,q,r,n=8,cap=True):
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); a=d.orthogonal().normalized(); b=d.cross(a)
    ring=[a*math.cos(2*math.pi*i/n)*r+b*math.sin(2*math.pi*i/n)*r for i in range(n)]
    for i in range(n):
        u,v=ring[i],ring[(i+1)%n]; poly(m,[tuple(p+u),tuple(p+v),tuple(q+v),tuple(q+u)])
    if cap: poly(m,[tuple(q+u) for u in ring]); poly(m,[tuple(p+u) for u in reversed(ring)])
def sheet(m,x0,x1,y0,y1,z,step):
    nx,ny=max(1,round((x1-x0)/step)),max(1,round((y1-y0)/step)); V,F=G[m]; k=len(V)
    for j in range(ny+1):
        for i in range(nx+1): V.append((x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,z))
    for j in range(ny):
        for i in range(nx): a=k+j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
def facade(m,o,u,w,h,style,base):
    """One wall from corner o along unit u, windows cut in and recessed."""
    n=Vector((u[1],-u[0],0)); u=Vector((*u,0)); o=Vector(o)
    fl=1.55; P=lambda a,b,d=0:tuple(o+u*a+Vector((0,0,b))-n*d)
    if base:  # shopfront
        poly(m,[P(0,0),P(w,0),P(w,.25),P(0,.25)]); bays=max(1,round(w/2.2)); bw=w/bays
        for i in range(bays): cell(m,P,i*bw,.25,bw,1.75,.14,.1,.16,'CityWindow')
        z=2.0; poly('CityMetal',[P(0,z,-.35),P(w,z,-.35),P(w,z+.1,0),P(0,z+.1,0)])
    else: z=0
    rows=max(1,int((h-z-.3)/fl)); fh=(h-z-.3)/rows
    cw={'grid':1.35,'ribbon':w,'tall':.95,'wide':2.1}[style]; cols=max(1,round(w/cw)); cw=w/cols
    mx,mb,mt={'grid':(.3,.42,.28),'ribbon':(.35,.55,.25),'tall':(.24,.22,.18),'wide':(.24,.4,.25)}[style]
    for r in range(rows):
        for i in range(cols):
            cell(m,P,i*cw,z+r*fh,cw,fh,mx,mb,mt,'CityLit' if random.random()<.055 else 'CityWindow')
    poly(m,[P(0,h-.3),P(w,h-.3),P(w,h),P(0,h)])
def cell(m,P,a,b,w,h,mx,mb,mt,glass,d=.16):
    A=[(a,b),(a+w,b),(a+w,b+h),(a,b+h)]; B=[(a+mx,b+mb),(a+w-mx,b+mb),(a+w-mx,b+h-mt),(a+mx,b+h-mt)]
    for i in range(4):
        j=(i+1)%4; poly(m,[P(*A[i]),P(*A[j]),P(*B[j]),P(*B[i])]); poly(m,[P(*B[i]),P(*B[j]),P(*B[j],d),P(*B[i],d)])
    poly(glass,[P(*q,d) for q in B])
def rooftop(x,y,w,d,z,m,busy=True):
    t=.22
    for sx,sy,ox,oy in((w,t,0,-d/2+t/2),(w,t,0,d/2-t/2),(t,d-2*t,-w/2+t/2,0),(t,d-2*t,w/2-t/2,0)): box(m,x+ox,y+oy,z,sx,sy,.42)
    sheet('CityRoof',x-w/2+t,x+w/2-t,y-d/2+t,y+d/2-t,z+.02,1.1)
    if not busy or min(w,d)<3: return
    k=random.random()
    box(m,x+w*.2,y+d*.18,z,1.5,1.3,1.1); 
    for i in range(random.randint(1,3)):
        ux,uy=x-w*.28+i*1.25,y-d*.22; box('CityMetal',ux,uy,z+.1,.95,.8,.55); tube('CityDark',(ux,uy,z+.65),(ux,uy,z+.7),.28,12)
    if k<.4:
        for i in range(int(w/1.7)):
            a=x-w/2+1.1+i*1.4; b=y+d*.0
            poly('CityWindow',[(a-.55,b-.45,z+.25),(a+.55,b-.45,z+.25),(a+.55,b+.45,z+.7),(a-.55,b+.45,z+.7)]); poly('CityMetal',[(a-.55,b+.45,z+.7),(a+.55,b+.45,z+.7),(a+.55,b+.45,z),(a-.55,b+.45,z)])
    elif k<.6: tube('CityMetal',(x+w*.3,y-d*.1,z),(x+w*.3,y-d*.1,z+2.4),.04,6)
def building(x,y,w,d,h,m,style,z=Z0+.16,base=True,busy=True):
    a,b=w/2,d/2
    for o,u,l in(((x-a,y-b),(1,0),w),((x+a,y-b),(0,1),d),((x+a,y+b),(-1,0),w),((x-a,y+b),(0,-1),d)): facade(m,(*o,z),u,l,h,style,base)
    rooftop(x,y,w,d,z+h,m,busy)
ICO=None
def blob(m,x,y,z,r):
    global ICO
    if ICO is None:
        import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.verts.ensure_lookup_table()
        ICO=([v.co.copy() for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
    V,F=G[m]; k=len(V); a=random.random()*6
    for v in ICO[0]:
        w=1+.13*math.sin(v.x*5+a)+.1*math.sin(v.y*6+a*2); V.append((x+v.x*r*w,y+v.y*r*w,z+v.z*r*w*.95))
    F.extend(tuple(i+k for i in f) for f in ICO[1])
def tree(x,y,s=1,z=Z0+.16):
    s*=random.uniform(.8,1.2); tube('CityTrunk',(x,y,z),(x,y,z+1.1*s),.09*s,6,False); m=random.choice(('CityLeaf','CityLeaf2'))
    blob(m,x,y,z+1.75*s,.85*s); blob(m,x+.35*s,y-.2*s,z+1.45*s,.55*s)
def lamp(x,y,dx):
    tube('CityDark',(x,y,Z0+.16),(x,y,Z0+2.6),.045,6); box('CityDark',x+dx*.35,y,Z0+2.58,.75,.12,.06,bottom=True); box('CityLit',x+dx*.6,y,Z0+2.55,.25,.09,.03,bottom=True)
def car(x,y,rot,m):
    c,s=math.cos(rot),math.sin(rot); box(m,x,y,Z0+.14,1.7,.78,.3,rot,True); box('CityWindow',x-.08*c,y-.08*s,Z0+.44,.95,.68,.26,rot,top=m)
    for a in(-.52,.52):
        for b in(-.36,.36): p=(x+a*c-b*s,y+a*s+b*c); tube('CityDark',(p[0]+.05*s,p[1]-.05*c,Z0+.17),(p[0]-.05*s,p[1]+.05*c,Z0+.17),.16,10)
def person(x,y):
    m=random.choice(('CityWhite','CityE','CityDark','CityC')); tube(m,(x,y,Z0+.16),(x,y,Z0+.66),.1,8); blob('CityA',x,y,Z0+.78,.1)
# ---------------------------------------------------------------- plinths
CX0,CX1,CY0,CY1=-97,-25,-36,36
def plinth(x0,x1,y0,y1,top='CityBase',depth=5):
    w,d=x1-x0,y1-y0; x,y=(x0+x1)/2,(y0+y1)/2
    box('CityBase',x,y,Z0-.6,w,d,.6-.02,top=top); box('CityBase2',x,y,Z0-1.5,w-.5,d-.5,.9); box('CityBase',x,y,Z0-depth,w-.1,d-.1,depth-1.5,bottom=True)
# city ground, with an open trench for the fibre along the middle street
TY0,TY1=-2.2,-.2
def ground(x0,x1,y0,y1): sheet('CityStreet',x0,x1,y0,TY0,Z0,1.2); sheet('CityStreet',x0,x1,TY1,y1,Z0,1.2)
box('CityBase2',(CX0+CX1)/2,0,Z0-1.5,CX1-CX0-.5,CY1-CY0-.5,.2); box('CityBase',(CX0+CX1)/2,0,Z0-5,CX1-CX0-.1,CY1-CY0-.1,3.5,bottom=True)
for y0,y1 in((CY0,TY0),(TY1,CY1)): box('CityBase',(CX0+CX1)/2,(y0+y1)/2,Z0-1.3,CX1-CX0,y1-y0,1.3-.03)
ground(CX0,CX1,CY0,CY1)
MX=-52.5                                 # base station building
for a,m,y in((MX,'CityViolet',-.75),(MX,'CityOrange',-1.45),(MX,'CityOrange',-1.85)): tube(m,(a,y,Z0-.95),(CX1-.05,y,Z0-.95),.1,8)
for x in range(int(MX),int(CX1),3): box('CityMetal',x+.5,-1.2,Z0-1.28,.14,1.9,.42)
poly('CityGlass',[(MX-3,TY0,Z0-.02),(CX1,TY0,Z0-.02),(CX1,TY1,Z0-.02),(MX-3,TY1,Z0-.02)])
sheet('CityStreet',CX0,MX-3,TY0,TY1,Z0,1.2)
for x in(-78,-61,-44):                    # crossings bridge the trench
    if x>MX-3: sheet('CityStreet',x-2.5,x+2.5,TY0,TY1,Z0+.005,1)
# ---------------------------------------------------------------- blocks
XC=[-86.5,-69.5,-52.5,-35.5]; YC=[-25.5,-8.5,8.5,25.5]
styles=['grid','ribbon','tall','wide']; walls=['CityA','CityB','CityC','CityD','CityE','CityA','CityD']
def pave(x,y,m='CityPave'):
    box('CityPave',x,y,Z0-.02,12.4,12.4,.17,top='CityPave'); sheet(m,x-6.2,x+6.2,y-6.2,y+6.2,Z0+.158,.9)
def street_trees(x,y,skip=()):
    for i in range(4):
        a=-4.8+i*3.2
        for px,py,k in((x+a,y-5.75,'s'),(x+a,y+5.75,'n')):
            if k not in skip and random.random()<.6: tree(px,py,.72)
def quad(x,y,hs):
    """Four buildings around a small yard."""
    for (a,b),h in zip(((-2.75,-2.6),(2.75,-2.6),(-2.75,2.75),(2.75,2.75)),hs):
        if h: building(x+a,y+b,5.1+random.uniform(-.4,.2),4.9+random.uniform(-.4,.2),h,random.choice(walls),random.choice(styles))
def tower(x,y,w,h,m,st):
    building(x,y,10.4,10.2,4.2,'CityC','wide',busy=False); building(x,y+.3,w,w*.92,h,m,st,z=Z0+4.36,base=False); 
    building(x,y+.3,w*.66,w*.6,h*.22,m,st,z=Z0+4.36+h,base=False)
for i,x in enumerate(XC):
    for j,y in enumerate(YC):
        k=(i,j)
        if k==(0,0) or k==(0,1): pave(x,y,'CityPave')
        elif k==(2,1): pave(x,y,'CityGrass')
        else: pave(x,y); street_trees(x,y)
quad(-69.5,-25.5,(3.4,5.0,4.6,6.4)); quad(-52.5,-25.5,(5.0,3.2,3.4,4.8)); quad(-35.5,-25.5,(3.6,4.8,6.4,8.0))
quad(-69.5,-8.5,(5.2,3.4,8.0,6.6)); quad(-35.5,-8.5,(4.8,6.6,9.6,8.0))
quad(-86.5,8.5,(8.0,9.6,11.2,12.8)); quad(-69.5,8.5,(11.2,8.0,14.4,9.6))
quad(-35.5,8.5,(9.6,11.2,12.8,14.6)); quad(-86.5,25.5,(11.2,14.4,12.8,16.0)); quad(-52.5,25.5,(12.8,9.6,17.6,14.4))
tower(-69.5,25.5,7.4,19,'CityD','tall'); tower(-35.5,25.5,7.8,24,'CityB','grid')
# base station building, cable tray on its street wall
BH=9.4; building(MX,8.2,9.6,9.4,BH,'CityD','grid',busy=False)
BZ=Z0+.16+BH; BYF=8.2-4.7
def mast(x,y,z,h):
    box('CityMetal',x,y,z,1.3,1.3,.18); tube('CityMetal',(x,y,z),(x,y,z+h),.16,16)
    for i in range(3):
        a=i*2*math.pi/3-math.pi/2; c,s=math.cos(a),math.sin(a)
        for dz in(.45,1.75): tube('CityMetal',(x,y,z+h-3+dz+.6),(x+.62*c,y+.62*s,z+h-3+dz+.6),.06,8)
        tube('CityDark',(x+.62*c,y+.62*s,z+h-3),(x+.62*c,y+.62*s,z+h),.06,8)
        box('CityWhite',x+.86*c,y+.86*s,z+h-3,.26,.9,2.9,a,True); box('CityDark',x+.6*c,y+.6*s,z+h-2.4,.24,.62,1.1,a,True)
        for q in range(6): box('CityMetal',x+.47*c,y+.47*s,z+h-2.32+q*.17,.06,.6,.05,a)
    for i in range(3):
        a=i*2*math.pi/3+.5; tube('CityMetal',(x,y,z+h*.55),(x+2.2*math.cos(a),y+2.2*math.sin(a),z),.045,6)
    for i in range(int(h/.45)-6): box('CityMetal',x+.2,y,z+.3+i*.45,.24,.3,.035)
MZ=BZ+9; mast(MX,7.2,BZ,10)
for a in(-3.2,-1.9): box('CityWhite',MX+a,9.3,BZ,1.0,.8,1.5); box('CityDark',MX+a,8.88,BZ+.25,.7,.03,1.0)
box('CityMetal',MX+2.8,9.6,BZ,2.2,1.6,1.2)
for a,m,yb in((-.35,'CityViolet',-.75),(0,'CityOrange',-1.45),(.35,'CityOrange',-1.85)):
    X=MX+a; p=[(X,7.2,BZ+.3),(X,BYF-.12,BZ+.55),(X,BYF-.12,Z0+.3),(X,yb,Z0-.95)]
    tube(m,p[0],p[1],.07,8); tube(m,p[1],p[2],.07,8); tube(m,p[2],(X,BYF-.5,Z0+.22),.07,8); tube(m,(X,BYF-.5,Z0+.22),(X,TY1+.1,Z0+.22),.07,8); tube(m,(X,TY1+.1,Z0+.22),(X,yb,Z0-.95),.07,8)
box('CityMetal',MX,BYF-.05,Z0+2.6,1.15,.06,BH-2.6)
mast(-86.5+2.7,25.5+2.7,Z0+.16+16.0,7)
# park in front of the base station
sheet('CityPave',-58.5,-46.5,-9.3,-7.9,Z0+.17,1); 
V=[(MX+3.6*math.cos(t)*.95,-11.6+1.7*math.sin(t),Z0+.18) for t in [i*2*math.pi/36 for i in range(36)]]; poly('CityWater',V)
for i in range(36): poly('CityPave',[V[i],V[(i+1)%36],(V[(i+1)%36][0]*1+(V[(i+1)%36][0]-MX)*.07,-11.6+(V[(i+1)%36][1]+11.6)*1.12,Z0+.2),(V[i][0]+(V[i][0]-MX)*.07,-11.6+(V[i][1]+11.6)*1.12,Z0+.2)])
for x,y in((-57.4,-13.4),(-57.2,-10.6),(-47.6,-13.3),(-48.0,-10.6),(-57.6,-4.0),(-55.5,-6.4),(-50.2,-6.2),(-47.5,-4.2),(-52.8,-3.8),(-47.8,-6.8),(-57.3,-6.7)): tree(x,y,1.05)
for x in(-55,-50.5): box('CityE',x,-9.75,Z0+.5,1.3,.4,.08,bottom=True); box('CityDark',x,-9.75,Z0+.16,1.0,.1,.34)
# plaza with the giant phone
for r in(5.9,4.6):
    pts=[(-86.5+r*math.cos(t),-17+r*math.sin(t),Z0+(.2 if r>5 else .5)) for t in [i*2*math.pi/64 for i in range(64)]]; poly('CityD',pts)
    for i in range(64): a,b=pts[i],pts[(i+1)%64]; poly('CityB',[(a[0],a[1],Z0),(b[0],b[1],Z0),b,a])
for a in range(9):
    t=math.pi*.05+a*math.pi/8*.9; tree(-86.5+9.2*math.cos(t),-15.5+8.6*math.sin(t),.95)
for i in range(16): person(-86.5+random.uniform(-7,7),-17+random.choice((-1,1))*random.uniform(6.6,9))
# streets: markings, lamps, traffic
for y in(-17,17):
    for x in range(-95,-26,3):
        if min(abs(x-s) for s in(-95,-78,-61,-44,-27))>3 and not(y==-17 and x<-79): box('CityLine',x,y,Z0,1.3,.13,.012)
for x in(-78,-61,-44):
    for y in range(-34,36,3):
        if min(abs(y-s) for s in(-34,-17,0,17,34))>3: box('CityLine',x,y,Z0,.13,1.3,.012)
    for y in(-17,0,17):
        for sx in(-1,1):
            for q in range(6): box('CityLine',x+sx*3.3,y-1.9+q*.76,Z0+.006,1.1,.36,.012)
for x in XC:
    for y in(-17,17):
        if (x,y)!=(-86.5,-17): lamp(x-3,y+2.75,0*1+.0 or 1); lamp(x+3,y-2.75,-1)
    lamp(x+1,2.8,-1)
for y in(-20,-14,-9,7,13,22): car(-78+random.choice((-1.1,1.1)),y,math.pi/2,random.choice(('CityWhite','CityE','CityDark','CityC')))
for x in(-72,-66,-50,-40,-31): car(x,-17+random.choice((-1.1,1.1)),0,random.choice(('CityWhite','CityE','CityDark')))
for x in(-90,-70,-55,-38,-33): car(x,17+random.choice((-1.1,1.1)),0,random.choice(('CityWhite','CityE','CityC')))
for y in(-28,-6.5,10,30): car(-44+random.choice((-1.1,1.1)),y,math.pi/2,random.choice(('CityWhite','CityE','CityDark')))
for x,y in((-61+a,b) for a in(-.55,.55) for b in(0,)): box('CityMetal',x,y,Z0,.09,71,.03)
for i in range(46): person(random.choice(XC)+random.uniform(-6,6),random.choice((-31.4,-19.6,-14.4,-2.95,2.95,14.4,19.6)))
# tram
for i in range(3):
    y=-14+i*5.15; box('CityWhite',-61,y,Z0+.3,1.75,4.9,.75); box('CityWindow',-61,y,Z0+1.05,1.72,4.7,.72); box('CityWhite',-61,y,Z0+1.77,1.75,4.9,.28); box('CityMetal',-61,y,Z0+2.05,.9,2.2,.22); box('CityDark',-61,y,Z0+.06,1.5,4.2,.24)
    for q in range(5): box('CityWhite',-61,y-2.0+q*1.0,Z0+1.05,1.755,.12,.72)
    if i<2: box('CityDark',-61,y+2.57,Z0+.4,1.5,.3,1.5)
# ---------------------------------------------------------------- meshes, one per material in each group
S.collection.children.link(city:=bpy.data.collections.new('City')); objs=[]; tris=0
def flush(group,dx=0):
    """Turns what has been collected so far into meshes under one empty, so that the page can show or hide the group."""
    global tris
    e=bpy.data.objects.new(group,None); city.objects.link(e)
    for n,(V,F) in G.items():
        if not F: continue
        me=bpy.data.meshes.new(group+' '+n); me.from_pydata([(v[0]+dx,v[1],v[2]) for v in V],[],F); me.materials.append(M[n]); me.validate(); me.update()
        o=bpy.data.objects.new(me.name,me); city.objects.link(o); o.parent=e; objs.append(o); tris+=sum(len(f)-2 for f in F)
        if n.startswith('CityLeaf'):
            for p in me.polygons: p.use_smooth=True
        V.clear(); F.clear()
    return e
CITY=flush('City',SHIFT)
# ---------------------------------------------------------------- core building, open at the top so the board shows
EDGE=CX1+SHIFT                           # right edge of the city
KX0,KX1,KY0,KY1=-26,20.5,-16.5,19
for m,y,q in(('CityViolet',-.75,.16),('CityOrange',-1.65,.2)): tube(m,(EDGE-.3,y,Z0-.95),(KX0+.1,y,Z0-.95),q,14)   # fibre crossing the first gap
for x in(EDGE-.1,KX0): box('CityMetal',x,-1.2,Z0-1.4,.5,2.2,.9,bottom=True)
tube('CityOrange',(20.4,-1.5,Z0-.95),(27.1,-1.5,Z0-.95),.24,14)                                                    # and the second gap
for x in(20.5,27.0): box('CityMetal',x,-1.5,Z0-1.4,.5,1.4,.9,bottom=True)
plinth(KX0,KX1,KY0,KY1); sheet('CityGrass',KX0+.3,KX1-.3,KY0+.3,KY1-.3,Z0+.0,1.2)
sheet('CityD',-21.2,15.8,-11.2,12.8,Z0+.012,1.1)                       # floor
bx0,bx1,by0,by1=-21.5,16,-11.5,13; bc,bw=(bx0+bx1)/2,bx1-bx0
def wall(x,y,sx,sy,h,m='CityB'): box(m,x,y,Z0,sx,sy,h)
wall(bc,by1,bw+.6,.6,9.6)
for x in(bx0,bx1): wall(x,by1-8,.6,16,5.2); wall(x,(by0+by1-16)/2,.5,by1-16-by0,.9)
for i in range(19): box('CityD',bx0+.8+i*2,by1-.42,Z0,.35,.3,9.6)
for x in(bx0,bx1):
    for y in range(-2,13,2): box('CityD',x-(.42 if x<0 else -.42),y,Z0,.3,.35,5.2)
wall(bc,by0,bw+.5,.5,.9)
for i in range(20): box('CityMetal',bx0+i*bw/19,by0,Z0+.9,.12,.16,1.5)
box('CityMetal',bc,by0,Z0+2.4,bw,.2,.1); poly('CityGlass',[(bx0,by0,Z0+.9),(bx1,by0,Z0+.9),(bx1,by0,Z0+2.4),(bx0,by0,Z0+2.4)])
for x in range(-17,13,4):                                             # plant behind the building
    box('CityMetal',x,15.6,Z0,3.0,2.4,1.7); 
    for q in(-.7,.7): tube('CityDark',(x+q,15.6,Z0+1.7),(x+q,15.6,Z0+1.85),.55,18)
for x in(-24,18.4):
    for y in range(-12,18,4): tree(x,y,1.0,Z0)
for x in range(-22,17,4): tree(x+random.uniform(-.5,.5),-14.2,.8,Z0)
CORE=flush('Core building')
box('CityDark',-13.45,-1.6,Z0,1.5,13.2,.9); box('CityMetal',-13.45,-1.6,Z0+.9,1.3,13.0,.05)   # where the fibres arrive
for i in range(13): box('CityMetal',-14.22,-7.6+i,Z0+.2,.04,.7,.5)
for m,y in(('CityViolet',-.75),('CityOrange',-1.45),('CityOrange',-1.85)): tube(m,(bx0,y,Z0+.14),(-14.15,y,Z0+.14),.1,10)
for x in range(-20,-14,2): box('CityMetal',x,-1.35,Z0+.01,.14,1.7,.05)
RACK=flush('Fibre rack')
# ---------------------------------------------------------------- internet: edge, regional and national halls
plinth(27,96,-24,44); sheet('CityBase',27.2,95.8,-23.8,43.8,Z0,1.7)
def hall(x,y,w,d,h):
    box('CityB',x,y,Z0,w,d,.5); box('CityD',x,y,Z0+.5,w-.5,d-.5,h)
    n=int(w/.8)
    for i in range(n):
        a=x-w/2+.6+i*(w-1.2)/max(1,n-1)
        for q in(-1,1): box('CityB' if i%4 else 'CityWindow',a,y+q*(d/2-.2),Z0+.5,.3,.2,h-.4)
    for i in range(int(d/.8)):
        a=y-d/2+.6+i*.8
        if a<y+d/2-.4:
            for q in(-1,1): box('CityB',x+q*(w/2-.2),a,Z0+.5,.2,.3,h-.4)
    nx,ny=int(w/3),int(d/3)
    for i in range(nx):
        for j in range(ny):
            a,b=x-w/2+w*(i+.5)/nx,y-d/2+d*(j+.5)/ny; box('CityMetal',a,b,Z0+.5+h,2.0,2.0,.7); tube('CityDark',(a,b,Z0+1.2+h),(a,b,Z0+1.32+h),.75,18)
HALLS=[(44,-12,10,8,3.4),(57,7,16,12,4.4),(77,28,26,18,5.4)]
for h in HALLS: hall(*h)
box('CityDark',38.4,-.6,Z0,1.8,8,1.2); box('CityMetal',38.4,-.6,Z0+1.2,1.6,7.8,.06)
for h in HALLS:                                                       # fibre from the junction to each hall
    y0={44:-3.2,57:-2,77:-.8}[h[0]]; xe=h[0]; ye=h[1]-h[3]/2 if h[1]>0 else h[1]+h[3]/2
    tube('CityOrange',(39.2,y0,Z0+.09),(xe,y0,Z0+.09),.09,8); tube('CityOrange',(xe,y0,Z0+.09),(xe,ye,Z0+.09),.09,8)
for x,y in((31,-20),(35,-21),(47,-20),(60,-18),(66,-6),(88,8),(60,24),(48,22),(34,18),(32,28),(56,36),(92,-10),(72,-15),(90,-2),(33,10)): tree(x,y,1.3,Z0)
NET=flush('Internet')
# giant phone: a few bevelled parts
def part(m,loc,size,bev,seg=5):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for k in list(o.users_collection):k.objects.unlink(o)
    city.objects.link(o); o.data.materials.append(M[m])
    if bev: b=o.modifiers.new('B','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='B')
    for p in o.data.polygons:p.use_smooth=True
    o.data.set_sharp_from_angle(angle=.6)
    o.data.transform(Matrix.Translation((-86.5+SHIFT,-17,Z0+7.6))@Matrix.Rotation(-.42,4,'Z')@Matrix.Rotation(-.2,4,'X')@Matrix.Translation(loc)); o.name=o.data.name='Phone '+m; o.parent=CITY; objs.append(o); return o
part('CityDark',(0,0,0),(6.6,.72,13.4),.32); part('CityMetal',(0,.0,0),(6.68,.5,13.48),.22); part('CityDark',(0,-.36,0),(6.1,.06,12.9),.02,2)
part('CityWhite',(0,-.4,5.6),(1.3,.02,.24),0)
for m,z,h,w,x in(('CityOrange',2.6,3.2,5.5,0),('CityWhite',.45,.32,5.5,0),('CityC',-.35,.26,4.0,-.75),('CityC',-.95,.26,4.6,-.45),('CityB',-3.2,2.6,2.6,-1.45),('CityB',-3.2,2.6,2.6,1.45)): part(m,(x,-.4,z),(w,.03,h),0)
o=part('CityWhite',(0,-.43,2.6),(1.2,.02,1.3),0)                     # play triangle: pull the right edge to a point
_T=Matrix.Translation((-86.5+SHIFT,-17,Z0+7.6))@Matrix.Rotation(-.42,4,'Z')@Matrix.Rotation(-.2,4,'X')
for v in o.data.vertices:
    q=_T.inverted()@v.co
    if q.x>0: q.z=2.6
    v.co=_T@q
for p in range(3): part('CityMetal',(-1.1,.42,5.2-p*1.25) if p else (-1.1,.42,5.2),(1.0,.12,1.0),.05)
# ---------------------------------------------------------------- bake soft contact shading into vertex colours
S.world=bpy.data.worlds.new('World'); S.world.use_nodes=True; bg=S.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.8,.87,.95,1); bg.inputs[1].default_value=.6
S.world.light_settings.distance=9
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=48
bpy.ops.object.select_all(action='DESELECT')
for o in objs:
    if o.data.materials[0].name=='CityGlass': continue
    o.data.color_attributes.new('AO','BYTE_COLOR','CORNER'); o.data.color_attributes.active_color_index=0; o.data.color_attributes.render_color_index=0; o.select_set(True)
glass=[o for o in objs if o.data.materials[0].name=='CityGlass']
for o in glass+[RACK]: o.hide_render=True
bpy.context.view_layer.objects.active=objs[0]
S.render.bake.target='VERTEX_COLORS'; bpy.ops.object.bake(type='AO')
for o in glass: o.hide_render=False
import numpy as np
for o in objs:                                                        # soften: full strength is too dirty next to real shadows
    a=o.data.color_attributes.get('AO')
    if a: v=np.empty(len(a.data)*4,'f'); a.data.foreach_get('color',v); v=v.reshape(-1,4); v[:,:3]=.42+.58*v[:,:3]; a.data.foreach_set('color',v.ravel())
for n,m in M.items():                                                 # show the baked shading in Blender too
    if n=='CityGlass': continue
    N,L=m.node_tree.nodes,m.node_tree.links; p=N['Principled BSDF']; a=N.new('ShaderNodeVertexColor'); a.layer_name='AO'; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
    mx.inputs[6].default_value=p.inputs['Base Color'].default_value; L.new(a.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],p.inputs['Base Color'])
print('CITY TRIS',tris,'objects',len(objs),flush=True)
bpy.ops.export_scene.gltf(filepath=BUILD+'/raw-city.glb',export_format='GLB',export_apply=True,export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_active_vertex_color_when_no_material=True)
# ---------------------------------------------------------------- render set-up, with the core board in place
BOARD=HERE+'/core-board.blend'
if os.path.exists(BOARD):
    with bpy.data.libraries.load(BOARD) as (src,dst): dst.collections=[c for c in src.collections if c not in('Set','Radio side','Phone rig')]
    for c in dst.collections: S.collection.children.link(c)
sd=bpy.data.lights.new('Sun','SUN'); sd.energy=4.2; sd.angle=math.radians(2); sd.color=(1,.88,.72); so=bpy.data.objects.new('Sun',sd); S.collection.objects.link(so); so.rotation_euler=Vector((.72,.5,-.62)).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,Z0-5.02)); f=bpy.context.object; fm=bpy.data.materials.new('Floor'); fm.use_nodes=True; fm.node_tree.nodes['Principled BSDF'].inputs[0].default_value=lin('#DDDFDD'); fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95; f.data.materials.append(fm)
def cam(n,loc,tgt,lens):
    cd=bpy.data.cameras.new(n); o=bpy.data.objects.new(n,cd); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cd.lens=lens; cd.clip_end=2000; return o
CAMS=dict(city=cam('City',(-112,-190,128),(-6,-2,-6),45),street=cam('Street',(-115,-58,26),(-73,-4,5),38),mast=cam('Base station',(-77,-26,24),(-59.5,6,13),42),core=cam('Core building',(-26,-54,38),(-2,0,0),40))
S.camera=CAMS['city']; r=S.render; c=S.cycles; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.sample_clamp_indirect=6; c.caustics_reflective=c.caustics_refractive=False
S.view_settings.view_transform='Khronos PBR Neutral'; r.resolution_x,r.resolution_y=1920,1080; r.use_persistent_data=True
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/city.blend')
if len(sys.argv)>1:
    for v in sys.argv[1].split(','):
        S.camera=CAMS[v]; r.resolution_percentage=int(sys.argv[2]); c.samples=int(sys.argv[3]); r.filepath=f'{BUILD}/{sys.argv[4]}_{v}.png'; bpy.ops.render.render(write_still=True); print('DONE',v,flush=True)
