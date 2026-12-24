"""Builds the close-ups: small exhibits that each show one mechanism of the network.
Each exhibit is an empty that appears ('grow') when its place opens. The parts that move are named <place>_<part>;
site/closeups.js moves them. In every exhibit x is right, y is back and z is up.
usage: python closeups.py [preview]"""
import math, os, random, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts import *
random.seed(3); RAISED[0]=False
VIEWS=[]; SHOW=None; ID=''
def exhibit(place,x,y,z,w,d,title,turn=0,dist=8,h=1):
    """A tray with a printed title on its front edge. Its top is at z 0."""
    global SHOW,ID
    ID=place; SHOW=group('Show '+place,None,Matrix.Translation((x,y,z))@Matrix.Rotation(turn,4,'Z'),place); SHOW['grow']=1
    box('Case',0,0,-.12,w,d,.24,.04); box('Metal',0,0,-.02,w-.1,d-.1,.05,.02); box('Chip',0,0,.005,w-.2,d-.2,.03,.01); text('White',title,-w/2+.12,-d/2-.012,-.17,.15)
    VIEWS.append((place,(x,y,z+h),(-.35,-1,.5),dist))
def part(name,x=0,y=0,z=0,rot=None):
    return group(ID+'_'+name,SHOW,Matrix.Translation((x,y,z))@(rot or Matrix()))
def block(m,label,w=.9,h=.62,d=.5,size=.2,sub=None,edge='Violet',lift=0):
    """A labelled block standing on z 0."""
    box(m,0,0,h/2,w,d,h,.04); box(edge,0,-d/2-.004,h-.05,w-.1,.012,.03)
    ink='Ink' if m in('White','Pale') else 'White'; text(ink,label,0,-d/2-.012,lift+(h*.42 if sub else h*.34),size,'CENTER')
    if sub: text('Violet' if ink=='Ink' else 'Pale',sub,0,-d/2-.012,lift+h*.16,size*.6,'CENTER')
def card(m,lines,w,h,size=.13,edge='Violet',ink='Ink',lead=1.55):
    """An upright card with printed lines, its foot at z 0."""
    slab(m,0,h/2,w,h,.06,-.03,.03); slab(edge,0,h-.05,w-.1,.05,.02,-.045,-.02)
    for i,l in enumerate(lines): text(ink,l,-w/2+.1,-.036,h-.12-size-(i*size*lead),size)
# ---- SIM: one secret grows a family of keys
exhibit('keys',-100.2,-24.5,2.2,4.6,1.1,'The secret never leaves the SIM. Each key is made from the one above.',-.42,13,2.6)
box('Case',0,.18,2.65,4.3,.12,5.2,.04)
for i,(n,x,z,m) in enumerate((('K, the secret',0,4.8,'Orange'),('CK and IK',0,4.05,'White'),('K_AUSF',0,3.3,'White'),('K_SEAF, the anchor',0,2.55,'White'),('K_AMF',0,1.8,'White'),('NAS keys',-1.1,1.05,'White'),('K_gNB',1.1,1.05,'White'),('RRC keys',.42,.3,'White'),('User data keys',1.55,.3,'White'))):
    w=2.3 if x==0 else 1.05; part(f'k{i}',x,0,z); slab(m,0,.2,w,.42,.08,-.08,.08); text('White' if m=='Orange' else 'Ink',n,0,-.09,.12,.24 if x==0 else .16,'CENTER')
resume(SHOW)
for x0,z0,x1,z1 in((0,4.8,0,4.47),(0,4.05,0,3.72),(0,3.3,0,2.97),(0,2.55,0,2.22),(0,1.8,-1.1,1.47),(0,1.8,1.1,1.47),(1.1,1.05,.42,.72),(1.1,1.05,1.55,.72)): cyl('Metal',(x0,.02,z0),(x1,.02,z1),.03,8)
# ---- AUSF: two halves of a lock
exhibit('ausf',-14.4,8.2,8.9,3.5,1.2,'Do the two answers match?',0,8,.8)
for n,s,a,b in(('left',-1,'XRES*','expected'),('right',1,'RES*','from phone')):
    part(n,s*.42,0,.05); slab('Violet' if s<0 else 'Orange',0,.5,.8,.98,.1,-.2,.2); text('White',a,0,-.215,.52,.22,'CENTER'); text('White',b,0,-.215,.28,.125,'CENTER')
    cyl('Metal',(-s*.1,0,.98),(-s*.1,0,1.3),.07,12); cyl('Metal',(-s*.1,0,1.3),(-s*.42,0,1.3),.07,12)
    box('Metal',-s*.44,0,.3 if s<0 else .7,.12,.16,.16,.02)
