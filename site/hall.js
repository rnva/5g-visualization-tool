// The core hall: where things stand, how packets pass the UPF, and the story of one phone that plays there.
// H turns the hall's own coordinates (see blender/hall.py) into those of the page: x right, y back, z up.
window.H=(x,y,z)=>[.7*x-1.7,.7*y+2.9,.7*z-.86];
{
// Machines: where a message arrives, in the hall's coordinates.
const X={ausf:-19.5,udm:-15,udr:-10.6,pcf:-6,chf:-1.8,nrf:3.4,nssf:11.4,scp:15.7,nwdaf:20};
const SPOT={amf:H(-11.2,4.8,8.7),smf:H(6.8,5.2,11.7),n2:H(-24,2.6,7),upf:H(6.8,-4.6,4.4)};
for(const k in X)SPOT[k]=H(X[k],9.6,12.6);
// A request flies in an arc from one machine to another.
const arc=(a,b,h=1.7)=>{const p=SPOT[a],q=SPOT[b];return[...Array(11)].map((_,i)=>{const u=i/10;return[p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u,p[2]+(q[2]-p[2])*u+4*h*u*(1-u)]})};
const N2=[H(-24.4,2.6,7),H(-15.6,2.6,7),H(-13,3.4,8),SPOT.amf];
const N4=[SPOT.smf,H(6.8,1.8,8.9),H(6.8,-1.5,8.9),H(6.8,-1.5,4.3),H(6.8,-4.6,4.3)];
const back=p=>[...p].reverse();
// The outline that lights up when a message arrives: middle, width, depth.
const FRAME={amf:[...H(-11.2,5.6,6.48),8.4,4.6],smf:[...H(6.8,5.2,6.48),5,4.2],upf:[...H(.7,-7.4,.08),17,7.4],phone:[-17.8,-10,-.8,2,1.5],gnb:[-17.8,-7.4,-.8,2.9,2.2],gnb2:[-12.6,-7.4,-.8,2.9,2.2]};
for(const k in X)FRAME[k]=[...H(X[k],10.9,10.22),2.7,2.1];
window.HALL_MAP={X,SPOT,FRAME,arc,N2,N4,
 // The two lanes: y, height, the direction, where the wrapper comes off or goes on, and the numbered gates.
 lanes:{up:{y:-10.2,way:1,ring:-4.2,gates:[-7.8,-4.2,.2,4.6,9]},down:{y:-4.6,way:-1,ring:-7.6,gates:[9,4.6,.2,-3.9,-7.6]}},z:.82,from:-24.8,to:24.5,gap:4.93,speed:2.3};
// One phone at a time: say: the "right now" line. go: messages in order [path, the machine it reaches]. hold: seconds to stay.
window.STORY=[
 {say:'A phone asks to join. The base station passes its message to the AMF.',go:[[N2,'amf']]},
 {say:'The AMF asks the AUSF to check who it is.',go:[[arc('amf','ausf'),'ausf']]},
 {say:'The AUSF gets a challenge from the UDM, which looks up the subscriber.',go:[[arc('ausf','udm',1),'udm'],[arc('udm','udr',1),'udr']]},
 {say:'The phone sends the right answer, so it is checked in.',go:[[N2,'amf'],[arc('amf','ausf'),'match'],[arc('ausf','amf'),'tile']]},
 {say:'The NSSF helps to pick the slice that suits this phone.',go:[[arc('amf','nssf',2.6),'nssf'],[arc('nssf','amf',2.6),'amf']]},
 {say:'The AMF asks the NRF which SMF can take it.',go:[[arc('amf','nrf',2),'nrf'],[arc('nrf','amf',2),'amf']]},
 {say:'The AMF asks that SMF to open a session.',go:[[arc('amf','smf'),'smf']]},
 {say:'The PCF gives the SMF the rules on quality.',go:[[arc('smf','pcf'),'pcf'],[arc('pcf','smf'),'smf']]},
 {say:'The SMF sends its rules down N4 to the UPF.',go:[[N4,'rules']]},
 {say:'Packets flow through the UPF. None of them pass the AMF or SMF.',go:[],hold:7},
 {say:'The UPF reports what it counted, and the CHF adds it to the bill.',go:[[back(N4),'smf'],[arc('smf','chf',1.2),'chf']]}
];
}
