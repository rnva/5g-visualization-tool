// What moves in each close-up. The models come from blender/closeups.py, and their parts are named <place>_<part>.
// label and options: the one control, as [name, what it shows]. tick(kit, seconds, option) sets the scene for that moment.
// rest: the moment shown to people who asked their device for less motion.
{
const C={orange:'#f26a1b',violet:'#8a63f0',teal:'#14a89a',red:'#d63a3a'};
const along=(p,k)=>{let n=0;const l=p.slice(1).map((q,i)=>Math.hypot(...q.map((v,j)=>v-p[i][j]))),t=l.reduce((a,b)=>a+b);let d=Math.max(0,Math.min(1,k))*t;while(n<l.length-1&&d>l[n])d-=l[n++];const u=d/l[n];return p[n].map((v,j)=>v+(p[n+1][j]-v)*Math.min(1,u))};
window.CLOSEUPS={
 // the five steps in the phone; their moving parts are in packet.js
 sdap:{label:'What are you sending?',options:[['Video','The label says video. It can wait a moment, because your phone stores a few seconds ahead.'],['Voice call','The label says call. It goes ahead of the rest, because a late word is a lost word.']]},
 pdcp:{label:'Who is looking?',options:[['Your phone','It has the key, so it can see the packet inside the box.'],['A listener','Without the key, only scrambled data. The label stays readable, but not what is inside.']]},
 rlc:{label:'What happens on the way?',options:[['Nothing lost','All three pieces arrive, and the base station joins them again.'],['One piece lost','Piece 7b goes missing. Only 7b is sent again, not the whole packet.']]},
 mac:{label:'How busy is the area?',options:[['Quiet','The pieces go out one after another. Orange marks the slots this phone was given.'],['Busy','Other phones, in grey, get slots too. Your pieces wait their turn, so sending takes longer.']]},
 phy:{label:'How good is the signal?',options:[['Strong','Up to 8 bits in each symbol. The same 32 bits need only 4 symbols.'],['Weak','Only 2 bits in each symbol, which is easier to hear. The same 32 bits need 16 symbols.']]},
 keys:{rest:8,tick(k,t){t%=13;for(let i=0;i<9;i++){k.grow('keys_k'+i,i?k.ease((t-i*.9)/.5):1)}}},
 air:{rest:9,label:'Subcarrier spacing',options:[['15 kHz','1 slot in each millisecond.'],['30 kHz','2 slots of 0.5 ms. Common in mid-band city networks.'],['60 kHz','4 slots of 0.25 ms.'],['120 kHz','8 slots of 0.125 ms. Used in the high bands.']],
  tick(k,t,o){t%=11;const across=2**o,rows=16/across,w=8/across,d=4.9/rows,who=[C.orange,C.violet,C.teal];
   for(let i=0;i<16;i++){const c=Math.floor(i/rows),r=i%rows,born=.3+i*.28,e=k.ease((t-born)/.5),hit=i===6&&t>born+.5&&t<born+2.4,again=i===6?k.ease((t-born-2.4)/.4):1;
    const lift=(1-e)*2+(i===6&&t>born+2.4?(1-again)*1.2:0);k.tile(i,-4+w*(c+.5),-2.45+d*(r+.5),.1+lift,e?w-.08:.001,e?d-.08:.001,.14,hit?C.red:who[(i*7+(i>>2))%3])}}},
 ausf:{rest:4,label:'What does the phone answer?',options:[['The right answer','The halves fit. The home network now knows the SIM is real.'],['A wrong answer','No match. The phone is refused, and no keys are released.']],
  tick(k,t,o){t%=7;const e=k.ease((t-.7)/1.3),gap=o?.75-.5*e+(t>2?.3*k.ease((t-2)/.4):0):.75*(1-e);k.shift('ausf_left',-gap);k.shift('ausf_right',gap);k.dim('ausf_right',o&&t>2);k.grow('ausf_ok',o?0:k.ease((t-2.2)/.4))}},
 udm:{rest:7,tick(k,t){t%=10;k.shift('udm_cover',0,-.02,-1.02*k.ease((t-1)/1)+(t>9.4?1.02*k.ease((t-9.4)/.5):0));k.grow('udm_cover',1-.98*k.ease((t-1.3)/.7)+.98*k.ease((t-9.4)/.5));for(let i=0;i<3;i++)k.grow('udm_c'+i,k.ease((t-3-i*.9)/.5))}},
 pcf:{rest:3,tick(k,t){t%=6;const a=k.ease((t-.6)/.6),b=k.ease((t-1.4)/1.4);k.shift('pcf_copy',b*2.55,-.75*a,.25*Math.sin(Math.PI*b));k.grow('pcf_copy',1-.75*k.ease((t-2.8)/.5));k.show('pcf_copy',t>.5&&t<4.6)}},
 nrf:{rest:6,label:'What if a function goes silent?',options:[['All awake','Every function reports in regularly. The NRF suggests SMF 1.'],['SMF 1 goes silent','Its pulse stops. After too long the NRF suggests SMF 2 instead, and nobody else notices.']],
  tick(k,t,o){t%=12;const silent=o&&t>1.5,gone=o&&t>4,x=i=>-.18+(i%3)*.93,z=i=>1.6-Math.floor(i/3)*.44;for(let i=0;i<12;i++){const off=silent&&i===2;k.grow('nrf_d'+i,off?.55:1+.35*Math.max(0,Math.sin(t*4-i*.5)));k.dim('nrf_d'+i,off);k.dim('nrf_n'+i,gone&&i===2)}
   const to=gone?3:2,u=(t%2.5)/1.7,wait=o&&silent&&!gone;if(u<1&&!wait){const p=along([[-1.2,-.4,.75],[-.6,-.4,z(to)+.15],[x(to)-.1,.05,z(to)+.15]],k.ease(u));k.ball(0,...p,C.violet)}}},
 nssf:{rest:1.9,label:'Who is connecting?',options:[['A phone','The video slice: built for speed.'],['A factory robot','The factory slice: built for quick, sure delivery.'],['A water meter','The meter slice: built for huge numbers of small devices.']],
  tick(k,t,o){const y=.85-o*.85;for(let i=0;i<3;i++)k.dim('nssf_l'+i,i!==o);const col=[C.orange,C.teal,C.violet][o];for(let i=0;i<3;i++){const u=(t/3.4+i/3)%1;k.ball(i,...along([[-1.9,-.05,.55],[-1.55,0,1.05],[-.8,y*.5,1.05],[0,y,.82],[2.6,y,.82]],u),col)}}},
 call:{rest:2,tick(k,t){t%=9;const a=k.ease((t-.3)/.5),b=k.ease((t-3.6)/.7),c=k.ease((t-4.6)/.5);k.grow('call_req',a*(1-b));k.shift('call_req',-.35+.7*k.ease((t-1)/2.4)+1.4*b);k.grow('call_rep',c*(1-k.ease((t-8)/.6)));k.shift('call_rep',.9-1.8*k.ease((t-5.2)/2),-.1)}},
 rings:{rest:3.6,tick(k,t){t%=8;const on=k.ease((t-.8)/.8),go=k.ease((t-1.8)/3),off=k.ease((t-5)/.8),x=-1.05+2.1*go;k.shift('rings_packet',x+(t>6?.9*k.ease((t-6)/.8):0));k.grow('rings_packet',k.ease(t/.5)*(1-k.ease((t-6.4)/.5)));k.shift('rings_sleeve',x,0,1.5*(1-on)+1.5*off);k.show('rings_sleeve',t>.5&&off<1)}},
 qos:{rest:1,label:'What kind of traffic?',options:[['Voice call','5QI 1: 100 ms in all, 20 ms of it for the core side.'],['Web and video','5QI 9: 300 ms in all, 20 ms of it for the core side.'],['Augmented reality','5QI 80: 10 ms in all, 2 ms of it for the core side.'],['Factory','5QI 82: 10 ms in all, 1 ms of it for the core side.'],['Remote driving','5QI 85: 5 ms in all, 2 ms of it for the core side.']],
  tick(k,t,o){const[all,core]=[[100,20],[300,20],[10,2],[10,1],[5,2]][o],run=[2,4,.8,.8,.6][o],u=Math.min(1,(t%(run+.9))/run);k.wide('qos_total',4.6);k.wide('qos_core',4.6*core/all);k.shift('qos_ball',4.6*u)}},
 local:{rest:1.6,label:'Where is the traffic going?',options:[['To a local server','It leaves at the first UPF and arrives quickly.'],['To the internet','It carries on over N9 to the anchor UPF.']],
  tick(k,t,o){const way=o?[[-2.4,.4,.95],[-.75,.4,.95],[1,.4,.95],[2.45,.4,.95]]:[[-2.4,.4,.95],[-.75,.4,.95],[-.75,-.85,.35],[.1,-.85,.35]];for(let i=0;i<3;i++)k.ball(i,...along(way,(t/(o?4:3)+i/3)%1),o?C.orange:C.teal);k.dim('local_far',!o);k.dim('local_net',!o);k.dim('local_server',!!o)}},
 anchor:{rest:6,label:'Session mode',options:[['Mode 1: keep','Same UPF and same address, for as long as the session lives. The path gets longer.'],['Mode 2: start again','The old session ends, then a new one starts. There is a short gap.'],['Mode 3: overlap','The new UPF is ready before the old one is let go, so there is no gap.']],
  tick(k,t,o){t%=9;const x=-1.3+2.6*k.ease((t-.8)/2.6),from=[x,-.42,.4],A=[-1.3,.2,.35],B=[1.3,.2,.35];k.shift('anchor_phone',x+1.3);const a=o===0||t<(o===1?4:5.6),b=o>0&&t>(o===1?5:4);k.dim('anchor_a',!a);k.dim('anchor_b',!b);k.cord(0,from,A,a);k.cord(1,from,B,b)}}
};
}
