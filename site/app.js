// The 3D view: one scene from the city down to the rules inside the UPF.
// Places and glossary are in places.js, the step-by-step sequences in sequences.js.
if(!can3d())flat();else{
const {OrbitControls,GLTFLoader,RoomEnvironment}=THREE;
const $=id=>document.getElementById(id);
const make=(tag,text)=>{const e=document.createElement(tag);if(text)e.textContent=text;return e};
const W=([x,y,z])=>new THREE.Vector3(x,z,-y);              // Blender axes to three.js axes
const clamp=THREE.MathUtils.clamp,smooth=k=>k*k*(3-2*k);
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const BG='#e9e8e4',ORANGE='#f26a1b',VIOLET='#6b3fd4';

// ---- the tree of places
for(const id in PLACES){const p=PLACES[id];p.id=id;p.parts=[];p.at=W(p.t);if(p.box){const[a,b,c,d,e,f]=p.box;p.hit=new THREE.Box3(new THREE.Vector3(a,e,-d),new THREE.Vector3(b,f,-c))}}
for(const id in PLACES){const p=PLACES[id];p.up=PLACES[p.up]||null;if(p.up)p.up.parts.push(p)}
const HOME=PLACES.network,CORE=PLACES.core;
const line=p=>p?[...line(p.up),p]:[];                       // a place and everything above it, outermost first
const inCore=p=>line(p).includes(CORE);

// ---- scene
const R=new THREE.WebGLRenderer({canvas:$('view'),antialias:true});
R.setPixelRatio(Math.min(devicePixelRatio,2));R.toneMapping=THREE.NeutralToneMapping;R.toneMappingExposure=.95;
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;
const S=new THREE.Scene();S.background=new THREE.Color(BG);S.fog=new THREE.Fog(BG,100,900);
S.environment=new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(),.03).texture;S.environmentIntensity=.42;
const sun=new THREE.DirectionalLight('#fff0dc',2);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);S.add(sun,sun.target);
const SUN=new THREE.Vector3(-14,17,11).normalize();
const floor=new THREE.Mesh(new THREE.PlaneGeometry(3000,3000),new THREE.ShadowMaterial({opacity:.2}));floor.rotation.x=-Math.PI/2;floor.position.y=-5.92;floor.receiveShadow=true;S.add(floor);
const C=new THREE.PerspectiveCamera(32,1,.3,1500),O=new OrbitControls(C,$('view'));
O.enableDamping=true;O.zoomToCursor=true;O.maxPolarAngle=1.5;O.minDistance=1.6;O.maxDistance=620;
const groups={};                                            // City, Core building, Fibre rack, Internet, board, radio, phone

// ---- where the camera goes
let lens=null,link=-1,tour=-1,kind='all';                      // the open layer, its chosen link, the tour's step, and which traffic to show
let cur=HOME,step=-1,fly=null,play=!still,roaming=false;
const off={x:0,y:0,tx:0,ty:0};                              // keeps the subject centred in the space the panel leaves free
const wide=()=>innerWidth>=900&&innerWidth>innerHeight;
function free(){const w=innerWidth,h=innerHeight,top=64,right=wide()?384:0,bottom=wide()?0:$('panel').offsetHeight+12;
 off.tx=right/2;off.ty=(bottom-top)/2;return{x:(w-right)/w,y:Math.max(.28,(h-top-bottom)/h)}}
const shape=v=>v.tall&&innerWidth<innerHeight?v.tall:v;
function pose(v){const s=shape(v),{x,y}=free(),t=W(s.t),f=Math.tan(C.fov*Math.PI/360),k=v.k?v.k:v===HOME?(s===v?.42:.75):v.up?.72:.56;
 const d=Math.max(s.r/(f*C.aspect*x),s.r*k/(f*y));return{t,d,p:W(s.d).normalize().multiplyScalar(d).add(t)}}
function move(v,now,done){const q=pose(v),far=C.position.distanceTo(q.p)/Math.max(8,Math.min(q.d,C.position.distanceTo(O.target)));
 if(now||still){C.position.copy(q.p);O.target.copy(q.t);off.x=off.tx;off.y=off.ty;fly=null;if(done)done()}
 else fly={v0:C.position.clone().sub(O.target),v1:q.p.clone().sub(q.t),t0:O.target.clone(),t1:q.t,k:0,time:clamp(1.1+far*.12,1.2,2.4),done}}
// The arm shrinks or grows by equal factors, so a flight from the city to a rule inside the UPF feels even.
function travel(dt){fly.k=Math.min(1,fly.k+dt/fly.time);const e=smooth(fly.k),a=fly.v0.length(),b=fly.v1.length(),l=a*Math.pow(b/a,e);
 const m=Math.abs(a-b)<.02*a?e:clamp((a-l)/(a-b),0,1);      // the target moves in step with the zoom, so it stays in view
 O.target.lerpVectors(fly.t0,fly.t1,m);C.position.copy(fly.v0).normalize().lerp(fly.v1.clone().normalize(),e).normalize().multiplyScalar(l).add(O.target);
 if(fly.k===1){const d=fly.done;fly=null;if(d)d()}}

// One shadow map, fitted to what is on screen. The city stands still, so its shadows are drawn once.
function shade(p){const core=step>=0||inCore(p),size=core?25:p===HOME||p.id==='internet'?112:32,c=core?W([-2.5,1,0]):p===HOME||p.id==='internet'?W([-3,0,0]):W(p.t);
 sun.position.copy(SUN).multiplyScalar(size*2.4).add(c);sun.target.position.copy(c);
 Object.assign(sun.shadow.camera,{left:-size,right:size,top:size*.8,bottom:-size*.8,near:1,far:size*5});sun.shadow.camera.updateProjectionMatrix();
 sun.shadow.radius=core?4:2;sun.shadow.normalBias=size*.0022;sun.shadow.bias=-.0004;
 for(const n of['City','Internet'])if(groups[n])groups[n].traverse(o=>{if(o.isMesh)o.castShadow=!core&&o.userData.solid});
 R.shadowMap.autoUpdate=core;R.shadowMap.needsUpdate=true}

const movers=[],open01={},opened=id=>open01[PACKET_ROWS.includes(id)?'phone':id]||0;           // parts that open, and how far each place is open

// ---- moving between places
function go(p,{now,word,guide}={}){if(typeof p==='string')p=PLACES[p];if(!guide)tour=-1;if(lens)unlens();if(step>=0){step=-1;auto=false;hideAll();paint()}only(guide?'tour':'place');const deeper=line(p).length>line(cur).length;settle(p,word);roaming=false;
 if(now)unfold(0);if(!deeper||now)shade(p);move(p,now,()=>shade(p))}
