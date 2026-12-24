// A flat version with the same places and sequences, for devices that cannot run the 3D view.
function can3d(){if(location.hash.includes('flat'))return false;try{return!!document.createElement('canvas').getContext('webgl2')}catch{return false}}
function flat(why){
 if(document.getElementById('flat'))return;
 const make=(tag,text,cls)=>{const e=document.createElement(tag);if(text)e.textContent=text;if(cls)e.className=cls;return e};
 for(const id of['view','labels','bar','load','search','panel'])document.getElementById(id)?.remove();
 document.body.classList.add('flat');
 const root=make('main');root.id='flat';const parts=id=>Object.keys(PLACES).filter(k=>PLACES[k].up===id||PLACES[k].up?.id===id);
 const detail=make('section','','detail');detail.setAttribute('aria-live','polite');const buttons={};
 function pick(id){const p=PLACES[id];for(const k in buttons)buttons[k].setAttribute('aria-pressed',k===id);
  const nav=make('div','','row');const up=p.up?.id||p.up;if(up&&up!=='network'){const b=make('button','Back to '+PLACES[up].n);b.onclick=()=>pick(up);nav.append(b)}
  for(const k of parts(id)){const b=make('button',PLACES[k].n);b.onclick=()=>pick(k);nav.append(b)}
  const more=make('details');more.append(make('summary','Expert detail'),make('p',p.x));detail.replaceChildren(make('h2',p.h),make('p',p.s),more,nav)}
 const button=(id,cls)=>{const b=make('button',PLACES[id].n,cls);b.onclick=()=>pick(id);buttons[id]=b;return b};
 root.append(make('h1','How a 5G network works'),make('p',why&&typeof why==='string'?'The 3D view could not start on this device ('+why+'), so this is the flat version.':'This device cannot show the 3D view, so this is the flat version.'));
 const chain=make('div','','chain'),deck=make('div','','deck');
 const top=make('div','','row signal'),low=make('div','','row data');top.append(make('span','Signalling'),...['amf','smf','support','doors'].map(k=>button(k)));low.append(make('span','User data'),button('upf'));deck.append(button('core'),top,low);
 chain.append(button('phone'),button('base'),button('fibre'),deck,button('internet'));root.append(chain,detail);
 root.append(make('h2','Step by step'));for(const q of SEQUENCES){const d=make('details'),l=make('ol');d.append(make('summary',q.n+': '+q.q),l);for(const s of q.steps){const li=make('li');li.append(make('b',s.t),make('span',s.p));l.append(li)}root.append(d)}
 const fold=(name,items)=>{const d=make('details'),l=make('ol');d.append(make('summary',name),l);for(const[a,b]of items){const li=make('li');li.append(make('b',a),make('span',b));l.append(li)}root.append(d)};
 root.append(make('h2','More ways to look at it'));fold('Guided tour: what happens when you tap play',TOUR.map(s=>[s.t,s.p+(s.c?' '+s.c+'.':'')]));
 fold('Security: which keys protect which link',LENS.security.links.map(l=>[l.n+': '+l.k,l.s]));
 fold('Coverage: how far each radio band reaches',LENS.coverage.bands.map(b=>[b.n+': about '+(b.km[0]<1?b.km[0]*1000+' m':b.km[0]+' km'),'Edge of service with a blocked view. Assumes '+b.a+'. Calculated peak for one phone: '+(b.peak<1000?b.peak+' Mbit/s':(b.peak/1000).toFixed(2)+' Gbit/s')+'.']));
 root.append(make('h2','Glossary'));const g=make('dl');for(const [t,d] of TERMS)g.append(make('dt',t),make('dd',d));root.append(g);
 document.body.append(root);pick('core');window.flatReady=true;
}
