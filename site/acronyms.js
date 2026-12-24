// What every acronym stands for. Click one in the text and a small card opens beside it.
// To add an acronym, add a line to ACRONYMS: [the full name, what it means in plain words].
{
window.ACRONYMS={
 // the phone, and the five steps that prepare each packet
 '5G':['Fifth generation','The fifth generation of mobile networks, after 4G.'],
 '3GPP':['3rd Generation Partnership Project','The group that writes the standards for mobile networks.'],
 UE:['User Equipment','The phone, or any other device that connects to the network.'],
 SIM:['Subscriber Identity Module','The locked chip that proves which subscriber you are.'],
 SDAP:['Service Data Adaptation Protocol','Layer 1 of 5 in the phone. It labels each packet with the treatment it should get.'],
 PDCP:['Packet Data Convergence Protocol','Layer 2 of 5 in the phone. It shrinks the header, then encrypts and numbers the packet.'],
 RLC:['Radio Link Control','Layer 3 of 5 in the phone. It cuts data to size and sends lost pieces again.'],
 MAC:['Medium Access Control','Layer 4 of 5 in the phone. It puts data into the time slots the base station has given.'],
 PHY:['Physical layer','Layer 5 of 5 in the phone. It turns bits into radio. This one is a shortened word, not initials.'],
 // radio
 gNB:['NR Node B','The 5G base station. NR, New Radio, is the name of 5G’s radio, and “Node B” was a base station in 3G. The g is often read as “next generation”.'],
 RU:['Radio Unit','The part of the base station on the mast that sends and receives radio.'],
 DU:['Distributed Unit','The part of the base station that does the fast, time-critical work.'],
 CU:['Central Unit','The part of the base station that does the slower work, often for several sites.'],
 'CU-CP':['Central Unit, Control Plane','The half of the central unit that handles connections.'],
 'CU-UP':['Central Unit, User Plane','The half of the central unit that handles packets.'],
 'O-RAN':['Open Radio Access Network','An industry group that defines open links between the parts of a base station.'],
 SM:['Session Management','Everything about setting up and changing data sessions.'],
 ID:['Identifier','A name or number that tells one thing from another. This one is a shortened word, not initials.'],
 AN:['Access Network','The radio side of the network: the base stations.'],
 HARQ:['Hybrid Automatic Repeat Request','Fast repair: a damaged piece is sent again and combined with the first try.'],
 CQI:['Channel Quality Indicator','The phone’s score for its signal, from 0 to 15.'],
 MIMO:['Multiple Input, Multiple Output','Using many antennas at once, to send several streams or serve several phones.'],
 QPSK:['Quadrature Phase Shift Keying','A sturdy way to send 2 bits in each radio symbol.'],
 '256QAM':['256-state Quadrature Amplitude Modulation','A dense way to send 8 bits in each radio symbol. It needs a clear signal.'],
 MHz:['Megahertz','A million cycles each second. Radio bands are measured in it.'],
 GHz:['Gigahertz','A billion cycles each second, or 1,000 MHz.'],
 // the core functions
 AMF:['Access and Mobility Management Function','The reception desk: it checks phones in and keeps track of their area.'],
 SMF:['Session Management Function','The session planner: it sets up data sessions and gives phones their IP address.'],
 UPF:['User Plane Function','The part of the core that carries your packets.'],
 AUSF:['Authentication Server Function','Runs the check that proves a phone is real.'],
 UDM:['Unified Data Management','Knows each subscriber and creates the challenge that checks the SIM.'],
 UDR:['Unified Data Repository','Stores the data that other functions work with.'],
 PCF:['Policy Control Function','Decides the rules on quality and access.'],
 CHF:['Charging Function','Receives usage reports, so that the bill is right.'],
 NRF:['Network Repository Function','The directory in which core functions find each other.'],
 NSSF:['Network Slice Selection Function','Chooses the network slices that fit a phone.'],
 SCP:['Service Communication Proxy','An optional relay for calls between core functions.'],
 NWDAF:['Network Data Analytics Function','Studies data about the network and shares what it finds.'],
 SEPP:['Security Edge Protection Proxy','The guarded gate between two operators.'],
 NEF:['Network Exposure Function','Lets outside applications use network features safely.'],
 AF:['Application Function','An application that asks the core for something, such as better quality.'],
 SEAF:['Security Anchor Function','Holds the key made at check-in, from which later keys are made. It works with the AMF.'],
 // packets, tunnels and rules
 PDU:['Protocol Data Unit','One unit of data, such as a packet. A PDU session is the phone’s connection to a data network.'],
 QoS:['Quality of Service','The treatment that traffic is promised, such as how long it may take.'],
 '5QI':['5G QoS Identifier','A number that sums up how a stream of packets is treated.'],
 QFI:['QoS Flow Identifier','The label that says which quality stream a packet belongs to.'],
 PDR:['Packet Detection Rule','The rule in the UPF that recognises a packet.'],
 FAR:['Forwarding Action Rule','The rule in the UPF that says where a packet goes.'],
 QER:['QoS Enforcement Rule','The rule in the UPF that limits speed and marks quality.'],
 URR:['Usage Reporting Rule','The rule in the UPF that counts traffic.'],
 PFCP:['Packet Forwarding Control Protocol','The language in which the SMF gives the UPF its rules.'],
 'GTP-U':['GPRS Tunnelling Protocol, User Plane','Wraps your packet inside another one on its way through the network. GPRS is a mobile data system from the 2G years.'],
 TEID:['Tunnel Endpoint Identifier','The number that says which session a wrapped packet belongs to.'],
 SSC:['Session and Service Continuity','What happens to a session when the phone moves far away.'],
 // messages, identity and keys
 NAS:['Non-Access Stratum','The conversation between the phone and the AMF. The base station only passes it on.'],
 RRC:['Radio Resource Control','The conversation between the phone and the base station.'],
 NGAP:['NG Application Protocol','The language between the base station and the AMF. NG is the name of the link between the radio side and the core.'],
 XnAP:['Xn Application Protocol','The language between two base stations. Xn is the name of the link between them.'],
 '5G-AKA':['5G Authentication and Key Agreement','The check in which phone and network each prove that they know the same secret.'],
 SUCI:['Subscription Concealed Identifier','Your subscriber identity in hidden form.'],
 '5G-GUTI':['5G Globally Unique Temporary Identifier','A temporary name for the phone, used in place of its real identity.'],
 RAND:['Random challenge','A random number the network sends to test the SIM. This one is a shortened word, not initials.'],
 AUTN:['Authentication Token','Proves to the SIM that the network is genuine.'],
 'RES*':['Response','The phone’s answer to the challenge. The star marks the 5G version.'],
 'XRES*':['Expected Response','The answer that the home network expects from the phone.'],
 'HRES*':['Hash of the Response','A scrambled copy of the phone’s answer, made so that it can be compared.'],
 'HXRES*':['Hash of the Expected Response','A scrambled copy of the expected answer. It allows a check without giving the answer away.'],
 CK:['Cipher Key','A key made by the SIM and used to make the 5G keys.'],
 IK:['Integrity Key','A key made by the SIM and used to make the 5G keys.'],
 // from the internet
 IP:['Internet Protocol','The rules for addressing and carrying packets on the internet.'],
 UDP:['User Datagram Protocol','A simple way to send packets without waiting for a receipt.'],
 HTTP:['Hypertext Transfer Protocol','The language of the web. Core functions use it to call each other.'],
 HTTPS:['Hypertext Transfer Protocol Secure','The web’s language, sent through an encrypted connection.'],
 JSON:['JavaScript Object Notation','A simple text format for data.'],
 TLS:['Transport Layer Security','Encrypts a connection, as the padlock in a browser shows.'],
 DTLS:['Datagram Transport Layer Security','TLS for connections that send separate messages.'],
 IPsec:['Internet Protocol Security','Encrypts packets between two points in a network.'],
 OAuth:['Open Authorization','A way to give out passes that prove a program may ask for something.'],
 // 3GPP documents
 TS:['Technical Specification','A 3GPP document that sets the rules. The number says which one.'],
 TR:['Technical Report','A 3GPP document with studies and background.'],
 // names of links. These are labels, not initials.
 N1:['The link between the phone and the AMF','It carries signalling and travels through the base station.'],
 N2:['The link between the base station and the AMF','It carries signalling.'],
 N3:['The link between the base station and the UPF','It carries your packets, inside tunnels.'],
 N4:['The link between the SMF and the UPF','It carries packet rules down and reports up.'],
 N6:['The link between the UPF and the outside network','It carries your packets to and from the internet.'],
 N7:['The link between the SMF and the PCF','It carries the rules for a session.'],
 N8:['The link between the AMF and the UDM','It carries subscription data.'],
 N9:['The link between two UPFs','It carries your packets, inside tunnels.'],
 N10:['The link between the SMF and the UDM','It carries subscription data for sessions.'],
 N11:['The link between the AMF and the SMF','It carries session requests.'],
 N12:['The link between the AMF and the AUSF','It carries the identity check.'],
 N13:['The link between the AUSF and the UDM','It carries the data for the identity check.'],
 N14:['The link between two AMFs','It is used when a phone moves from one to the other.'],
 N15:['The link between the AMF and the PCF','It carries the rules on access.'],
 N32:['The link between two operators','It runs from one SEPP to the other.'],
 F1:['The link between the DU and the CU','It joins two parts of a split base station.'],
 E1:['The link between the two halves of the CU','It joins the control half and the packet half.']
};
const isLink=k=>/^[NEF]\d+$/.test(k),esc=s=>s.replace(/[*+.]/g,'\\$&');
const keys=Object.keys(ACRONYMS).sort((a,b)=>b.length-a.length);
// A whole word, also with a plural s. Not part of a longer name such as Nsmf_PDUSession, but K_AUSF and 256QAM count.
const word=new RegExp('(?<![A-Za-z0-9*-])(?<![A-Za-z]{2}_)('+keys.map(esc).join('|')+')(?=s?(?![A-Za-z0-9*_]))','g');
const el=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text)e.textContent=text;return e};
const skip='button,summary,a,input,label,script,style,.acard,.fullname';