// Makes a place the current one without touching the camera.
function settle(p,word){cur=p;
 $('trail').replaceChildren(...line(p).map(q=>{const b=make('button',q.n);if(q===p)b.setAttribute('aria-current','location');b.onclick=()=>go(q);return b}));$('trail').scrollLeft=9999;
 $('heading').textContent=word?word[0]:p.h;$('text').textContent=word?word[1]:p.s;$('expert').textContent=p.x;$('expert').hidden=!expert||!!word;
 $('enter').hidden=p!==HOME;$('start').hidden=p!==HOME&&p!==CORE;$('start').className=p===CORE?'main':'';$('ride').hidden=p!==HOME;$('actions').hidden=p!==HOME&&p!==CORE;
 let row=p.parts;for(let u=p.up;u&&row.length<3;u=u.up)row=[...new Set([...row,...u.parts])];control(p);
 $('parts').replaceChildren(...row.map(q=>{const b=make('button',q.n);b.id='to-'+q.id;b.setAttribute('aria-pressed',q===p);b.onclick=()=>go(q);return b}));
 pins();show3d()}
// Zooming by hand also moves you in and out of places, once you are close enough or far enough.
const v3=new THREE.Vector3();
function roam(){if(!roaming||fly||step>=0||lens||tour>=0)return;const eye=C.position;let best=null;
 const aside=q=>{v3.copy(q.at).project(C);return Math.hypot(v3.x+off.x/innerWidth*2,v3.y-off.y/innerHeight*2)};      // distance from the middle of the free space
 let near=.7;const look=(list,limit)=>{near=limit;for(const q of list){if(q===cur||eye.distanceTo(q.at)>pose(q).d*1.3)continue;const m=aside(q);if(m<near){near=m;best=q}}};
 look(cur.parts,.7);if(!best&&cur.up)look(cur.up.parts,Math.min(.5,aside(cur)-.25));      // into a part, or across to a neighbour
 if(best){settle(best);shade(best);return}
 if(cur.up){const own=pose(cur).d,out=pose(cur.up).d,d=Math.max(eye.distanceTo(cur.at),eye.distanceTo(O.target));if(d>own*1.3+(out-own)*.4){settle(cur.up);shade(cur)}}}
O.addEventListener('start',()=>{fly=null;roaming=true});

// ---- labels on the model
let tags=[];
function pins(){const list=lens?lensPins():tour>=0?[]:step<0&&!cur.printed?cur.parts:[];
 $('labels').replaceChildren();tags=list.map(p=>{const i=make('i'),b=make('button',p.tag||p.n);b.tabIndex=-1;b.onclick=()=>p.act?p.act():go(p);if(lens==='security'&&!p.bare)b.className='t0';$('labels').append(i,b);return{p,i,b,at:W(p.pin),w:b.offsetWidth}})}
function place(){const w=innerWidth,h=innerHeight,put=[],top=64,right=wide()?w-384:w,bottom=wide()?h:h-$('panel').offsetHeight-12;
 for(const t of tags){v3.copy(t.at).project(C);t.x=(v3.x+1)/2*w;t.y=(1-v3.y)/2*h;t.ok=v3.z<1&&t.x>0&&t.x<right&&t.y>0&&t.y<bottom+10}
 for(const t of[...tags].sort((a,b)=>b.y-a.y)){t.b.hidden=t.i.hidden=!t.ok;if(!t.ok)continue;
  const x=clamp(t.x-t.w/2,6,right-t.w-6);let y=t.y-62;for(let again=true,n=0;again&&n<20;n++){again=false;for(const q of put)if(x<q.x+q.w+5&&q.x<x+t.w+5&&y<q.y+39&&q.y<y+39){y=q.y-39;again=true}}
  if(y<top){y=top;if(put.some(q=>x<q.x+q.w+5&&q.x<x+t.w+5&&y<q.y+39&&q.y<y+39)){t.b.hidden=t.i.hidden=true;continue}}
  put.push({x,y,w:t.w});t.b.style.transform=`translate(${x}px,${y}px)`;const a=x+t.w/2,b=y+34,l=Math.hypot(t.x-a,t.y-b);t.i.style.height=l+'px';t.i.style.transform=`translate(${a-1}px,${b}px) rotate(${Math.atan2(t.x-a,t.y-b)*-1}rad)`}}
// Clicking a part opens it.
const ray=new THREE.Raycaster(),pt=new THREE.Vector2();let down=null;
function under(e){if(step>=0||lens||tour>=0)return null;pt.set(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2);ray.setFromCamera(pt,C);let best=null,near=1e9;
 for(const q of cur.parts.length?cur.parts:cur.up.parts){if(q!==cur&&ray.ray.intersectBox(q.hit,v3)){const d=v3.distanceTo(C.position);if(d<near){near=d;best=q}}}return best}
$('view').addEventListener('pointerdown',e=>{lensMenu(false);down={x:e.clientX,y:e.clientY,t:e.timeStamp}});
$('view').addEventListener('pointerup',e=>{if(down&&Math.hypot(e.clientX-down.x,e.clientY-down.y)<7&&e.timeStamp-down.t<450){const q=under(e);if(q)go(q)}down=null});
$('view').addEventListener('pointermove',e=>{if(e.pointerType==='mouse'&&!e.buttons)$('view').classList.toggle('on',!!under(e))});