part('ok',0,-.3,1.62); 
cyl('Teal',(0,.02,0),(0,-.06,0),.24,28); box('White',-.07,-.08,-.03,.13,.03,.045,0,Matrix.Rotation(.75,4,'Y')); box('White',.05,-.08,.02,.24,.03,.045,0,Matrix.Rotation(-.85,4,'Y'))
# ---- UDM: the hidden identity, and the challenge it creates
exhibit('udm',-12.2,8.2,8.9,4.0,1.2,'Reveals who it is, then makes a challenge',0,8.5,.8)
part('id',-1.05,.1,.02); card('White',['Subscriber','SUPI','Plan: 5G video'],1.5,1.25,.16)
part('cover',-1.05,0,.02); slab('Violet',0,.52,1.5,1.0,.08,-.05,0); text('White','SUCI',0,-.06,.56,.26,'CENTER'); text('White','hidden identity',0,-.06,.32,.13,'CENTER')
for i,(a,b) in enumerate((('RAND','the question'),('AUTN','proof of network'),('XRES*','expected answer'))): part(f'c{i}',1.05,-.35+i*.3,.02+(2-i)*0); card('Pale' if i!=2 else 'White',[a,b],1.35,.62+i*.42,.14,'Orange' if i==2 else 'Teal')
# ---- PCF: rules are copied and handed over
exhibit('pcf',-5.9,8.2,8.9,4.4,1.2,'A rule is copied and handed to the SMF',0,8.5,.8)
box('Case',-1.05,.3,.75,1.9,.5,1.5,.04)
for i in range(3): box('Metal',-1.05,.02,.12+i*.46,1.8,.4,.03,.01)
for i,n in enumerate(('Who may connect','Video: 300 ms','Voice: 100 ms')): part(f'r{i}',-1.05,-.02,.15+i*.46); slab('White',0,.19,1.66,.34,.05,-.03,.03); text('Ink',n,-.76,-.035,.12,.19)
part('copy',-1.05,-.12,.61); slab('Violet',0,.19,1.66,.34,.05,-.03,.03); text('White','Video: 300 ms',-.76,-.035,.12,.19)
part('smf',1.5,.1,.02); block('Chip','SMF',1.0,.9,.7,.26,'applies it')
# ---- NRF: a directory with a pulse beside each name
exhibit('nrf',0.7,8.2,9.4,4.6,1.2,'Who can help, and who is still awake?',0,9,1.0)
box('Case',.75,.32,1.0,2.9,.12,1.95,.04); NAMES=['AMF 1','AMF 2','SMF 1','SMF 2','UDM 1','UDM 2','PCF 1','PCF 2','AUSF','NSSF','CHF','NEF']
for i,n in enumerate(NAMES):
    x,z=-.18+(i%3)*.93,1.6-(i//3)*.44; part(f'n{i}',x,.24,z); slab('White',0,.15,.86,.34,.05,-.04,.02); text('Ink',n,-.36,-.045,.09,.155)
    part(f'd{i}',x+.31,.2,z+.15); cyl('Teal',(0,0,0),(0,-.05,0),.055,16)
part('ask',-1.65,-.1,.02); block('Chip','AMF',.95,.8,.6,.24,'needs an SMF')
# ---- NSSF: slices share the AMF and part ways behind it
exhibit('nssf',6.3,7.6,8.9,5.6,2.9,'One shared network, several slices',0,10.5,.5)
part('phone',-2.05,0,.02); slab('Case',0,.5,.5,.95,.09,-.05,.05); slab('Orange',0,.62,.38,.35,.04,-.06,-.04)
part('amf',-1.05,0,.02); block('White','AMF',.8,.75,2.1,.22,'shared')
for i,(n,m) in enumerate((('Video','Orange'),('Factory','Teal'),('Meters','Violet'))):
    part(f'l{i}',.75,.85-i*.85,.02); box(m,.25,0,.03,3.1,.5,.03,.01)
    for x,t in((-.35,'SMF'),(.55,'UPF')): box('Chip',x,0,.3,.68,.42,.5,.04); box(m,x,-.216,.5,.6,.012,.03); text('White',t,x,-.222,.24,.17,'CENTER')
    box('White',1.38,0,.3,.8,.1,.5,.03); text('Ink',n,1.38,-.056,.24,.18,'CENTER')
# ---- a service call: request and reply
exhibit('call',-0.6,6.4,3.7,6.0,1.3,'Control functions call each other like web services',0,11,1.1)
part('a',-2.45,.15,.02); block('Chip','AMF',.9,1.0,.7,.26,'asks')
part('b',2.45,.15,.02); block('Chip','SMF',.9,1.0,.7,.26,'answers')
part('req',0,-.1,.12); card('White',['POST /nsmf-pdusession/v1/sm-contexts','Authorization: Bearer (token from the NRF)','{ "pduSessionId": 1,','  "dnn": "internet",','  "sNssai": { "sst": 1 } }'],3.1,1.5,.135)
part('rep',0,.1,.12); card('White',['201 Created','The session record now exists.'],2.1,.8,.15,'Teal')
# ---- GTP-U: the wrapper goes on, travels and comes off
exhibit('rings',-6.2,-9.2,-0.84,6.6,1.5,'The wrapper goes on at the base station and comes off at the UPF',0,11,.9)
part('a',-2.8,.1,.02); block('White','Base station',.95,1.0,.9,.15,None,'Orange'); part('b',2.8,.1,.02); block('Chip','UPF',.95,1.0,.9,.26,None,'Orange')
part('packet',0,-.1,.35); slab('Orange',0,.35,1.5,.62,.12,-.2,.2); text('Ink','From: phone 10.0.0.7',0,-.215,.38,.13,'CENTER'); text('Ink','To: video server',0,-.215,.18,.13,'CENTER')
part('sleeve',0,-.1,.3); slab('Glass',0,.44,2.3,1.25,.2,-.34,.34); slab('Metal',0,.44,2.36,1.31,.22,-.36,-.3,.05); text('Ink','To: UPF',-1.0,-.37,.86,.13); text('Ink','TEID 0x1A2B',-1.0,-.37,-.08,.13); text('Ink','QFI 1',.55,-.37,-.08,.13)
# ---- QoS: how much of the delay budget belongs to the core
exhibit('qos',1.2,-9.2,-0.84,5.4,1.5,'Delay budget from phone to UPF',0,9.5,.8)
box('Case',0,.35,.85,5.0,.12,1.6,.04)
part('total',-2.3,.2,.95); slab('Orange',.5,.2,1,.4,.02,-.08,.08)
part('core',-2.3,.2,.25); slab('Violet',.5,.2,1,.4,.02,-.08,.08)
resume(SHOW); text('White','Whole budget',-2.3,.27,1.45,.16); text('White','Part set aside for the core side',-2.3,.27,.73,.16)
part('ball',-2.3,-.35,.2); cyl('White',(0,.12,0),(0,-.12,0),.14,24)
# ---- a local exit: two UPFs in a chain
exhibit('local',8.2,-9.0,-0.84,6.0,2.6,'A second UPF lets local traffic leave early',0,11.5,.5)
part('gnb',-2.4,.4,.02); block('White','Base station',.95,.8,.7,.15,None,'Orange')
part('near',-.75,.4,.02); block('Chip','UPF',.85,.95,.7,.24,'nearby',lift=.17); part('far',1.0,.4,.02); block('Chip','UPF',.85,.95,.7,.24,'anchor',lift=.17)
part('net',2.45,.4,.02); block('White','Internet',.85,.8,.7,.17,None,'Orange'); part('server',.55,-.85,.02); block('White','Local server',1.05,.55,.45,.16,None,'Teal')
resume(SHOW)
for a,b,m in((-1.95,-1.15,'Metal'),(-.35,.6,'Violet'),(1.4,2.05,'Metal')): cyl(m,(a,.4,.3),(b,.4,.3),.05,10)
cyl('Teal',(-.75,.05,.2),(-.75,-.85,.2),.05,10); cyl('Teal',(-.75,-.85,.2),(.1,-.85,.2),.05,10); text('White','N9',.1,.36,.42,.2,'CENTER')
# ---- SSC modes: what happens to the anchor when the phone travels
exhibit('anchor',9.7,5.6,3.7,4.8,2.2,'The phone travels. What happens to its UPF?',0,10,.6)
for n,x in(('a',-1.3),('b',1.3)):
    part(n,x,.6,.02); block('Chip','UPF '+n.upper(),1.0,1.35,.6,.24,'anchor',lift=.5)
part('road',0,-.55,.03); box('Pale',0,0,0,4.4,.42,.02)
for i in range(9): box('White',-2+i*.5,0,.014,.22,.03,.01)
part('phone',-1.3,-.55,.06); slab('Case',0,.36,.42,.72,.07,-.05,.05); slab('Orange',0,.44,.32,.26,.03,-.06,-.04)
# ---- the radio channel: a floor of time and frequency. The page lays the tiles, because their shape changes
exhibit('air',-59.5,-10.2,2.4,8.8,5.6,'Time runs to the right: 1 millisecond',0,20,.3)
text('White','Frequency runs to the back',-4.27,2.3,.03,.16,'RIGHT',(0,0,-math.pi/2+math.pi))
finish('closeups')
if 'preview' in sys.argv: preview(VIEWS,'cl')
