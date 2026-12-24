// The guided tour: what happens when you tap play. It follows the ten steps of the source document.
// go: a place to visit (option: which of its controls to pick) or board: a moment of TOUR_BOARD in sequences.js.
// c: how long this really takes, where the source gives a figure. x: expert detail [what, source].
window.TOUR=[
 {go:'phone',t:'The phone wakes up',p:'You tap play on a tram. The phone is registered but resting, so it first sends a short radio call and wins its turn to talk.',x:['Random access: a preamble, then a reply with a time slot','TS 38.300 §9.2.6']},
 {board:0,t:'It asks for service',p:'A request goes to the AMF, the reception desk. The AMF asks the SMF to switch the data path back on. The session from earlier still exists.',x:['Service Request (NAS) over N1, then a call from the AMF to the SMF','TS 23.502 §4.2.3.2']},
 {board:1,t:'The path is rebuilt',p:'The SMF tells the UPF where the phone is now, and the lanes light up. The base station sets up the radio side and starts encryption.',x:['PFCP session modification over N4. N3 gets its tunnel back','TS 23.502 §4.2.3.2']},
 {go:'layers',t:'Your request gets packed',p:'The request for the video goes down five layers in the phone: labelled, sealed, cut to size, queued and sent.',x:['SDAP, PDCP, RLC, MAC and PHY','TS 38.300 §6']},
 {go:'rings',t:'It crosses the core',p:'The base station puts the packet in a tunnel to the UPF. The UPF takes the wrapper off and sends it on to the internet.',x:['GTP-U on N3, plain IP on N6','TS 29.281']},
 {go:'qos',option:1,t:'The video comes back',p:'Video packets reach the UPF and join a lane for buffered video. It can wait a little, because your phone stores a few seconds ahead.',c:'Up to 300 ms allowed, from UPF to phone',x:['QoS flow with 5QI 9','TS 23.501 Table 5.7.4-1']},
 {go:'antenna',t:'The air is shared',p:'Many times a second, the base station decides who gets which slot and which beam: you, or someone else in the cell.',c:'One slot lasts 0.5 ms at 30 kHz spacing',x:['The scheduler picks resource blocks, modulation and beams','TS 38.300 §5.1 and §6.2']},
 {go:'air',option:1,t:'Damaged pieces are sent again',p:'Radio is never perfect. When a tile arrives broken, here in red, only that tile is repeated, so the video keeps playing.',x:['HARQ repeats quickly in MAC. RLC catches what is left','TS 38.300 §6.2 and §6.3']},
 {board:2,t:'The tram turns a corner',p:'Another base station is now stronger, so the phone moves over and the tunnel follows. The UPF stays the same, and so does your address.',c:'Data pauses for tens of milliseconds, hidden by the video buffer',x:['Xn handover, then a path switch through the AMF and SMF','TS 23.502 §4.9.1.2']},
 {board:3,t:'The phone rests',p:'You stop watching. Here the phone goes fully idle: the AMF releases the connection, the SMF tells the UPF, and the lanes go dark until next time.',x:['AN Release. If the phone only goes inactive, the core normally isn’t involved','TS 23.502 §4.2.6']}
];