// ---- traffic between the phone, the mast, the core and the internet
const path=(p,k=.08)=>new THREE.CatmullRomCurve3(p.map(W),false,'catmullrom',k);
const air=y=>[[-92.4,-17.7,11],[-82,-9+y,19.5],[-70,1+y,20.5],[-60.4,6.4,17]];
const ground=(x,y)=>[[-59.5,7.2,17],[-59.5,7.2,9.3],[-59.5+x,3.3,9.2],[-59.5+x,3.2,-.4],[-59.5+x,.1,-.5],[-59.5+x,y,-1.7],[-58,y,-1.85],[-32,y,-1.85],[-25.6,y,-1.85]];
const inside=(y,z=-.62)=>[[-21.3,y,z],[-14.3,y,z]];
const web=[[[39.4,-2,-.6],[56.9,-2,-.6],[57,1,-.6]],[[39.4,-.8,-.6],[76.9,-.8,-.6],[77,19,-.6]],[[39.4,-3.2,-.6],[43.9,-3.2,-.6],[44,-8,-.6]]];
const gap2=y=>[[20.6,y,-1.85],[27,y,-1.85]];
const routes=[];
const route=(p,kind,every,speed,back)=>{const c=path(p),l=c.getLength();routes.push({c,l,kind,n:Math.max(1,Math.round(l/every)),speed,back})};
route(air(0),0,5,9,true);route(air(2),0,14,9);route(air(-2),1,16,11);
route(ground(0,-1.45),0,5,9,true);route(ground(.35,-1.85),0,13,9);route(ground(-.35,-.75),1,15,11);
route(inside(-1.45),0,3.5,6,true);route(inside(-1.85),0,7,6);route(inside(-.75),1,7,7);
route(gap2(-1.5),0,3.2,6,true);web.forEach((w,i)=>route(w,0,i?6:4,8,true));
const count=k=>routes.reduce((a,r)=>a+(r.kind===k?r.n:0),0);
const capsule=new THREE.CapsuleGeometry(.34,.9,6,14);capsule.rotateX(Math.PI/2);
const flow=[[capsule,ORANGE,.35],[new THREE.OctahedronGeometry(.5),VIOLET,.9]].map(([g,c,e],k)=>{const m=new THREE.InstancedMesh(g,new THREE.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:e,roughness:.4}),count(k));m.frustumCulled=false;S.add(m);return m});
const beam=new THREE.Mesh(new THREE.ConeGeometry(5.2,1,40,1,true),new THREE.MeshBasicMaterial({color:'#ff9a55',transparent:true,opacity:.08,depthWrite:false,side:THREE.DoubleSide,fog:false}));
{const a=W([-60.4,6.4,17]),b=W([-93.2,-17.2,7.5]),l=a.distanceTo(b);beam.scale.y=l;beam.position.copy(a).lerp(b,.5);beam.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),a.clone().sub(b).normalize());S.add(beam)}
const rippleGeo=new THREE.TorusGeometry(1,.035,8,72);
const ripples=[0,1,2].map(i=>{const m=new THREE.Mesh(rippleGeo,new THREE.MeshBasicMaterial({color:VIOLET,transparent:true,depthWrite:false}));m.rotation.x=Math.PI/2;m.position.copy(W([-59.5,7.2,17]));m.userData.k=i/3;S.add(m);return m});
// The board beside the phone that shows how a packet changes in five steps. It is built in packet.js, and a cord joins it to the modem.
const pack=packetStage(THREE),packed=new THREE.Group();let told=-1;
// Narrow beams that take turns, as when the panel searches for phones.
const beams=[...Array(8)].map((_,i)=>{const g=new THREE.ConeGeometry(.75,9,24,1,true);g.translate(0,-4.5,0);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:'#ff8a3c',transparent:true,depthWrite:false,side:THREE.DoubleSide,fog:false})),a=(i-3.5)*.23;
 m.position.copy(W([-59.5,3.45,17.1]));m.quaternion.setFromUnitVectors(new THREE.Vector3(0,-1,0),W([Math.sin(a),-Math.cos(a),-.22]).normalize());m.visible=false;S.add(m);return m});
function insides(dt=0){const deep=step<0&&line(cur).includes(PLACES.phone)&&opened('phone')>.6,own=deep&&!!CLOSEUPS[cur.id]&&!stages[cur.id];
 packed.visible=deep&&opened('phone')>.95;let now=-1;
 if(deep){if(dt&&play&&!CLOSEUPS[cur.id]?.tick)since+=dt*(tour>=0?2:1);now=pack.tick(cur.id,since,option,still)}
 now=cur.id==='layers'&&tour<0&&deep?now:-1;if(now!==told||own){told=now;$('now').hidden=now<0;if(now>=0)$('now').textContent=PACKET_NOW[now]}
 const sweep=step<0&&cur.id==='antenna';beams.forEach((m,i)=>{m.visible=sweep&&opened('base')>.6;m.material.opacity=still?.14:.05+.4*Math.max(0,1-Math.abs((time*1.6%9)-i-.5))});
 const outside=step<0&&(!cur.up||cur.up===HOME)&&kind!=='data';beam.visible=outside;for(const m of ripples)m.visible=outside}
// ---- close-ups: exhibits that show one mechanism. What each one does is in closeups.js.
const bits={},stages={};let option=0,since=0;
function control(p){const c=CLOSEUPS[p.id];option=since=0;$('try').hidden=!c?.options;if(!c?.options)return;$('trylabel').textContent=c.label;
 const pick=k=>{option=k;since=0;[...$('options').children].forEach((b,i)=>b.setAttribute('aria-pressed',i===k));$('readout').textContent=c.options[k][1]};
 $('options').replaceChildren(...c.options.map((o,k)=>{const b=make('button',o[0]);b.onclick=()=>pick(k);return b}));pick(0)}
const balls=[0,1,2,3].map(()=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.13,20,14),new THREE.MeshStandardMaterial({roughness:.4}));m.visible=false;return m});
const cords=[0,1].map(()=>{const m=new THREE.Mesh(new THREE.CylinderGeometry(.05,.05,1,12),new THREE.MeshStandardMaterial({color:ORANGE,emissive:ORANGE,emissiveIntensity:.4}));m.visible=false;return m});
const tiles=new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1),new THREE.MeshStandardMaterial({roughness:.5}),16);tiles.visible=false;tiles.frustumCulled=false;const tint=new THREE.Color();
const kit={ease:k=>smooth(clamp(k,0,1)),
 shift(n,x=0,y=0,z=0){const b=bits[n];b.o.position.copy(b.at).add(W([x,y,z]))},
 show(n,on){bits[n].o.visible=!!on},
 grow(n,k){bits[n].o.visible=k>.01;bits[n].o.scale.setScalar(Math.max(.01,k))},
 wide(n,k){bits[n].o.scale.x=Math.max(.004,k)},
 dim(n,on){bits[n].o.traverse(o=>{if(!o.isMesh)return;if(!o.userData.own){o.userData.own=1;o.material=o.material.clone();o.userData.c=o.material.color.clone();o.userData.e=o.material.emissiveIntensity}o.material.color.copy(o.userData.c).multiplyScalar(on?.22:1);o.material.emissiveIntensity=on?0:o.userData.e})},
 ball(i,x,y,z,c=ORANGE,on=true){const b=balls[i];b.visible=on;b.position.copy(W([x,y,z]));b.material.color.set(c);b.material.emissive.set(c);b.material.emissiveIntensity=.4},
 cord(i,a,b,on=true){const m=cords[i],p=W(a),q=W(b);m.visible=on;m.position.copy(p).lerp(q,.5);m.scale.y=p.distanceTo(q);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),q.sub(p).normalize())},
 tile(i,x,y,z,w,d,h,c){M4.compose(W([x,y,z]),Q.identity(),one.set(w,h,d));tiles.setMatrixAt(i,M4);tiles.setColorAt(i,tint.set(c));tiles.visible=true;tiles.instanceMatrix.needsUpdate=tiles.instanceColor.needsUpdate=true}};
function closeup(dt){for(const m of[...balls,...cords,tiles])m.visible=false;const c=step<0&&CLOSEUPS[cur.id],stage=stages[cur.id];if(!c||!stage||opened(cur.id)<.5)return;
 if(balls[0].parent!==stage)stage.add(...balls,...cords,tiles);if(play)since+=dt;c.tick(kit,still?c.rest:since,option)}
