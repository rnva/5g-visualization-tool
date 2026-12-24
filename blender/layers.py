"""The padlock of the security layer and the map of the coverage layer.
The map is to scale, unlike the city: 1 unit is 100 m, and it shows 8 km by 8 km. Only the mast in the middle is enlarged."""
from parts import *
random.seed(11); RAISED[0]=False
# ---- a padlock, one unit wide
group('Lock')
slab('Teal',0,.36,1,.72,.14,-.18,.18)
slab('White',0,.4,.2,.2,.1,-.2,-.17); box('White',0,-.185,.24,.08,.03,.2)
P=[(-.3,.7)]+[(-.3*math.cos(a*math.pi/10),.95+.3*math.sin(a*math.pi/10)) for a in range(11)]+[(.3,.7)]
for (a,b),(c,d) in zip(P,P[1:]): cyl('Metal',(a,0,b),(c,0,d),.075,12)
# ---- the map
group('Map')
box('Pale',0,0,-.9,84,84,1.2,.3); box('Floor',0,0,-.27,80,80,.1)
river=lambda x:-9+7*math.sin(x/13)+x*.12
for i in range(80):
    x=-39.5+i; box('Water',x,river(x),-.2,1.06,2.6,.06)
parks=[(8,9,5,4),(-14,14,6,5),(-9,-22,7,4),(20,-19,6,6),(25,17,8,6)]
for x,y,w,d in parks: box('Park',x,y,-.2,w,d,.06)
wet=lambda x,y,w,d:any(abs(y-river(x+k*w/2))<1.6+d/2 for k in(-1,0,1))
green=lambda x,y:any(abs(x-a)<w/2+.6 and abs(y-b)<d/2+.6 for a,b,w,d in parks)
def houses(step,near,far,fill,low,high):
    n=int(far/step)
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            x,y=i*step,j*step; r=math.hypot(x,y)
            if max(abs(x),abs(y))>38.5 or not near<=r<far or random.random()>fill or wet(x,y,step,step) or green(x,y): continue
            w,d=step*random.uniform(.6,.8),step*random.uniform(.55,.8); h=random.uniform(low,high); box('Wall',x,y,h/2-.22,w,d,h)
houses(1,1,12,.95,.16,.5); houses(1.5,12,23,.8,.1,.24); houses(2,23,54,.38,.06,.14)
cyl('Case',(0,0,-.2),(0,0,3.2),.11,12); cyl('Case',(0,0,-.2),(0,0,.1),.7,24)
for a in(0,2.094,4.189): box('White',.3*math.sin(a),-.3*math.cos(a),2.8,.3,.3,.9,.05)
for x in range(2): box('Ink' if x else 'White',-32.5+x*5,-37.6,-.18,5,.7,.08)
text('Ink','1 km',-24.5,-38.1,-.19,2,'LEFT',(0,0,0))
finish('layers')
