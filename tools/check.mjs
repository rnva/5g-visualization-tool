// Clicks through the whole page: every place, search, zooming by hand, keys and all six sequences.
// Usage: node check.mjs [phone|laptop] [reduce]
import {open} from './browser.mjs';
const phone=process.argv[2]!=='laptop',reduce=process.argv[3]==='reduce';
const {page,errors,close}=await open({width:phone?360:1280,height:phone?740:760,mobile:phone,reducedMotion:reduce?'reduce':'no-preference'});
let bad=0;const ok=(name,v)=>{if(!v){bad++;console.log('FAILED',name)}};
const cur=()=>page.evaluate('view.cur'),tick=(n=70)=>page.evaluate(n=>{const r=THREE.WebGLRenderer;let t=performance.now();window.T=Math.max(window.T||0,t);for(let i=0;i<n;i++)view.frame(window.T+=50)},n);
// Drawing is slow without a graphics card, so the camera moves without drawing here; shots.mjs is for looking.
await page.evaluate(()=>view.skip(true));
const ids=await page.evaluate(()=>Object.keys(PLACES));
for(const id of ids){await page.evaluate(id=>view.go(id),id);await tick(60);ok('go '+id,await cur()===id);
 const s=await page.evaluate(id=>{const v=view.where(id),p=document.getElementById('panel').lastElementChild,b=[...document.querySelectorAll('#panel>section:not([hidden])')][0].getBoundingClientRect();return{x:v.x,y:v.y,top:b.top,left:b.left,h:innerHeight,w:innerWidth,wide:document.documentElement.scrollWidth>innerWidth}},id);
 ok(id+' is in the free space '+JSON.stringify(s),s.y>40&&(phone?s.y<s.top+5&&s.x>0&&s.x<s.w:s.x<s.left&&s.x>0));ok(id+' has no sideways scroll',!s.wide)}
for(const [id,place] of [['modem','phone'],['du','base'],['edge','internet']]){await page.evaluate(id=>view.go(id),id);await tick();ok(place+' opens',await page.evaluate(p=>view.opened(p),place)===1)}
// every option of every close-up
for(const id of await page.evaluate(()=>Object.keys(CLOSEUPS))){await page.evaluate(id=>view.go(id),id);await tick(60);ok(id+' stands up',await page.evaluate(id=>view.opened(id),id)===1);
 const n=await page.locator('#options button:visible').count();ok(id+' options',n===await page.evaluate(id=>CLOSEUPS[id].options?.length||0,id));
 for(let i=0;i<n;i++){await page.locator('#options button').nth(i).click();await tick(160);ok(id+' option '+i,await page.evaluate(([id,i])=>document.getElementById('readout').textContent===CLOSEUPS[id].options[i][1]&&document.querySelectorAll('#options button')[i].getAttribute('aria-pressed')==='true',[id,i]))}if(!n)await tick(200)}
// the packet steps: the line in the panel follows the packet through all seven rows
await page.evaluate(()=>view.go('layers'));await tick(60);if(reduce)ok('no moving line with reduced motion',!await page.isVisible('#now'));else{const said=new Set();for(let i=0;i<30;i++){await tick(18);said.add(await page.evaluate(()=>document.getElementById('now').lastElementChild.textContent))}ok('the line follows the packet: '+said.size,said.size===7)}
await page.evaluate(()=>view.go('rlc'));await tick(5);ok('the line stays in the overview',!await page.isVisible('#now'));
await page.evaluate(()=>view.go('upf'));await tick();ok('no control outside close-ups',!await page.isVisible('#try'));
await page.evaluate(()=>view.go('network'));await tick();ok('all close again',await page.evaluate(()=>['phone','base','internet',...Object.keys(CLOSEUPS)].every(p=>view.opened(p)===0)));
await page.click('#enter');await tick();ok('enter the core',await cur()==='core');
// no machine in the hall hides the name plate of another
const PLATES={AUSF:[-19.5],UDM:[-15],UDR:[-10.6],PCF:[-6],CHF:[-1.8],NRF:[1.8],NSSF:[11.4],SCP:[15.7],NWDAF:[20]};
for(const from of ['core','support','amf','smf']){await page.evaluate(id=>view.go(id),from);await tick();const hid=await page.evaluate(P=>Object.entries(P).filter(([,[x]])=>[-1,0,1].some(dx=>(x<0?[8.5,9.25,9.9]:[9.25,9.9]).some(z=>view.hidden(x+dx,z<9?8.94:9.44,z)))).map(p=>p[0]),PLATES);
 ok('plates hidden seen from '+from+': '+hid,!hid.length||from!=='core'&&from!=='support'&&hid.every(h=>!['UDR','UDM','PCF'].includes(h)))}