let time=0;const M4=new THREE.Matrix4(),Q=new THREE.Quaternion(),one=new THREE.Vector3(),fwd=new THREE.Vector3(0,0,1),dir=new THREE.Vector3(),pos=new THREE.Vector3();
function traffic(dt){time+=dt;const n=[0,0],far=C.position.distanceTo(O.target),big=clamp(far/75,cur.id==='fibre'?.85:.32,2.1)      // wider than the fibre, so that you see them pass
;
 for(const r of routes)for(let i=0;i<r.n;i++){let u=(time*r.speed/r.l+i/r.n)%1;const end=Math.min(1,Math.min(u,1-u)*r.l*.6);if(r.back)u=1-u;
  r.c.getPointAt(u,pos);r.c.getTangentAt(u,dir);if(r.kind)Q.setFromAxisAngle(one.set(0,1,0),time*2);else Q.setFromUnitVectors(fwd,dir);
  M4.compose(pos,Q,one.setScalar(big*end));flow[r.kind].setMatrixAt(n[r.kind]++,M4)}
 flow.forEach(m=>m.instanceMatrix.needsUpdate=true);
 ripples.forEach(m=>{const k=(time*.28+m.userData.k)%1;m.scale.setScalar(1.5+k*9);m.material.opacity=.55*(1-k)})}
// What is worth drawing at this level.
function show3d(){const seq=step>=0,core=seq||inCore(cur);
 if(groups['Fibre rack'])groups['Fibre rack'].visible=!seq;if(groups.radio)groups.radio.visible=seq;if(groups.phone)groups.phone.visible=seq;
 for(const m of[...flow,beam,...ripples])m.visible=!seq&&!(core&&cur!==CORE);if(kind==='sig')flow[0].visible=false;if(kind==='data')flow[1].visible=false;insides();if(seq)return;paint()}

// ---- models
async function model(name){const text=atob(window[name]);window[name]=null;const a=new Uint8Array(text.length);for(let i=0;i<a.length;i++)a[i]=text.charCodeAt(i);
 return new GLTFLoader().parseAsync(await new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),'')}
// Parts that open as you come closer. How far each one moves is set in Blender (see blender/insides.py).
function unfold(dt){let moved=false;for(const id of new Set(movers.map(m=>m.place))){const want=step<0&&line(cur).includes(PLACES[id])?1:0,was=opened(id);if(was===want)continue;moved=true;open01[id]=still||dt===0?want:clamp(was+Math.sign(want-was)*dt/1.3,0,1)}
 if(!moved)return;for(const m of movers){const k=smooth(opened(m.place));if(m.by)m.o.position.copy(m.at).addScaledVector(m.by,k);if(m.turn)m.o.rotation.y=m.turn*k;if(m.grow){m.o.visible=k>0;m.o.scale.setScalar(Math.max(.001,k))}}
 if(!R.shadowMap.autoUpdate)R.shadowMap.needsUpdate=true}
const cityReady=Promise.all(['CITY','INSIDES','EXHIBITS'].map(model)).then(([g,inner,shows])=>{
 shows.scene.traverse(o=>{const m=/^([a-z]+)_(\w+)$/.exec(o.name);if(m&&!o.isMesh&&CLOSEUPS[m[1]])bits[o.name]={o,at:o.position.clone()};if(/^Show_/.test(o.name))stages[o.name.slice(5)]=o});inner.scene.add(shows.scene);
 inner.scene.traverse(o=>{const u=o.userData;if(u.place)movers.push({o,place:u.place,at:o.position.clone(),by:u.open&&W(u.open),turn:u.turn,grow:u.grow});if(u.grow){o.visible=false;o.scale.setScalar(.001)}
  if(!o.isMesh)return;const glass=o.material.name==='InGlass';if(glass)Object.assign(o.material,{transparent:true,opacity:.34,depthWrite:false});o.castShadow=o.receiveShadow=!glass});S.add(inner.scene);
 // packet.js takes the place of the plain shelf in the Blender scene
 {const i=movers.findIndex(m=>/^Phone.layers$/.test(m.o.name)),shelf=movers[i];pack.root.quaternion.copy(shelf.o.quaternion);pack.root.position.set(-.5,0,1.3).applyQuaternion(pack.root.quaternion).add(shelf.o.position);shelf.o.visible=false;movers[i]={...shelf,o:pack.root};S.add(pack.root,packed);
  pack.root.updateMatrixWorld();const a=W(PLACES.modem.t).add(W([.85,-.4,0])),b=new THREE.Vector3(...pack.door).applyMatrix4(pack.root.matrixWorld),mid=a.clone().lerp(b,.5);mid.y+=.9;mid.add(new THREE.Vector3(-.5,0,.8));
  packed.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([a,mid,b]),40,.07,8),new THREE.MeshStandardMaterial({color:ORANGE,emissive:ORANGE,emissiveIntensity:.35,roughness:.4})))}
 for(const e of[...g.scene.children]){groups[e.name.replace(/_/g,' ')]=e;
  e.traverse(o=>{if(!o.isMesh)return;const m=o.material,glass=m.name==='CityGlass';if(glass)Object.assign(m,{transparent:true,opacity:.2,depthWrite:false,roughness:.05});if(m.name==='CityWindow')m.envMapIntensity=1.7;
   o.userData.solid=!glass;o.castShadow=o.receiveShadow=!glass});S.add(e)}
 unfold(0);$('load').remove();show3d();shade(cur);window.cityUp=true});
const edge=new THREE.LineBasicMaterial({color:'#dfe8ee',transparent:true,opacity:.34,depthWrite:false});
let mix=null;
window.boardReady=async()=>{const[board,phone,radio]=await Promise.all(['CORE_BOARD','PHONE','RADIO'].map(model));await cityReady;
 for(const g of[board.scene,phone.scene,radio.scene])g.traverse(o=>{if(!o.isMesh)return;const m=o.material,n=m.name,glass=/^(Glass|FrostedGlass)$/.test(n),sleeve=n==='TunnelSleeve';
  if((glass||sleeve)&&!m.userData.done){m.userData.done=1;Object.assign(m,{transmission:0,transparent:true,depthWrite:false,opacity:glass?.13:.3,roughness:.06,envMapIntensity:2.2,side:THREE.FrontSide});if(sleeve)m.color.set('#ff9a55')}
  if(/^(LaneUp|LaneDown|RuleStrip)$/.test(n)&&!mats[n]){mats[n]=m;m.userData.c=m.color.clone();m.userData.e=m.emissive.clone()}
  if(n==='SignallingGlass')m.transmission=0;if(n==='UserData')m.emissiveIntensity=.25;if(n==='Ceramic')m.color.set('#cfd0ce');
  if(glass){o.add(new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry,14),edge));o.renderOrder=2}
  o.castShadow=o.receiveShadow=!glass&&!sleeve});
 groups.board=board.scene;groups.phone=phone.scene;groups.radio=radio.scene;S.add(board.scene,phone.scene,radio.scene);
 board.scene.traverse(o=>{const n=o.name;if(/^Signalling_message/.test(n))parts.msg.push(o);else if(/^(Packet|GTP-U_sleeve)_-1/.test(n))parts.up.push(o);else if(/^(Packet|GTP-U_sleeve)_1/.test(n))parts.down.push(o);else if(/^Session_card_4/.test(n))parts.card.push(o);else if(/^AMF_moving/.test(n))parts.tile.push(o)});
 if(board.animations[0]){mix=new THREE.AnimationMixer(board.scene);mix.clipAction(board.animations[0]).play();mix.update(.8)}
 show3d();if(step>=0)paint();shade(cur);window.ready=true};

