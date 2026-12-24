// The six step-by-step sequences. Positions use the model's axes: x right, y back, z up.
// A step: t title, p plain text, v camera view, on highlighted parts, ok parts that passed a check (teal),
// m messages in order [path, kind], s what changes on the board, late what changes after message number `after`,
// x expert detail [message, link, protocol].
{
const PH=[-18.1,.3,1.6],PH2=[-18.1,-7.7,1.6],M1=[-13.7,.2,3.2],M2=[-13.7,-7.8,3.2],A=[-4.2,3,3.75],F=[.6,3,3.75],B=x=>[x,5,3.75];
const climb=x=>[[x,5.3,3.75],[x,5.35,5],[x,6.4,5],[x,7.05,5.35]],rev=p=>[...p].reverse();
const PORT=[[-8.9,3,3.45],[-7.2,3,3.75],A];
const AIR=[PH,[-16.8,.3,3.4],[-15.2,.2,3.9],M1],AIR2=[PH2,[-16.8,-7.7,3.4],[-15.2,-7.8,3.9],M2];
const UP1=[M1,[-13.4,1.6,1.4],[-12.7,3,-.3],[-11.3,3,-.1],[-10,3,1.5],...PORT],UP2=[M2,[-13.3,-6.4,1.4],[-12.7,-5.2,-.4],[-11.7,-3.4,-.6],[-11.1,-.8,-.6],[-10.4,1.4,0],[-9.2,2.7,2.7],[-7.2,3,3.75],A];
const AS=[A,B(-4.2),B(.6),F],N4=[F,[1.5,3,3.75],[1.5,-1.5,3.8],[1.5,-1.55,2.1]];
const fromS=x=>[F,B(.6),B(x),...climb(x)],fromA=x=>[A,B(-4.2),B(x),...climb(x)],AU=[...rev(climb(-6.2)),B(-6.2),B(-4.8),...climb(-4.8)];
const U=-1.92,D=-1.08,UPF=[1.3,U,.7],UPFd=[1.3,D,.7];
const N3=(m,y,s)=>[m,...(s===1?[[-13.2,y+.3,1.2],[-12.7,y,-.1],[-11.6,y,-.1]]:[[-13.2,-6.6,1.2],[-12.7,y-5,-.1],[-11.3,y-2.6,-.3]]),[-10.4,y,.2],[-9.3,y,.4],[-2,y,.4],[-1,y,.7],[1.3,y,.7]];
const N3U=N3(M1,U,1),N3D=rev(N3(M1,D,1)),N3D2=rev(N3(M2,D,2)),N6U=[UPF,[3.5,U,.7],[4.4,U,.4],[9.4,U,.4],[11.5,U-.1,-.3],[15,U-.2,-.4]],N6D=rev(N6U.map(p=>[p[0],p[1]-U+D,p[2]]));
const HO=[M1,[-14.4,-2,3.7],[-14.4,-5.6,3.7],M2];
const all={t:[-5.4,1.4,1],d:[-.18,-1,.72],r:15.8},left={t:[-11,1.6,1.8],d:[-.2,-1,.6],r:8.6},top={t:[-1.8,3.4,3.8],d:[-.25,-1,.8],r:5.4},back={t:[-1.9,4.8,4.3],d:[-.15,-1,.9],r:5.2},
 ident={t:[-4.6,5,4.4],d:[-.1,-1,.9],r:4.2},smf={t:[.6,2.8,4.1],d:[-.45,-1,.62],r:3.2},n4={t:[1.2,.6,2.2],d:[-.42,-1,.55],r:4.4},n2={t:[-8.6,2,2],d:[-.2,-1,.62],r:7.6},upf={t:[1.4,-1.5,.8],d:[-.5,-1,.6],r:4},n3={t:[-6.5,-.8,1],d:[-.25,-1,.65],r:9.6},right={t:[5.4,-1.2,.9],d:[-.3,-1,.65],r:7.4},
 phone={t:[-17,.4,1.4],d:[-.25,-1,.45],r:3.4},wide={t:[-6.2,-2.4,.6],d:[-.2,-1,.85],r:17},cells={t:[-14.6,-3.6,1.2],d:[-.45,-1,.75],r:7.4},ho={t:[-8,-2.6,1],d:[-.2,-1,.8],r:12};
const HTTP='HTTP/2 and JSON',on={laneU:1,laneD:1,rules:1,card:1,tile:1};
window.SEQUENCES=[
{id:'registration',n:'Registration',q:'How a phone checks in',src:'TS 23.502 §4.2.2.2.2',start:{},steps:[
 {t:'The phone asks to join',p:'It has just been switched on. The base station picks an AMF and forwards the request.',v:all,on:['phone','gnb','amf'],m:[[AIR],[UP1]],x:['Registration Request','N1, carried inside N2','NAS, in NGAP']},
 {t:'The AMF looks for earlier records',p:'If the phone had moved here from another AMF, this one would ask the old AMF for its details. This phone is new, so there is nobody to ask.',v:top,on:['amf'],m:[],x:['Namf_Communication_UEContextTransfer, only if there is an old AMF','N14, between AMFs',HTTP]},
 {t:'The AMF asks who it is',p:'The phone answers with a concealed identity, so its permanent one is not normally sent in the open.',v:all,on:['amf','phone'],m:[[rev(UP1)],[rev(AIR)],[AIR],[UP1]],x:['Identity Request and Identity Response, carrying the SUCI','N1','NAS']},
 {t:'The network and phone prove themselves',p:'The AMF picks an AUSF, and each side checks the other. The Authentication sequence shows this in full.',v:ident,on:['amf','ausf'],m:[[fromA(-6.2)],[rev(fromA(-6.2))]],x:['Nausf_UEAuthentication_Authenticate','N12',HTTP]},
 {t:'Their messages are now protected',p:'The AMF switches on security. From here, signalling between the phone and the AMF is integrity protected, and normally encrypted too.',v:all,on:['amf','phone'],ok:['amf','phone'],m:[[rev(UP1)],[rev(AIR)],[AIR],[UP1]],x:['Security Mode Command and Security Mode Complete','N1','NAS']},
 {t:'The AMF signs in with the records',p:'It tells the UDM that it now serves this phone, and fetches what the customer has subscribed to.',v:ident,on:['amf','udm'],m:[[fromA(-4.8)],[rev(fromA(-4.8))]],x:['Nudm_UECM_Registration, then Nudm_SDM_Get','N8',HTTP]},
 {t:'The AMF gets the house rules',p:'If the operator uses them, the PCF supplies rules on access and movement.',v:back,on:['amf','pcf'],m:[[fromA(-1.6)],[rev(fromA(-1.6))]],x:['Npcf_AMPolicyControl_Create','N15',HTTP]},
 {t:'The phone is registered',p:'It gets a temporary identity and a list of areas where it can move without checking in again. It is known, but not online: the lower deck is still dark.',v:all,on:['amf','phone'],m:[[rev(UP1)],[rev(AIR)]],s:{tile:1},x:['Registration Accept, carrying the 5G-GUTI and registration area','N1','NAS']}]},
{id:'authentication',n:'Authentication',q:'How both sides prove who they are',src:'TS 33.501 §6.1.3.2',start:{},steps:[
 {t:'The UDM writes a challenge',p:'It holds the same secret key as the SIM. It makes a random challenge, a proof that the network is genuine and the answer it expects.',v:ident,on:['udm','ausf'],m:[[rev(AU)]],x:['Nudm_UEAuthentication_Get response, with RAND, AUTN and XRES*','N13',HTTP]},
 {t:'The AUSF keeps the answer',p:'It passes on the challenge and the proof, but only a hash of the expected answer.',v:ident,on:['ausf','amf'],m:[[rev(fromA(-6.2))]],x:['Nausf_UEAuthentication_Authenticate response, with RAND, AUTN and HXRES*','N12',HTTP]},
 {t:'The challenge goes to the phone',p:'The AMF sends the challenge and the proof. The secret key itself is never sent.',v:all,on:['amf','phone'],m:[[rev(UP1)],[rev(AIR)]],x:['Authentication Request, with RAND and AUTN','N1','NAS']},
 {t:'First check: the phone checks the network',p:'The SIM tests the proof with its own copy of the key. A fake network could not have made it.',v:phone,on:['phone'],ok:['phone'],m:[],x:['No message: the SIM verifies AUTN','None','None']},
 {t:'The phone answers',p:'It works out its answer from the challenge and the key, and sends only the answer.',v:all,on:['phone','amf'],m:[[AIR],[UP1]],x:['Authentication Response, with RES*','N1','NAS']},
 {t:'Second check: the serving network',p:'The AMF, acting as the SEAF, hashes the answer and compares it with the hash it was given.',v:top,on:['amf'],ok:['amf'],m:[],x:['No message: HRES* is compared with HXRES*','None','None']},
 {t:'Third check: the home network',p:'The AUSF compares the full answer with the one it kept. When roaming, this stops a visited network from claiming a customer who is not there.',v:ident,on:['amf','ausf'],ok:['ausf'],m:[[fromA(-6.2)]],x:['Nausf_UEAuthentication_Authenticate, with RES*','N12',HTTP]},
 {t:'The AUSF releases an anchor key',p:'The keys that protect signalling and data are derived from it. The phone works out the same keys by itself.',v:ident,on:['ausf','amf'],ok:['ausf','amf','phone'],m:[[rev(fromA(-6.2))]],x:['Nausf_UEAuthentication_Authenticate response, with K_SEAF','N12',HTTP]}]},
{id:'session',n:'Session setup',q:'How a phone gets online',src:'TS 23.502 §4.3.2.2.1',start:{tile:1},steps:[
 {t:'The phone asks to go online',p:'It names the network it wants, such as the internet, and a slice. The base station passes the request to the AMF without acting on it.',v:all,on:['phone','gnb','amf'],m:[[AIR],[UP1]],x:['PDU Session Establishment Request','N1, carried inside N2','NAS, in NGAP']},
 {t:'The AMF passes it to an SMF',p:'The AMF looks after the phone, not its data sessions. It picks an SMF and hands the request over.',v:top,on:['amf','smf'],m:[[AS]],x:['Nsmf_PDUSession_CreateSMContext','N11',HTTP]},
 {t:'The SMF checks what is allowed',p:'It asks the UDM what this customer has subscribed to, and the PCF which quality rules apply.',v:back,on:['smf','udm','pcf'],m:[[fromS(-4.8)],[rev(fromS(-4.8))],[fromS(-1.6)],[rev(fromS(-1.6))]],x:['Nudm_SDM_Get, then Npcf_SMPolicyControl_Create','N10 and N7',HTTP]},
 {t:'The SMF picks a UPF and an IP address',p:'A new session card appears. It ties together the phone, its address and the UPF that will carry its data.',v:smf,on:['smf'],m:[],s:{card:1},x:['No message: a decision inside the SMF','None','None']},
 {t:'The SMF programs the UPF, first time',p:'Four rules go down to the UPF: find, send, limit and count. The uplink end of the tunnel now exists, but the UPF does not yet know where to send replies.',v:n4,on:['smf','upf'],m:[[N4],[rev(N4)]],late:{laneU:1,rules:1},after:1,x:['Session Establishment Request and Response','N4','PFCP']},
 {t:'The SMF reports back to the AMF',p:'It sends the accept message for the phone, the quality settings and the UPF’s tunnel address.',v:top,on:['smf','amf'],m:[[rev(AS)]],x:['Namf_Communication_N1N2MessageTransfer','N11',HTTP]},
 {t:'The AMF tells the base station',p:'The base station now knows where to send this phone’s data: the UPF’s end of the tunnel.',v:n2,on:['amf','gnb'],m:[[rev(UP1)]],x:['PDU Session Resource Setup Request','N2','NGAP']},
 {t:'The phone gets its answer',p:'The base station sets up the radio for the session and delivers the accept message.',v:left,on:['gnb','phone'],m:[[rev(AIR)]],x:['RRC Reconfiguration, carrying PDU Session Establishment Accept','Radio','RRC, with NAS inside']},
 {t:'The base station sends its own address',p:'It returns its end of the tunnel, through the AMF, to the SMF. The phone can already send. Replies cannot come back yet.',v:all,on:['gnb','amf','smf'],m:[[UP1],[AS]],s:{pU:1},x:['PDU Session Resource Setup Response, then Nsmf_PDUSession_UpdateSMContext','N2, then N11','NGAP, then HTTP/2 and JSON']},
 {t:'The SMF programs the UPF again',p:'Now the UPF knows where replies should go, so the downlink opens. The phone is online, and its data never touches the AMF or SMF.',v:all,on:['smf','upf'],m:[[N4],[rev(N4)]],late:{laneD:1,pD:1},after:1,x:['Session Modification Request and Response','N4','PFCP']}]},
{id:'packet',n:'A packet’s journey',q:'How a web page loads',src:'TS 23.501 §5.7.1 and §5.8',start:on,steps:[
 {t:'Up: the phone sends a packet',p:'The phone matches it to a QoS flow, which sets how it is treated, and sends it over the radio.',v:left,on:['phone','gnb'],m:[[AIR,'data']],x:['User packet, matched to a QoS flow (QFI)','Radio','SDAP, PDCP, RLC, MAC, PHY']},
 {t:'Up: the base station wraps it',p:'It puts the whole packet in an outer one, addressed to the UPF. The sleeve carries the tunnel number and the flow number.',v:n3,on:['gnb','upf'],m:[[N3U,'tunnel']],x:['User packet with TEID and QFI','N3','GTP-U, UDP port 2152']},
 {t:'Up: the UPF applies its rules',p:'It finds the matching rule, removes the sleeve, applies the speed limit and counts the bytes.',v:upf,on:['upf'],m:[[[[-.4,U,.7],[3.2,U,.7]],'data']],x:['PDR, then the FAR, QER and URR it points to','Inside the UPF','Rules installed earlier over PFCP']},
 {t:'Up: out to the internet',p:'The original packet leaves with the phone’s own IP address still on it.',v:right,on:['upf'],m:[[N6U,'data']],x:['User packet','N6','Usually plain IP']},
 {t:'Down: the reply comes to the UPF',p:'The reply is addressed to the phone’s IP address. That address leads to the UPF, wherever the phone is.',v:right,on:['upf'],m:[[N6D,'data']],x:['User packet','N6','Usually plain IP']},
 {t:'Down: the UPF finds the session',p:'It matches the address to this phone’s session and picks the QoS flow.',v:upf,on:['upf'],m:[[[[3.2,D,.7],[-.4,D,.7]],'data']],x:['PDR match on the phone’s IP address','Inside the UPF','Rules installed earlier over PFCP']},
 {t:'Down: wrapped for the right base station',p:'The new sleeve carries the tunnel number of the phone’s current base station.',v:n3,on:['upf','gnb'],m:[[N3D,'tunnel']],x:['User packet with TEID and QFI','N3','GTP-U, UDP port 2152']},
 {t:'Down: over the radio to the phone',p:'The base station removes the sleeve and sends the packet. Look at the upper deck: the AMF and SMF did nothing at all.',v:all,on:['gnb','phone'],m:[[rev(AIR),'data']],x:['User packet','Radio','SDAP, PDCP, RLC, MAC, PHY']}]},
{id:'idle',n:'Idle and paging',q:'How a sleeping phone is woken',src:'TS 23.502 §4.2.6 and §4.2.3',start:on,steps:[
 {t:'The phone goes quiet',p:'The base station notices that nothing is being sent, and asks the AMF to release the connection.',v:all,on:['gnb','amf'],m:[[UP1]],x:['UE Context Release Request','N2','NGAP']},
 {t:'The connection is released',p:'The AMF agrees. The phone’s radio link and its N2 connection are both let go, which saves battery.',v:all,on:['amf','gnb','phone'],m:[[rev(UP1)],[rev(AIR)]],x:['UE Context Release Command, then RRC Release','N2, then radio','NGAP, then RRC']},
 {t:'The UPF forgets the base station',p:'The AMF tells the SMF, and the SMF tells the UPF to drop the base station’s tunnel address.',v:n4,on:['amf','smf','upf'],m:[[AS],[N4]],late:{laneU:0,laneD:0},after:2,x:['Nsmf_PDUSession_UpdateSMContext, then Session Modification Request','N11, then N4','HTTP/2 and JSON, then PFCP']},
 {t:'The session itself stays',p:'The lane is dark, but the session card is still there. The phone keeps its IP address while it sleeps.',v:all,on:['smf'],m:[],x:['No message: the PDU session is kept, without a path to the base station','None','None']},
 {t:'A packet arrives for it',p:'The UPF has no base station to send it to, so it holds the packet.',v:right,on:['upf'],m:[[N6D,'data']],late:{held:1},after:1,x:['User packet, buffered under the FAR','N6','Usually plain IP']},
 {t:'The UPF tells the SMF',p:'It reports that data is waiting.',v:n4,on:['upf','smf'],m:[[rev(N4)]],x:['Session Report Request','N4','PFCP']},
 {t:'The SMF asks the AMF to find the phone',p:'The SMF knows the session. Only the AMF knows roughly where the phone is.',v:top,on:['smf','amf'],m:[[rev(AS)]],x:['Namf_Communication_N1N2MessageTransfer','N11',HTTP]},
 {t:'The AMF pages a whole area',p:'It knows the area but not the cell, so every base station in that area calls. Two are shown here.',v:ho,on:['amf','gnb','gnb2'],m:[[rev(UP1)],[rev(UP2)]],late:{page:1},after:1,x:['Paging','N2, then radio','NGAP, then RRC']},
 {t:'The phone wakes and answers',p:'It hears its temporary identity being called and replies through the cell it is in.',v:all,on:['phone','gnb','amf'],m:[[AIR],[UP1]],s:{page:0},x:['Service Request','N1, carried inside N2','NAS, in NGAP']},
 {t:'The path is rebuilt',p:'The SMF gives the UPF the base station’s new tunnel address. The lane lights again and the held packet is delivered.',v:all,on:['smf','upf','phone'],m:[[AS],[N4],[N3D,'tunnel'],[rev(AIR),'data']],late:{laneU:1,laneD:1,held:0},after:2,x:['Nsmf_PDUSession_UpdateSMContext, then Session Modification Request','N11, then N4','HTTP/2 and JSON, then PFCP']}]},
{id:'handover',n:'Handover',q:'How the path follows a moving phone',src:'TS 23.502 §4.9.1.2.2',start:{...on,tun:1},steps:[
 {t:'The phone reaches a new base station',p:'The two base stations have already arranged the move between themselves. The bright tunnel still leads to the old one, which passes waiting data across.',v:cells,on:['phone','gnb2'],s:{at:1},m:[[AIR2],[HO,'data']],x:['Handover complete, with data forwarded between base stations','Radio and Xn','RRC, and GTP-U on Xn']},
 {t:'The new base station tells the AMF',p:'It says the phone is here now, and gives its own tunnel address.',v:ho,on:['gnb2','amf'],m:[[UP2]],x:['Path Switch Request','N2','NGAP']},
 {t:'The AMF tells the SMF',p:'It sends one request for each session the phone has. This phone has one.',v:top,on:['amf','smf'],m:[[AS]],x:['Nsmf_PDUSession_UpdateSMContext','N11',HTTP]},
 {t:'The SMF re-points the UPF',p:'It swaps the old tunnel address for the new one. Nothing else in the session changes.',v:n4,on:['smf','upf'],m:[[N4],[rev(N4)]],x:['Session Modification Request and Response','N4','PFCP']},
 {t:'The UPF switches tunnels',p:'It sends an end marker down the old tunnel, then uses the new one. The marker helps the new base station keep packets in order.',v:ho,on:['upf','gnb','gnb2'],m:[[N3D,'marker'],[N3D2,'tunnel']],late:{tun:2},after:1,x:['End marker, then user packets with the new TEID','N3','GTP-U']},
 {t:'The old base station is freed',p:'The AMF confirms, and the old base station lets go. The UPF never changed, so the phone kept its IP address throughout.',v:wide,on:['amf','gnb2','gnb'],m:[[rev(UP2)],[rev(HO)]],x:['Path Switch Request Acknowledge, then UE Context Release','N2, then Xn','NGAP, then XnAP']}]}
];
// Four moments of the guided tour that play on the board (see tour.js).
window.TOUR_BOARD={id:'tour',n:'Guided tour',src:'',start:{card:1,tile:1},steps:[
 {v:all,on:['phone','gnb','amf','smf'],m:[[AIR],[UP1],[AS]]},
 {v:n4,on:['smf','upf'],m:[[N4],[rev(N4)]],late:{laneU:1,laneD:1,rules:1,tun:1},after:1},
 {v:cells,on:['phone','gnb','gnb2'],m:[[HO],[AIR2]],s:{at:1,laneU:1,laneD:1,rules:1,tun:1},late:{tun:2},after:1},
 {v:wide,on:['phone','gnb2','amf','smf','upf'],m:[[rev(UP2)],[rev(AIR2)],[AS],[N4]],s:{at:1,laneU:1,laneD:1,rules:1,tun:2},late:{laneU:0,laneD:0,rules:0,tun:0},after:3}]};
window.TUNNELS={1:N3D,2:N3D2};
}
