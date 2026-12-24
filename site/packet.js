// The board beside the open phone: one packet, and how it changes in each of the five steps inside the modem.
// Each row draws one state. state(p, option) sets it for a moment p, from 0 (as it arrives) to 1 (done).
{
const INK='#1d2025',ORANGE='#f26a1b',DEEP='#b8480a',RED='#d63a3a',GREY='#a9adb3',PAPER='#f4f2ed',FONT='Inter,system-ui,sans-serif';
const PITCH=1.95,TOP=5.9,LANE=-.2,TEXT=2.15,LEFT=-2.5,WIDE=7.7,TALL=14.5;           // the board's own units, the same as the city's
const rowY=i=>TOP-i*PITCH,clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ease=k=>{k=clamp(k);return k*k*(3-2*k)},span=(p,a,b)=>ease((p-a)/(b-a));
const ROWS=[['You tap play','a plain packet'],['SDAP','adds a label'],['PDCP','seals and numbers it'],['RLC','cuts it to size'],['MAC','loads it into time slots'],['PHY','turns it into radio'],['Base station','undoes all five steps']];
window.PACKET_ROWS=['layers','sdap','pdcp','rlc','mac','phy'];
// What the panel says while the packet passes each row.
window.PACKET_NOW=['You tap play. The app hands the modem a plain packet.','SDAP clips on a label, so the network knows this is video.','PDCP shrinks the header, the dark end, then locks the box and stamps a number on it.','RLC cuts the box into pieces that fit the radio.','MAC drops each piece into a time slot that the base station gave this phone.','PHY turns the bits into a radio wave.','The base station undoes all five steps, and the packet is whole again.'];
const TIME=[2.2,3.6,4.2,3.6,3.8,3.4,3.8],REST=1.4,LOOP=TIME.reduce((a,b)=>a+b)+REST,CLOSE=[0,6,7,9,7,7];     // seconds

window.packetStage=THREE=>{
 const root=new THREE.Group(),rows=[];let mats;
 const paint=(color,o={})=>{const m=new THREE.MeshStandardMaterial({color,roughness:.5,transparent:true,...o});m.userData.o=1;mats.push(m);return m};
 const glow=()=>paint(ORANGE,{emissive:ORANGE,emissiveIntensity:.3});
 const add=(to,geo,mat,x=0,y=0,z=0)=>{const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);to.add(m);return m};
 const group=(to,x=0,y=0,z=0)=>{const g=new THREE.Group();g.position.set(x,y,z);to.add(g);return g};
 // a block with round corners, centred, w wide, h high and d deep
 const block=(w,h,d,r=.1)=>{const s=new THREE.Shape(),a=w/2-.03,b=h/2-.03;s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.quadraticCurveTo(a,-b,a,-b+r);s.lineTo(a,b-r);s.quadraticCurveTo(a,b,a-r,b);s.lineTo(-a+r,b);s.quadraticCurveTo(-a,b,-a,b-r);s.lineTo(-a,-b+r);s.quadraticCurveTo(-a,-b,-a+r,-b);
  const g=new THREE.ExtrudeGeometry(s,{depth:d-.06,bevelSize:.03,bevelThickness:.03,bevelSegments:2,curveSegments:5});g.translate(0,0,-d/2+.03);return g};
 const sheet=(w,h,k,draw)=>{const c=document.createElement('canvas');c.width=Math.round(w*k);c.height=Math.round(h*k);const x=c.getContext('2d');x.scale(k,k);draw(x);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
 const sign=(to,text,w,h,size,color,x,y,z)=>{const m=new THREE.MeshBasicMaterial({map:sheet(w,h,160,c=>{c.fillStyle=color;c.font=`700 ${size}px ${FONT}`;c.textAlign='center';c.textBaseline='middle';c.fillText(text,w/2,h/2)}),transparent:true,depthWrite:false,toneMapped:false});m.userData.o=1;mats.push(m);return add(to,new THREE.PlaneGeometry(w,h),m,x,y,z)};
 const size=(o,k)=>{o.visible=k>.01;o.scale.setScalar(Math.max(.01,k))};
 const see=(o,k)=>{o.visible=k>.01;o.traverse(m=>{if(m.material)m.material.userData.o=k})};

 // the board itself
 const face=sheet(WIDE,TALL,190,c=>{c.fillStyle=PAPER;c.fillRect(0,0,WIDE,TALL);const at=y=>TALL/2-y;
  c.fillStyle='#fff';c.strokeStyle=INK;c.lineWidth=.045;c.beginPath();c.roundRect(.2,at(rowY(1)+1.12),WIDE-.4,PITCH*5+.02,.25);c.fill();c.stroke();
  c.fillStyle='#50555d';c.font=`600 .24px ${FONT}`;c.textAlign='right';c.fillText('Inside the 5G modem',WIDE-.42,at(rowY(1)+.76));
  c.textAlign='left';ROWS.forEach(([a,b],i)=>{const y=at(rowY(i)),x=TEXT-LEFT;
   if(i>0&&i<6){c.fillStyle=INK;c.beginPath();c.arc(x+.2,y-.02,.2,0,7);c.fill();c.fillStyle='#fff';c.font=`700 .24px ${FONT}`;c.textAlign='center';c.fillText(i,x+.2,y+.065);c.textAlign='left'}
   c.fillStyle=INK;c.font=`700 ${i>0&&i<6?.44:.34}px ${FONT}`;c.fillText(a,x+(i>0&&i<6?.52:0),y+.13);c.fillStyle='#50555d';c.font=`400 .235px ${FONT}`;c.fillText(b,x,y+.54)})});
 mats=[];const X=LEFT+WIDE/2;
 add(root,block(WIDE+.24,TALL+.24,.3,.25),new THREE.MeshStandardMaterial({color:INK,roughness:.6}),X,0,-.17);
 add(root,new THREE.PlaneGeometry(WIDE,TALL),new THREE.MeshBasicMaterial({map:face,toneMapped:false}),X,0,.012);
 const lit=add(root,new THREE.PlaneGeometry(WIDE-.6,1.72),new THREE.MeshBasicMaterial({color:'#ffe9d8',transparent:true,blending:THREE.MultiplyBlending,premultipliedAlpha:true,depthWrite:false,toneMapped:false,fog:false}),X,0,.02);

 const packet=to=>{const g=group(to);const body=add(g,block(1.75,.62,.4),glow(),0,0,.3),head=add(g,block(.46,.66,.44),paint(DEEP),-.66,0,.3);return{g,body,head,shrink:k=>{head.scale.x=1-.65*k;head.position.x=-.66-.15*k}}};
 const tag=(to,text)=>{const g=group(to),s=new THREE.Shape();s.moveTo(-.5,-.24);s.lineTo(.3,-.24);s.lineTo(.52,0);s.lineTo(.3,.24);s.lineTo(-.5,.24);const e=new THREE.ExtrudeGeometry(s,{depth:.06,bevelEnabled:false});add(g,e,paint(INK),0,0,.25);const i=add(g,e,paint('#ffffff'),0,0,.29);i.scale.set(.92,.86,1);sign(g,text,.9,.42,.24,INK,-.08,0,.36);return g};
 const piece=(to,name,k=1)=>{const g=group(to);add(g,block(.68,.8,.6),paint(INK),0,0,.36);add(g,block(.7,.12,.62,.03),glow(),0,-.27,.36);sign(g,name,.6,.4,.3,'#fff',0,.06,.68);g.scale.setScalar(k);return g};
 const row=(i,make)=>{mats=[];const g=group(root,LANE,rowY(i),0);rows[i]={g,mats,state:make(g)}};

 row(0,g=>{const a=packet(g);const s=new THREE.Shape();s.moveTo(-.13,-.18);s.lineTo(.2,0);s.lineTo(-.13,.18);const play=add(g,new THREE.ShapeGeometry(s),paint('#ffffff'),.18,0,.52);return p=>{size(a.g,span(p,0,.4));size(play,span(p,.15,.5))}});
 row(1,g=>{packet(g).g.position.x=.35;const tags=[tag(g,'video'),tag(g,'call')];return(p,o)=>tags.forEach((t,i)=>{t.visible=i===o&&p>.1;t.position.set(-1.1-.9*(1-span(p,.15,.6)),.5*(1-span(p,.15,.6)),0)})});
 row(2,g=>{const a=packet(g);a.g.position.x=.35;const t=tag(g,'video');t.position.x=-1.45;
  const shell=group(g,.35),halves=[1,-1].map(q=>{const h=group(shell);add(h,block(2.05,.46,.66),paint(INK),0,.21*q,.34);return h}),band=add(shell,block(2.09,.1,.7,.03),glow(),0,-.3,.34);
  const lock=group(shell,-.45,.08,.7),steel=paint('#ffffff');add(lock,new THREE.BoxGeometry(.32,.24,.05),steel,0,-.1,0);add(lock,new THREE.TorusGeometry(.1,.03,8,20,Math.PI),steel,0,.03,0);
  const no=sign(shell,'no. 7',.9,.4,.28,'#fff',.35,.06,.73),noise=sign(shell,'x7#q  k%2z  9f&',1.95,.4,.24,'#fff',0,.06,.74);
  return(p,o)=>{a.shrink(span(p,.05,.25));a.g.position.x=.35;const k=span(p,.25,.6);t.position.x=-1.1-.35*k;halves.forEach((h,i)=>{h.position.y=(i?-1:1)*.55*(1-k);see(h,k*(o===0?.5:1))});band.visible=k>.98&&o!==0;size(lock,o===2?0:span(p,.6,.75));no.visible=o!==2;size(no,o===2?0:span(p,.72,.88));size(noise,o===2?span(p,.6,.75):0)}});
 row(3,g=>{const all=['7a','7b','7c'].map(n=>piece(g,n)),spare=piece(g,'7b'),knives=[-1,1].map(q=>add(g,block(.05,1.15,.8,.01),paint('#c9ced4',{metalness:.5}),q*.35,0,.36));
  const red=all[1].children[0].material;
  return(p,o)=>{const lost=o===1,q=lost?clamp(p/.5):p,k=span(q,.45,.8),cut=span(q,.1,.3),up=span(q,.32,.45);all.forEach((b,i)=>b.position.set((i-1)*(.7+.42*k)+.35*(1-k),0,0));knives.forEach(b=>{b.position.y=1-cut+up;see(b,q>.04?1-up:0)});
   red.color.set(lost&&p>.52?RED:INK);see(all[1],lost?1-span(p,.62,.74):1);spare.position.set(-2.6+2.6*span(p,.76,.95),0,.02);spare.visible=lost&&p>.76}});
 row(4,g=>{const x=i=>(i-3.5)*.5,tray=[...Array(8)].map((_,i)=>add(g,block(.45,.72,.08,.05),paint('#d9dce0'),x(i),-.05,.06)),mine=['7a','7b','7c'].map(n=>piece(g,n,.6)),others=[0,2,3,5,6].map(i=>add(g,block(.4,.5,.36,.05),paint(GREY),x(i),-.05,.24));
  return(p,o)=>{const slots=o===1?[1,4,7]:[1,2,3];mine.forEach((m,i)=>{const k=span(p,.12+i*.24,.34+i*.24);m.position.set((i-1)*1.12*(1-k)+x(slots[i])*k,.0+.35*Math.sin(Math.PI*k)-.05*k,0);m.scale.setScalar(1-.4*k)});others.forEach((m,i)=>size(m,o===1?span(p,.02+i*.13,.12+i*.13):0));tray.forEach((m,i)=>m.material.color.set(slots.includes(i)?'#ffc79f':'#d9dce0'))}});
 row(5,g=>{const wave=n=>{const w=n*.24,pts=[...Array(n*16+1)].map((_,i)=>new THREE.Vector3(-w/2+i*w/(n*16),.1+.3*Math.sin(i/8*Math.PI),.3));const geo=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),n*60,.04,7);const m=add(g,geo,glow());m.userData.n=geo.index.count;return m};
  const waves=[wave(4),wave(16),wave(12)],bits=['7a','7b','7c'].map(n=>piece(g,n,.6)),notes=[sign(g,'4 symbols, 8 bits in each',3.6,.34,.22,'#50555d',0,-.52,.3),sign(g,'16 symbols, 2 bits in each',3.6,.34,.22,'#50555d',0,-.52,.3)];
  return(p,o=2)=>{bits.forEach((m,i)=>{const k=span(p,.05+i*.1,.3+i*.1);m.position.set((i-2.5)*.5*(1-k)+(i-1)*.4*k,0,0);size(m,.6*(1-k))});waves.forEach((w,i)=>{w.visible=i===o&&p>.2;w.geometry.setDrawRange(0,Math.floor(w.userData.n*span(p,.2,i===0?.5:.95)/42)*42)});notes.forEach((n,i)=>see(n,i===o?span(p,.85,1):0))}});
 row(6,g=>{const mast=group(g,-1.45,-.05,.25),m=paint('#6f757d',{metalness:.4});add(mast,new THREE.CylinderGeometry(.05,.09,1.3,12),m);for(const q of[-1,0,1])add(mast,block(.17,.6,.12,.04),paint('#ffffff'),q*.24,.45,q?.02:.12);
  const rings=[0,1].map(i=>add(mast,new THREE.TorusGeometry(.5+i*.25,.025,8,30,Math.PI*.6),glow(),0,.45,.1)),a=packet(g);a.g.position.x=.65;rings.forEach(r=>r.rotation.z=Math.PI*.2);
  return p=>{rings.forEach((r,i)=>see(r,p<1?clamp(1-Math.abs(p*3-.6-(1-i)*.5)):0));size(a.g,span(p,.45,.8))}});

 const plain=[0,0,1,0,0,2,0];                                 // which option each row shows in the overview (PDCP: a closed box)
 const fade=(r,k)=>{r.g.visible=k>.01;for(const m of r.mats){m.opacity=m.userData.o*k;m.depthWrite=m.opacity>.95&&!m.map}};
 // place: the open place, t: seconds since it opened, still: show finished states. Returns the row at work, or -1.
 function tick(place,t,option,still){const one=PACKET_ROWS.indexOf(place);
  if(one>0){rows.forEach((r,i)=>{if(i===one)return;r.g.position.y=rowY(i);r.state(1,plain[i]);fade(r,.16)});const r=rows[one],c=CLOSE[one];r.g.position.y=rowY(one);r.state(still?1:clamp((t%c-.5)/(c-2.6)),place==='pdcp'?(option?2:0):option);fade(r,1);lit.visible=true;lit.position.y=rowY(one);return one}
  if(still){lit.visible=false;rows.forEach((r,i)=>{r.g.position.y=rowY(i);r.state(1,plain[i]);fade(r,1)});return-1}
  let u=t%LOOP,at=0;while(at<6&&u>TIME[at])u-=TIME[at++];const k=clamp(u/TIME[at]);
  lit.visible=true;lit.position.y=rowY(at)+PITCH*(at?1-span(k,0,.2):0);
  rows.forEach((r,i)=>{if(i>at){r.g.visible=false;return}const now=i===at;r.g.position.y=rowY(i)+(now&&i&&i<6?PITCH*(1-span(k,0,.2)):0);r.state(now?clamp((k-.2)/.6):1,plain[i]);fade(r,now?1:1-.62*(i===at-1?span(k,0,.2):1))});return at}
 return{root,tick,door:[LEFT+.05,rowY(1)+.76,.1]}}
}