// ---- step-by-step sequences; their content is in sequences.js
const at={phone:[-18.2,.5,.02,2.5,2.5],gnb:[-13.7,.5,.03,2.3,6.3],gnb2:[-13.7,-7.5,.03,2.3,6.3],amf:[-4.2,3,3.52,3.95,3.05],smf:[.6,3,3.52,3.95,3.05],upf:[1.5,-1.5,.02,5.3,3.1],ausf:[-6.2,7.1,4.77,1.4,1.25],udm:[-4.8,7.1,4.77,1.4,1.25],pcf:[-1.6,7.1,4.77,1.4,1.25]};
const parts={msg:[],up:[],down:[],card:[],tile:[]},mats={};
const own=(geo,o)=>{const m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({roughness:.35,...o}));m.visible=false;S.add(m);return m};
const pill=(r,l)=>{const g=new THREE.CapsuleGeometry(r,l,8,24);g.rotateX(Math.PI/2);return g};
const glowing={color:'#ee5a0c',emissive:'#ee5a0c',emissiveIntensity:.35};
const sig=own(new THREE.OctahedronGeometry(.3),{color:'#8a63f0',emissive:VIOLET,emissiveIntensity:1.1});
const marker=own(new THREE.BoxGeometry(.42,.42,.42),{color:'#fff4ea',emissive:ORANGE,emissiveIntensity:.5});
const data=own(pill(.2,.5),glowing);
const sleeve=new THREE.Mesh(pill(.34,.62),new THREE.MeshStandardMaterial({color:'#ffa766',transparent:true,opacity:.38,depthWrite:false,roughness:.1}));data.add(sleeve);
const held=own(pill(.2,.5),glowing);held.position.copy(W([.9,-1.08,.7]));held.rotation.y=Math.PI/2;
const waves=[[-13.7,.5],[-13.7,-7.5]].flatMap(p=>[0,1].map(k=>{const m=new THREE.Mesh(new THREE.TorusGeometry(1,.05,8,64),new THREE.MeshBasicMaterial({color:'#8a63f0',transparent:true}));m.rotation.x=Math.PI/2;m.position.copy(W([...p,3.1]));m.userData.k=k/2;m.visible=false;S.add(m);return m}));
const tail=[1,2,3,4,5].map(i=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.11-.012*i,12,8),new THREE.MeshBasicMaterial({transparent:true,opacity:.7-.11*i}));m.visible=false;S.add(m);return m});
const tubes=[1,2].map(k=>{const m=new THREE.Mesh(new THREE.TubeGeometry(path(TUNNELS[k],.12),160,.17,10),new THREE.MeshBasicMaterial({color:'#ff8a3c',transparent:true,opacity:.42,depthWrite:false}));m.visible=false;S.add(m);return m});
const glow=['#8a63f0','#14b8a6'].map(c=>new THREE.MeshBasicMaterial({color:c,transparent:true})),rings={};
for(const k in at){const[x,y,z,w,h]=at[k],g=new THREE.Group();for(const[a,b,c,d]of[[0,h/2,w+.1,.1],[0,-h/2,w+.1,.1],[w/2,0,.1,h],[-w/2,0,.1,h]]){const m=new THREE.Mesh(new THREE.BoxGeometry(c,.06,d),glow[0]);m.position.set(a,0,b);g.add(m)}g.position.copy(W([x,y,z+.04]));g.visible=false;S.add(g);rings[k]=g}
const BOARDS=[...SEQUENCES,TOUR_BOARD];BOARDS.forEach(q=>q.steps.forEach(s=>s.c=s.m.map(m=>path(m[0],.12))));
const DUR=2.2;let STEPS=SEQUENCES[0].steps,seq=0,clock=0,auto=false,expert=false,slide=0,slideTo=0;
SEQUENCES.forEach((q,i)=>{const b=make('button');b.id='seq-'+q.id;b.append(make('b',q.n),q.q);b.onclick=()=>begin(i);$('list').append(b)});
function lit(n,on){const m=mats[n];if(!m)return;m.color.copy(m.userData.c);m.emissive.copy(m.userData.e);if(!on){m.color.set('#3a3c41');m.emissive.set(0)}}
// The board's state at this moment: every earlier step's changes, then this step's.
function state(){const z={...BOARDS[seq].start};for(let i=0;i<=step;i++){const s=STEPS[i];Object.assign(z,s.s);if(s.late&&(i<step||still||clock>s.after*DUR))Object.assign(z,s.late)}return z}
function paint(){const q=step>=0,z=q?state():{laneU:kind!=='sig',laneD:kind!=='sig',rules:1,card:1,pU:kind!=='sig',pD:kind!=='sig',tile:1},each=(k,v)=>parts[k].forEach(o=>o.visible=!!v);
 each('msg',!q&&kind!=='data');each('up',z.pU);each('down',z.pD);each('card',z.card);each('tile',z.tile);lit('LaneUp',z.laneU);lit('LaneDown',z.laneD);lit('RuleStrip',z.rules);
 held.visible=!!z.held;waves.forEach(m=>m.visible=!!z.page);tubes.forEach((m,i)=>m.visible=z.tun===i+1);
 const y=z.at?8:0;if(still||!q)slide=y;if(groups.phone)groups.phone.position.z=slide;rings.phone.position.z=-.5+slide;slideTo=y;
 for(const k in rings){const s=STEPS[step],g=rings[k];g.visible=q&&(s.on.includes(k)||!!s.ok&&s.ok.includes(k));if(g.visible)g.children.forEach(m=>m.material=glow[s.ok&&s.ok.includes(k)?1:0])}}