// Turns the acronyms in an element's text into buttons, each one once per paragraph to keep the text calm.
// Buttons that move you around keep their own job.
function mark(root){const walk=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),found=[];
 while(walk.nextNode()){const n=walk.currentNode;if(!n.parentElement.closest(skip)&&n.data.search(word)>=0)found.push(n)}
 for(const n of found){const bits=document.createDocumentFragment();let at=0;
  const block=n.parentElement.closest('p,h1,h2,h3,dd,dt,li,td')||n.parentElement,had=new Set([...block.querySelectorAll('.ac')].map(b=>b.dataset.ac));
  for(const m of n.data.matchAll(word)){if(had.has(m[0]))continue;had.add(m[0]);const lead=n.data.slice(at,m.index),hold=/[(\u201c]$/.test(lead);bits.append(hold?lead.slice(0,-1):lead);const b=el('button','ac',m[0]);b.type='button';b.dataset.ac=m[0];b.setAttribute('aria-haspopup','dialog');if(hold){const keep=el('span','keep',lead.slice(-1));keep.append(b);bits.append(keep)}else bits.append(b);at=m.index+m[0].length}
  if(at){bits.append(n.data.slice(at));n.replaceWith(bits)}}}
// A place named after an acronym, such as AMF, shows the full name under its heading.
function name(){for(const h of document.querySelectorAll('#heading,.detail h2')){const k=/^([^:]+)(:|$)/.exec(h.textContent)?.[1],full=ACRONYMS[k]?.[0]||'',after=h.closest('.top')||h;let p=after.nextElementSibling;
 if(!p?.classList.contains('fullname')){if(!full)continue;p=el('p','fullname');after.after(p)}if(p.textContent!==full)p.textContent=full;p.hidden=!full}}