await page.evaluate(()=>view.go('core'));await tick();
// one phone's story plays at the core only
const now=()=>page.evaluate(()=>{const e=document.getElementById('now');return e.hidden?'':e.lastElementChild.textContent});
if(reduce){const a=await now();await tick(300);ok('the story stands still',a===await now()&&a.startsWith('Packets flow'))}
else{const said=[];for(let i=0;i<140;i++){await tick(10);const t=await now();if(said.at(-1)!==t)said.push(t)}const all=await page.evaluate(()=>STORY.map(s=>s.say)),i=all.indexOf(said[0]);
 ok('the story plays in order '+said.length,said.length>=11&&said.every((t,k)=>t===all[(i+k)%all.length]));ok('the phone ends up with a session',await page.evaluate(()=>{for(let i=0;i<1400&&view.tale.i!==9;i++)view.frame(window.T+=50);return view.tale.i===9&&view.tale.card===1&&view.tale.tile===1}))}
await page.click('#to-upf');await tick();ok('no story line inside the UPF',!await now());await page.click('#to-qer');await tick();ok('into the QER',await cur()==='qer');
await page.keyboard.press('Escape');await tick();ok('Escape goes up',await cur()==='upf');
await page.click('#trail button:first-child');await tick();ok('trail goes home',await cur()==='network');
const pin=await page.evaluate(()=>{const b=[...document.querySelectorAll('#labels button')].filter(b=>!b.hidden);return b.map(x=>x.textContent)});ok('home labels: '+pin,pin.length===5);
await page.click('#find');await page.fill('#query','tunnel number');await page.keyboard.press('Enter');await tick();ok('search finds TEID',await cur()==='rings'&&(await page.textContent('#heading'))==='TEID');
for(const [q,want] of [['amf','AMF'],['paging','aging'],['billing',''],['gnb','gNB'],['ip addr','IP address'],['handover','Handover'],['qer','QER'],['base','Base station']]){const r=await page.evaluate(q=>view.matches(q).map(e=>e.name),q);ok('search '+q+' → '+r[0],r.length&&r[0].includes(want))}
// zoom by hand from home into the core and out again
for(const [from,to,k] of [['network','core',.93],['core','upf',.95],['upf','core',1.06],['core','network',1.06]]){await page.evaluate(id=>view.go(id),from);await tick();
 const r=await page.evaluate(({to,k})=>{view.roam();const c=view.camera,o=view.controls,t=k<1?view.point(to):o.target.clone();for(let i=0;i<90;i++){o.target.lerp(t,.12);const d=c.position.clone().sub(o.target).multiplyScalar(k);c.position.copy(o.target).add(d);view.frame(window.T+=50);if(view.cur===to)return i}return -1},{to,k});ok(`zoom by hand ${from} → ${to}`,r>=0)}
await page.evaluate(()=>view.go('core'));await tick();await page.click('#start');
for(const id of ['registration','authentication','session','packet','idle','handover']){await page.click('#seq-'+id);if(await page.getAttribute('#seqmore','aria-pressed')==='false')await page.click('#seqmore');let n=0;for(;;){n++;await tick(12);const top=await page.evaluate("document.getElementById('seq').getBoundingClientRect().top");ok(id+' panel fits',top>60);const last=await page.textContent('#next')==='Finish';await page.click('#next');if(last)break}ok(id+' returns to the list',await page.isVisible('#menu'));console.log(id,n,'steps')}
await page.click('#seq-session');await tick(5);await page.click('#trail button:first-child');await tick();ok('the trail leaves a sequence',await cur()==='network'&&await page.isVisible('#place')&&!await page.isVisible('#seq'));
// the lanes and the rules are dark or lit as the text of each step says: [sequence, step, lane up, lane down, rules]
for(const [q,k,...want] of [[0,0,0,0,0],[0,7,0,0,0],[2,3,0,0,0],[2,4,1,0,1],[2,9,1,1,1],[3,0,1,1,1],[4,1,1,1,1],[4,3,0,0,1],[4,9,1,1,1],[5,5,1,1,1]]){await page.evaluate(([q,k])=>{view.begin(q,true);view.open(k,true)},[q,k]);await tick(200);
 const got=await page.evaluate(()=>['LaneUp','LaneDown','RuleStrip'].map(n=>view.lit(n)));ok(`lanes in sequence ${q+1}, step ${k+1}: ${got}`,got.every((v,i)=>v===!!want[i]))}