function show(){const s=STEPS[step],D=BOARDS[seq];if(tour>=0)return;$('count').textContent=D.n+', step '+(step+1)+' of '+STEPS.length;$('st').textContent=s.t;$('sp').textContent=s.p;[...$('progress').children].forEach((b,i)=>b.className=i<=step?'on':'');
 $('sx').hidden=!expert;$('sx').replaceChildren(...['Message','Link','Protocol','Source'].flatMap((n,i)=>[make('dt',n),make('dd',i===3?D.src:s.x[i])]));
 $('back').disabled=step===0;$('next').textContent=step===STEPS.length-1?'Finish':'Next';$('auto').textContent=auto?'Pause':'Play all';$('auto').setAttribute('aria-pressed',auto);$('seqmore').setAttribute('aria-pressed',expert)}
function only(id){lensMenu(false);for(const k of['place','menu','seq','lens','tour'])$(k).hidden=k!==id}
function begin(i,now){if(lens)unlens();tour=-1;seq=i;STEPS=BOARDS[i].steps;slide=0;$('progress').style.gridTemplateColumns='repeat('+STEPS.length+',minmax(0,1fr))';$('progress').replaceChildren(...STEPS.map(()=>make('i')));open(0,now)}
function open(i,now){const first=step<0;step=i;clock=0;if(!still&&!play){play=true;playing()}only(tour>=0?'tour':'seq');show();if(first){settle(CORE);shade(CORE)}paint();move(STEPS[i].v,now)}
function hideAll(){for(const m of[sig,marker,data,...tail])m.visible=false}
function shut(menu){go(CORE);if(menu)list(true);else $('start').focus()}
function list(on){if(on&&lens)unlens();tour=-1;only(on?'menu':'place');move(cur);if(on)$('list').children[seq].focus();else if(!$('start').hidden)$('start').focus()}
const ahead=new THREE.Vector3();
function run(dt){clock+=dt;const s=STEPS[step],n=s.c.length,total=Math.max(1,n)*DUR;glow.forEach(g=>g.opacity=still?1:.65+.35*Math.sin(clock*4));
 slide+=(slideTo-slide)*Math.min(1,dt*3);hideAll();paint();
 waves.forEach(m=>{const k=still?.4+m.userData.k/2:(clock*.55+m.userData.k)%1;m.scale.setScalar(.6+k*4.4);m.material.opacity=.9*(1-k)});
 if(n){const T=still?n*DUR-.01:clock%(total+1.2),k=Math.min(n-1,Math.floor(T/DUR)),u=Math.min(1,(T-k*DUR)/(DUR*.88)),e=smooth(u),kind=s.m[k][1]||'sig',o=kind==='sig'?sig:kind==='marker'?marker:data;
  if(T<total){o.visible=true;sleeve.visible=kind==='tunnel';s.c[k].getPointAt(e,o.position);if(o===data)o.lookAt(s.c[k].getTangentAt(e,ahead).add(o.position));else o.rotation.y=clock*2;
   tail.forEach((t,i)=>{const v=e-(i+1)*.028;t.visible=v>0&&u<1;t.material.color.set(kind==='sig'?'#8a63f0':ORANGE);if(t.visible)s.c[k].getPointAt(v,t.position)})}}
 if(auto&&clock>total+4.5){if(step<STEPS.length-1)open(step+1);else{auto=false;show()}}}

// ---- layers; their content is in layers.js
const locks=[],sleeves=[],discs=[];let map=null,from=null,edgeSet=0;const kept=new Map();
const layersReady=model('LAYERS_3D').then(g=>{const lock=g.scene.getObjectByName('Lock');map=g.scene.getObjectByName('Map');map.position.y=-5;map.visible=false;map.traverse(o=>o.castShadow=o.receiveShadow=!!o.isMesh);S.add(map);
 for(const p of LENS.security.locks){const l=lock.clone();l.position.copy(W(p));l.visible=false;S.add(l);locks.push(l)}
 for(const l of LENS.security.links){const m=new THREE.Mesh(new THREE.TubeGeometry(path(l.path,.06),220,l.w,18),new THREE.MeshBasicMaterial({color:l.bare?'#c9ccd1':'#1fd0bd',transparent:true,depthWrite:false,fog:false}));m.visible=false;S.add(m);sleeves.push(m)}
 for(const b of LENS.coverage.bands){const d=new THREE.Group(),flat=new THREE.Mesh(new THREE.CircleGeometry(1,128),new THREE.MeshBasicMaterial({color:b.c,transparent:true,opacity:.3,depthWrite:false})),rim=new THREE.Mesh(new THREE.RingGeometry(.985,1,160),new THREE.MeshBasicMaterial({color:b.c,side:THREE.DoubleSide}));
  d.add(flat,rim);d.rotation.x=-Math.PI/2;d.position.y=.42+.04*discs.length;d.scale.setScalar(b.km[0]*10);map.add(d);discs.push(d)}});
const L=()=>LENS[lens];
function lensPins(){if(lens==='security')return L().links.map((l,i)=>({n:l.n,pin:l.pin,bare:l.bare,act:()=>pickLink(i)})).filter((l,i)=>link<0?!L().links[i].core:i===link);
 return L().bands.map((b,i)=>{const r=b.km[edgeSet]*10,a=[-1.15,.62,1.65][i];return{n:reach(b.km[edgeSet])+', '+b.n.split(', ')[1],pin:[r*Math.sin(a),r*Math.cos(a),-4.5],act(){}}})}
const reach=km=>km<1?Math.round(km*1000)+' m':km+' km',rate=m=>m>=1000?(m/1000).toFixed(2)+' Gbit/s':Math.round(m)+' Mbit/s';
async function openLens(name){await layersReady;if(tour>=0||step>=0)go(cur,{now:true});if(lens)unlens();from=cur;kind='all';settle(HOME);lens=name;link=-1;roaming=false;lensMenu(false);only('lens');const l=L();
 $('lh').textContent=l.h;$('ls').textContent=l.s;$('links').hidden=!l.links;$('link').hidden=true;$('reach').hidden=!l.bands;$('lx').hidden=!l.x;$('lx').open=expert;$('lx').lastElementChild.textContent=l.x||'';
 if(l.links)$('links').replaceChildren(...l.links.map((k,i)=>{const b=make('button',k.n);b.id='link-'+k.id;b.setAttribute('aria-pressed',false);b.onclick=()=>pickLink(i===link?-1:i);return b}));
 if(l.bands){$('edges').replaceChildren(...l.edge.map((e,i)=>{const b=make('button',e[0]);b.title=e[1];b.onclick=()=>{edgeSet=i;bandTable();pins()};return b}));edgeSet=0;$('users').value=1;bandTable();for(const c of S.children)kept.set(c,c.visible)}
 mood(name==='security');shade(HOME);if(l.bands)Object.assign(sun.shadow.camera,{left:-60,right:60,top:60,bottom:-60}),sun.shadow.camera.updateProjectionMatrix();pins();move(l.v,l.bands?true:false);lensTick(0);$('closelens').focus({preventScroll:true})}
