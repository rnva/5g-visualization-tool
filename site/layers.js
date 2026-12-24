// The layers: other ways to look at the same network. Positions use the model's axes: x right, y back, z up.
{
const D=[-.62,-1,.72];
// Each protected link. path and w: its sleeve. v: view. core: it lies in the core building. bare: no protection by the network.
// k: the keys. s: plain text. x: expert detail.
const LINKS=[
 {id:'nas',n:'Phone to AMF',w:.5,path:[[-93,-17.6,12],[-82,-12.2,21.5],[-70,-2,22.5],[-60.6,5.4,18.6],[-60.6,6.6,9.3],[-60.6,3.3,9.2],[-60.6,3.2,-.4],[-60.6,.1,-.5],[-60.6,-.3,-1.6],[-58,-.5,-1.75],[-32,-.5,-1.75],[-21.3,-.5,-.6],[-14.3,-.5,-.6],[-12.2,2.6,-.2],[-10.4,3,1.2],[-8.9,3,3.45],[-7.2,3,3.9],[-4.2,3,3.9]],pin:[-70,-2,23],v:{t:[-46,-4,7],d:[-.45,-1,.55],r:52},
  k:'NAS keys, from K_AMF',s:'Signalling between the phone and the AMF is sealed all the way. The base station passes it on without opening it.',x:'Integrity protection is required, with narrow exceptions such as emergency calls. Encryption is the operator’s choice (TS 33.501 §6.4). The keys come from the SIM’s secret.'},
 {id:'radio',n:'Phone to base station',w:1.1,path:[[-92.4,-17.7,11],[-82,-9,19.5],[-70,1,20.5],[-60.4,6.4,17]],pin:[-80,-7.5,20],v:{t:[-76,-6,13],d:[-.6,-1,.4],r:25},
  k:'RRC keys and user data keys, from K_gNB',s:'Your data and the radio signalling are sealed over the air. The seal ends at the base station, which opens it.',x:'PDCP applies it: RRC keys for signalling and separate keys for user data. The operator decides whether user data is encrypted and integrity protected (TS 33.501 §6.5 and §6.6).'},
 {id:'fibre',n:'Base station to core',w:1.25,path:[[-59.5,3.2,-.4],[-59.5,.1,-.5],[-59.5,-1.15,-1.7],[-58,-1.15,-1.85],[-32,-1.15,-1.85],[-25.6,-1.15,-1.85],[-21.3,-1.15,-.7],[-15,-1.15,-.7]],pin:[-42,-1.15,-1],v:{t:[-39,-1,-1],d:[-.2,-1,.5],r:25},
  k:'IPsec, with certificates',s:'N2 and N3 leave the operator’s building, so they travel in an encrypted tunnel. These keys have nothing to do with your SIM.',x:'IPsec must be supported on N2 and N3. Using it is up to the operator, who may rely on other protection such as locked, private fibre (TS 33.501 §9.2 and §9.3). N2 also supports DTLS.'},
 {id:'n4',n:'SMF to UPF',core:1,w:.3,path:[[.6,3,3.9],[1.5,3,3.9],[1.5,-1.5,3.9],[1.5,-1.55,2.1]],pin:[1.5,-.6,3.95],v:{t:[1.2,.6,2.4],d:[-.42,-1,.55],r:4.6},
  k:'IPsec, with certificates',s:'Whoever controls this link controls where data goes, so the SMF’s orders to the UPF are protected too.',x:'IPsec protects N4, unless it is secured another way, such as inside one locked site (TS 33.501 §9.9).'},
 {id:'sbi',n:'Inside the core',core:1,w:.3,path:[[-6.6,5,3.85],[6.2,5,3.85]],pin:[-.6,5,4],v:{t:[-.4,5,4],d:[-.2,-1,.85],r:6.6},
  k:'TLS, with certificates on both sides',s:'Core functions check each other’s certificate before they talk. A pass from the NRF then shows what each one may ask for.',x:'TLS on every service call, unless the network is protected another way, plus OAuth 2.0 tokens issued by the NRF (TS 33.501 §13.1 and §13.4.1).'},
 {id:'net',n:'Out to the internet',bare:1,w:1,path:[[4.5,-1.5,.4],[9.4,-1.5,.4],[11.5,-1.6,-.3],[20.6,-1.5,-1.4],[27,-1.5,-1.85],[39.4,-2,-.8],[56.9,-2,-.6]],pin:[27,-1.5,-.8],v:{t:[29,-1,-1],d:[-.4,-1,.62],r:27},
  k:'No key from the mobile network',s:'5G’s protection stops at the UPF. From here to the video server, it is up to the app. Most use HTTPS, the padlock you know from the browser.',x:'N6 is plain IP by default. An operator can add IPsec here, for example towards a company network.'}
];
// The coverage estimates of the source document: radius in km for the edge of service (−5 dB) and for a good signal (10 dB).
const BANDS=[{n:'Low, 700 MHz',c:'#7fb0de',km:[3.3,1.4],peak:227,a:'20 MHz, 25 m mast, 61 dBm'},{n:'Mid, 3.5 GHz',c:'#3f7fc4',km:[2.2,.9],peak:1740,a:'100 MHz, 25 m mast, 75 dBm'},{n:'High, 28 GHz',c:'#173f7a',km:[.37,.14],peak:2400,a:'400 MHz, 10 m mast, 60 dBm'}];
window.LENS={
 traffic:[['all','All traffic','Orange is user data, violet is signalling'],['sig','Signalling only','The messages that set things up'],['data','User data only','The video itself']],
 security:{n:'Security',q:'Which keys protect which link',h:'Who can read what?',s:'Teal marks each protected link. The padlocks show the two ends that check each other: your SIM and your home network. Pick a link.',v:{t:[-22,-1,1],d:D,r:74,k:.44,tall:{t:[-46,0,3],d:[-1.1,-.75,.85],r:46}},links:LINKS,locks:[[-93.5,-17,15.4],[-5.5,7.1,7.4]]},
 coverage:{n:'Coverage map',q:'How far each radio band reaches',h:'How far does one mast reach?',s:'To scale, 8 km across. Low bands reach far, high bands carry more.',v:{t:[0,0,-5],d:[-.28,-1,1.25],r:39,k:.8,tall:{t:[0,0,-5],d:[-.2,-1,1.7],r:37}},bands:BANDS,edge:[['Edge of service','The weakest signal that still works.'],['Good signal','Where the connection is comfortable.']],
  x:'Under each band: channel width, mast height and radiated power. Calculated for a blocked view and download only, with TR 38.901 formulas, 9 dB receiver noise, 10 dB safety margin and no interference. The phone’s weaker upload often sets the real limit. Transmit power and channel width differ between the bands, so frequency is not the only cause. Speeds are the calculated peak for one phone with a perfect signal (74% download share in mid and high band), split evenly.'}
};
}