await page.evaluate(()=>view.go('network',{now:true}));await tick(5);
// layers
const closed=async name=>ok(name,await page.evaluate("view.lens===null&&view.tour===-1")&&await page.isVisible('#place'));
await page.evaluate(()=>view.layersReady);await page.evaluate(()=>view.go('upf'));await tick();
await page.click('#lenses');await page.click('#lens-security');await tick();ok('security opens',await page.evaluate('view.lens')==='security'&&await page.isVisible('#lens'));
for(let i=0;i<6;i++){await page.locator('#links button').nth(i).click();await tick(60);const p=await page.evaluate(i=>{const[x,y,z]=LENS.security.links[i].pin,v=view.camera.position.clone().set(x,z,-y).project(view.camera),b=document.getElementById('lens').getBoundingClientRect();return{x:(v.x+1)/2*innerWidth,y:(1-v.y)/2*innerHeight,top:b.top,left:b.left}},i);
 ok('link '+i+' in the free space '+JSON.stringify(p),p.y>40&&p.x>0&&(phone?p.y<p.top&&p.x<360:p.x<p.left));ok('link '+i+' explained',(await page.textContent('#lk')).length>5)}
await page.keyboard.press('Escape');await tick();await closed('Escape closes the layer');ok('back where you were',await cur()==='upf');
await page.evaluate(()=>view.go('network'));await tick();const shown=()=>page.evaluate(()=>view.count());const n0=await shown();
await page.click('#lenses');await page.click('#lens-coverage');await tick();ok('coverage shows only the map',await shown()<=4);
await page.fill('#users','10');ok('speeds are shared',(await page.textContent('#bands')).includes('174 Mbit/s'));await page.locator('#edges button').nth(1).click();ok('good signal',(await page.textContent('#bands')).includes('140 m'));
await page.click('#closelens');await tick();await closed('coverage closes');ok('the city is back',await shown()===n0);
for(const k of ['sig','data','all']){await page.click('#lenses');await page.click('#lens-'+k);await tick(5);ok('traffic '+k,await page.evaluate('view.kind')===k&&await page.isHidden('#lensmenu'))}
await page.click('#lenses');await page.click('#lens-security');await tick();await page.click('#lenses');await page.click('#lens-coverage');await tick();await page.click('#trail button:first-child');await tick();await closed('the trail leaves a layer');ok('the city is back again',await shown()===n0);
// guided tour
await page.click('#ride');for(let i=0;i<10;i++){await tick(60);ok('tour step '+(i+1),await page.evaluate('view.tour')===i&&await page.isVisible('#tour'));ok('tour fits '+i,await page.evaluate("document.getElementById('tour').getBoundingClientRect().top")>60);if(i<9)await page.click('#tnext')}
await page.click('#tback');await tick();ok('tour back',await page.evaluate('view.tour')===8);await page.click('#tnext');await tick();await page.click('#tnext');await tick();await closed('tour finishes');ok('tour ends at home',await cur()==='network');
if(!reduce){await page.click('#ride');await tick(420);ok('tour plays by itself',await page.evaluate('view.tour')>=1);await page.click('#tauto');const t=await page.evaluate('view.tour');await tick(420);ok('tour pauses',await page.evaluate('view.tour')===t)}else{await page.click('#ride');await tick(420);ok('no autoplay with reduced motion',await page.evaluate('view.tour')===0)}
await page.keyboard.press('ArrowRight');await tick(20);await page.click('#lenses');await page.click('#lens-security');await tick();ok('a layer ends the tour',await page.evaluate("view.tour===-1&&view.lens==='security'"));await page.click('#closelens');await tick();await closed('and closes');
await page.click('#play');ok('play button',(await page.getAttribute('#play','aria-label'))===(reduce?'Pause movement':'Play movement'));
ok('no page errors',!errors.length);console.log(bad?bad+' failed':'all passed',phone?'phone':'laptop',reduce?'reduced motion':'');await close();process.exit(bad?1:0);