function mood(dark){S.background.set(dark?'#262b33':BG);S.fog.color.copy(S.background);sun.intensity=dark?.5:2;S.environmentIntensity=dark?.13:.42;R.shadowMap.needsUpdate=true}
function pickLink(i){link=i;const l=L().links[i];[...$('links').children].forEach((b,k)=>b.setAttribute('aria-pressed',k===i));$('link').hidden=$('lx').hidden=!l;$('ls').hidden=!!l;if(l){$('link').classList.toggle('bare',!!l.bare);$('lk').textContent=l.k;$('lt').textContent=l.s;$('lx').lastElementChild.textContent=l.x}shade(l?.core?CORE:HOME);pins();move(l?l.v:L().v)}
function bandTable(){const n=+$('users').value;$('many').textContent=n;[...$('edges').children].forEach((b,i)=>b.setAttribute('aria-pressed',i===edgeSet));
 $('bands').replaceChildren(...L().bands.map(b=>{const r=make('tr'),a=make('td'),dot=make('i');dot.style.background=b.c;a.append(dot,b.n,make('small',b.a));r.append(a,make('td',reach(b.km[edgeSet])),make('td',rate(b.peak/n)));return r}))}
$('users').oninput=bandTable;
// Leaves the layer and puts the model back as it was. The caller decides where to go next.
function unlens(){const was=lens;lens=null;link=-1;$('ls').hidden=false;mood(false);for(const m of[...locks,...sleeves])m.visible=false;if(was==='coverage'){for(const[c,v]of kept)c.visible=v;kept.clear();map.visible=false}}
function closeLens(){const back=from,now=lens==='coverage';go(back,{now});$('lenses').focus()}
function lensTick(){if(!lens)return;if(lens==='coverage'){for(const c of S.children)c.visible=c===map||c===sun||c===sun.target;discs.forEach((d,i)=>{const w=L().bands[i].km[edgeSet]*10;d.scale.setScalar(still?w:d.scale.x+(w-d.scale.x)*.15)});return}
 const far=C.position.distanceTo(O.target);locks.forEach((l,i)=>{l.visible=true;l.scale.setScalar(clamp(far/26,.7,7));l.rotation.y=Math.atan2(C.position.x-l.position.x,C.position.z-l.position.z);l.position.y=W(L().locks[i]).y+(still?0:Math.sin(time*1.6+i)*.12*l.scale.x)});
 sleeves.forEach((m,i)=>{m.visible=true;const bare=L().links[i].bare;m.material.depthTest=i!==link||!!L().links[i].core;m.material.opacity=link<0?(bare?.16:.42):i===link?(bare?.3:.6):.07})}
function lensMenu(on){$('lensmenu').hidden=!on;$('lenses').setAttribute('aria-expanded',on);if(!on)return;const row=(id,n,q,now,f)=>{const b=make('button');b.id='lens-'+id;b.append(make('b',n),q);b.setAttribute('aria-pressed',now);b.onclick=f;return b};
 $('lensmenu').replaceChildren(...LENS.traffic.map(([k,n,q])=>row(k,n,q,!lens&&kind===k,()=>{if(lens||tour>=0||step>=0)go(lens?from:CORE);else if(line(cur).length>2)go(inCore(cur)?CORE:HOME);kind=k;lensMenu(false);show3d();$('lenses').focus()})),...['security','coverage'].map(k=>row(k,LENS[k].n,LENS[k].q,lens===k,()=>openLens(k))));$('lensmenu').firstElementChild.focus()}
$('lenses').onclick=()=>lensMenu($('lensmenu').hidden);$('closelens').onclick=closeLens;

// ---- guided tour; its content is in tour.js
let tourClock=0,tourPlay=false;
function guide(i,now){const first=tour<0;if(lens)unlens();if(first){kind='all';tourPlay=!still}tour=i;tourClock=0;const s=TOUR[i],n=TOUR.length;if(!still&&!play){play=true;playing()}
 $('tcount').textContent=`Guided tour, step ${i+1} of ${n}`;$('tprogress').style.gridTemplateColumns=`repeat(${n},minmax(0,1fr))`;$('tprogress').replaceChildren(...TOUR.map((_,k)=>{const e=make('i');if(k<=i)e.className='on';return e}));
 $('tt').textContent=s.t;$('tp').textContent=s.p;$('tc').textContent=s.c?'In real time: '+s.c[0].toLowerCase()+s.c.slice(1)+'.':'';tourButtons();$('tx').replaceChildren(make('dt','Detail'),make('dd',s.x[0]),make('dt','Source'),make('dd',s.x[1]));
 if(s.go){go(s.go,{guide:true,now});if(s.option)$('options').children[s.option].click()}else{seq=BOARDS.length-1;STEPS=BOARDS[seq].steps;auto=false;slide=STEPS[s.board].s?.at&&s.board>2?8:0;open(s.board,now)}
 if(first)$('tnext').focus({preventScroll:true})}
function tourButtons(){const last=tour===TOUR.length-1;$('tback').disabled=tour===0;$('tnext').textContent=last?'Finish':'Next';$('tauto').textContent=tourPlay?'Pause':'Play';$('tauto').setAttribute('aria-pressed',tourPlay);$('tx').hidden=!expert;$('tmore').setAttribute('aria-pressed',expert)}
function tourTick(dt){if(tour<0||!tourPlay||!play||fly)return;const s=TOUR[tour];tourClock+=dt;if(tourClock>Math.max(9,(s.p+(s.c||'')).split(' ').length*.38)){if(tour<TOUR.length-1)guide(tour+1);else{tourPlay=false;tourButtons()}}}
function endTour(){go(HOME);$('ride').focus()}
$('ride').onclick=()=>guide(0);$('closetour').onclick=endTour;$('tnext').onclick=()=>tour<TOUR.length-1?guide(tour+1):endTour();$('tback').onclick=()=>guide(Math.max(0,tour-1));
$('tauto').onclick=()=>{tourPlay=!tourPlay;tourClock=0;tourButtons()};$('tmore').onclick=()=>{expert=!expert;$('more').setAttribute('aria-pressed',expert);tourButtons();move(step>=0?STEPS[step].v:cur)};

// ---- search
const plain=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const INDEX=[...Object.values(PLACES).filter(p=>p!==HOME).map(p=>({name:p.h.replace(/^[^:]+: /,p.n+': '),text:p.s,key:p.n+' '+p.h,all:p.s+' '+p.x,go:()=>go(p)})),
 ...TERMS.map(t=>({name:t[0],text:t[1],key:t[0],all:t[1],go:()=>go(t[2],{word:t})})),
 ...SEQUENCES.map((q,i)=>({name:q.n+', step by step',text:q.q,key:q.n+' step by step',all:q.q,go:()=>begin(i)})),
 {name:'Guided tour',text:'What happens when you tap play, in ten steps',key:'Guided tour tap play video journey',all:'',go:()=>guide(0)},...['security','coverage'].map(k=>({name:LENS[k].n+' layer',text:LENS[k].q,key:LENS[k].n+' layer '+(k==='security'?'encryption IPsec TLS keys':'band range map 700 MHz 3.5 GHz 28 GHz mmWave'),all:LENS[k].s,go:()=>openLens(k)}))].map(e=>({...e,k:' '+plain(e.key),a:' '+plain(e.all),d:' '+plain(e.text)}));