let card=null,opener=null;
function shut(focus){if(!card)return;card.remove();card=null;opener?.removeAttribute('aria-expanded');if(focus&&opener?.isConnected)opener.focus();opener=null}
function open(b){const same=opener===b;shut();if(same)return;opener=b;b.setAttribute('aria-expanded','true');const k=b.dataset.ac,[full,what]=ACRONYMS[k];
 card=el('div','acard');card.setAttribute('role','dialog');card.setAttribute('aria-label',k);card.tabIndex=-1;
 card.append(el('p','aname',k),el('p','afull',full),el('p','',what));if(isLink(k))card.append(el('p','anote',k+' is a label for this link, not a set of initials.'));
 document.body.append(card);
 const r=b.getBoundingClientRect(),w=card.offsetWidth,h=card.offsetHeight;
 card.style.left=Math.max(8,Math.min(innerWidth-w-8,r.left+r.width/2-w/2))+'px';card.style.top=(r.top-h-8>=8?r.top-h-8:Math.min(innerHeight-h-8,r.bottom+8))+'px';card.focus({preventScroll:true})}
document.addEventListener('click',e=>{const b=e.target.closest?.('.ac');if(b){e.preventDefault();open(b)}else if(card&&!card.contains(e.target))shut()});
// First in line for Escape, so that it closes the card and does not also leave the place.
addEventListener('keydown',e=>{if(e.key==='Escape'&&card){e.stopImmediatePropagation();shut(true)}},true);
addEventListener('scroll',e=>{if(card&&!card.contains(e.target))shut()},true);addEventListener('resize',()=>shut());

// The page replaces its text as you move around, so new text is marked as it appears.
const watch=new MutationObserver(list=>{for(const root of new Set(list.map(m=>m.target.nodeType===1?m.target:m.target.parentElement)))if(root?.isConnected&&!root.closest('.acard'))mark(root);name()});
const start=()=>{for(const root of[document.getElementById('panel'),document.getElementById('flat')])if(root){mark(root);name();watch.observe(root,{childList:true,subtree:true,characterData:true})}};
document.readyState==='loading'?addEventListener('DOMContentLoaded',start):start();
}