function matches(q){q=plain(q);if(!q)return INDEX.slice(0,8);const words=q.split(' ');
 return INDEX.map(e=>[e,e.k.startsWith(' '+q)?0:e.k.includes(' '+q)?1:words.every(w=>e.k.includes(' '+w))?2:words.every(w=>e.k.includes(w))?3:e.d.includes(' '+q)?4:words.every(w=>(e.k+e.a).includes(' '+w))?5:9]).filter(m=>m[1]<9).sort((a,b)=>a[1]-b[1]).slice(0,12).map(m=>m[0])}
function results(){const m=matches($('query').value);$('results').replaceChildren(...(m.length?m.map(e=>{const b=make('button');b.append(make('b',e.name),e.text);b.onclick=()=>{find(false);e.go()};return b}):[make('p','Nothing found. Try a shorter word, or an abbreviation such as AMF.')]))}
function find(on){$('search').hidden=!on;if(on){$('query').value='';results();$('query').focus()}else $('find').focus()}
$('query').oninput=results;$('find').onclick=()=>find(true);$('closesearch').onclick=()=>find(false);
$('search').addEventListener('keydown',e=>{const b=[...$('results').querySelectorAll('button')],i=b.indexOf(document.activeElement);
 if(e.key==='Enter'&&e.target===$('query')&&b[0]){e.preventDefault();b[0].click()}else if(e.key==='ArrowDown'&&b[i+1]){e.preventDefault();b[i+1].focus()}else if(e.key==='ArrowUp'&&i>=0){e.preventDefault();(b[i-1]||$('query')).focus()}});

// ---- buttons and keys
function playing(){$('play').setAttribute('aria-label',play?'Pause movement':'Play movement');$('play').title=play?'Pause movement':'Play movement';$('play').querySelector('path').setAttribute('d',play?'M8 5v14M16 5v14':'M8 5l11 7-11 7z')}
$('play').onclick=()=>{play=!play;playing()};
$('enter').onclick=()=>go(CORE);$('start').onclick=()=>list(true);$('closelist').onclick=()=>list(false);
$('more').onclick=()=>{expert=!expert;$('more').setAttribute('aria-pressed',expert);settle(cur);if(!roaming)move(cur)};
$('next').onclick=()=>step<STEPS.length-1?open(step+1):shut(true);$('back').onclick=()=>open(Math.max(0,step-1));$('close').onclick=()=>shut();
$('auto').onclick=()=>{auto=!auto;if(auto&&step===STEPS.length-1)open(0);show()};
$('seqmore').onclick=()=>{expert=!expert;$('more').setAttribute('aria-pressed',expert);show();move(STEPS[step].v)};
addEventListener('keydown',e=>{const typing=e.target===$('query');
 if(e.key==='Escape'){if(!$('search').hidden)find(false);else if(!$('lensmenu').hidden){lensMenu(false);$('lenses').focus()}else if(lens)closeLens();else if(tour>=0)endTour();else if(!$('menu').hidden)list(false);else if(step>=0)shut();else if(cur.up)go(cur.up)}
 else if(typing||e.ctrlKey||e.metaKey||e.altKey)return;
 else if(e.key==='/'){e.preventDefault();find(true)}
 else if(tour>=0){if(e.key==='ArrowRight'&&tour<TOUR.length-1)guide(tour+1);else if(e.key==='ArrowLeft'&&tour>0)guide(tour-1)}
 else if(step>=0&&e.key==='ArrowRight'&&step<STEPS.length-1)open(step+1);else if(step>=0&&e.key==='ArrowLeft'&&step>0)open(step-1)});

function size(){const w=innerWidth,h=innerHeight;R.setSize(w,h,false);C.aspect=w/h;C.updateProjectionMatrix();if(lens)move(link<0?L().v:L().links[link].v,true);else if(step>=0)move(STEPS[step].v,true);else if(tour>=0)move(cur,true);else if(!roaming)go(cur,{now:true});R.shadowMap.needsUpdate=true}
addEventListener('resize',size);
let haze=0;                                                 // the city fades while you follow a packet through its steps
let skip=false;                                             // tests move the camera without drawing
// On a slow device, draw fewer pixels rather than fewer frames.
let slow=0,seen=0;
function pace(ms){if(ms>200||document.hidden)return;slow+=ms;if(++seen<45)return;const mean=slow/seen,r=R.getPixelRatio();slow=seen=0;if(mean>30&&r>1){R.setPixelRatio(Math.max(1,r-.4));R.setSize(innerWidth,innerHeight,false)}}
let last=performance.now();
function frame(now){if(window.ready)pace(now-last);const dt=Math.min(.05,Math.max(0,(now-last)/1000));last=now;
 if(fly)travel(dt);const k=still?1:Math.min(1,dt*5);free();off.x+=(off.tx-off.x)*k;off.y+=(off.ty-off.y)*k;
 const d=C.position.distanceTo(O.target);C.near=clamp(d*.03,.12,4);haze+=((line(cur).includes(PLACES.layers)&&step<0&&!lens?1:0)-haze)*k;S.fog.near=d+90-87*haze;S.fog.far=d+620-545*haze;C.setViewOffset(innerWidth,innerHeight,off.x,off.y,innerWidth,innerHeight);
 O.update();roam();unfold(dt);if(play){if(mix)mix.update(dt);if(flow[0].visible||flow[1].visible)traffic(dt);else time+=dt}insides(dt);closeup(dt);if(step>=0)run(dt);tourTick(dt);lensTick();C.updateMatrixWorld();if(!fly||tags.length)place();if(!skip)R.render(S,C)}
playing();size();traffic(1);
window.view={openLens,pickLink,guide,layersReady,get lens(){return lens},get tour(){return tour},get kind(){return kind},count:()=>S.children.filter(c=>c.visible).length,go,frame,open,run,begin,list,find,matches,camera:C,controls:O,get cur(){return cur.id},roam:()=>{roaming=true},opened,info:R.info,skip:v=>skip=v,point:id=>PLACES[id].at,
 where:id=>{const p=W(shape(PLACES[id]).t).project(C);return{x:(p.x+1)/2*innerWidth,y:(1-p.y)/2*innerHeight}}};
if(!location.hash.includes('test'))R.setAnimationLoop(frame);
}
