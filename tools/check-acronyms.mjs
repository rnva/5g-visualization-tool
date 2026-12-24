// Checks that acronyms can be clicked and explained, in the 3D page and the flat one. Usage: node check-acronyms.mjs [PREFIX for screenshots]
import {open} from './browser.mjs';
let bad=0;const ok=(name,v)=>{if(!v){bad++;console.log('FAILED',name)}},pre=process.argv[2];
await Promise.all([[360,740,true],[1280,760,false]].map(async([width,height,mobile])=>{const {page,errors,close}=await open({width,height,mobile}),at=width+' ';
 await page.evaluate(()=>view.skip(true));
 const settle=()=>page.evaluate(()=>new Promise(r=>setTimeout(r,30))),shot=async n=>{if(!pre)return;await page.evaluate(()=>{view.skip(false);view.frame(performance.now());view.skip(true)});await page.screenshot({path:`${pre}_${width}_${n}.jpg`,type:'jpeg',quality:86})};
 // every text on the page, with Expert on: no acronym is left without an explanation
 await page.click('#more');const left=new Set();
 for(const id of await page.evaluate(()=>Object.keys(PLACES))){await page.evaluate(id=>view.go(id,{now:true}),id);await settle();
  for(const w of await page.evaluate(()=>{const c=document.getElementById('place').cloneNode(true);c.querySelectorAll('button:not(.ac)').forEach(b=>b.remove());return([...c.querySelectorAll('h1,p')].map(e=>e.textContent).join(' ').match(/(?<![A-Za-z0-9_])[A-Za-z0-9]*[A-Z][A-Z][A-Za-z0-9]*/g)||[]).filter(w=>!ACRONYMS[w]&&!ACRONYMS[w.replace(/s$/,'')]&&!ACRONYMS[w+'*'])}))left.add(w)}
 ok(at+'unexplained: '+[...left],![...left].filter(w=>!['AKA','RAN','UP','CP','GTP','GUTI'].includes(w)).length);
 await page.evaluate(()=>view.go('rlc',{now:true}));await settle();ok(at+'full name under the heading',await page.textContent('.fullname')==='Radio Link Control');
 await page.click('#heading .ac');ok(at+'card',(await page.textContent('.acard')).includes('Radio Link Control'));ok(at+'card is on screen',await page.evaluate(()=>{const r=document.querySelector('.acard').getBoundingClientRect();return r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight}));await shot('rlc');
 await page.keyboard.press('Escape');ok(at+'Escape closes only the card',!await page.locator('.acard').count()&&await page.evaluate(()=>view.cur)==='rlc');
 await page.evaluate(()=>view.go('amf',{now:true}));await settle();await page.locator('#expert .ac',{hasText:'N2'}).click();ok(at+'a link says it is a label',(await page.textContent('.acard')).includes('not a set of initials'));await shot('amf');
 await page.mouse.click(width/2,120);ok(at+'a click outside closes it',!await page.locator('.acard').count());
 await page.evaluate(()=>view.go('phone',{now:true}));await settle();ok(at+'no full name on other places',await page.isHidden('.fullname'));
 await page.evaluate(()=>{view.begin(1,true)});await settle();await page.locator('#seq .ac').first().click();ok(at+'works in a sequence',await page.locator('.acard').count()===1);await shot('sequence');
 await page.evaluate(()=>{view.go('core',{now:true});view.frame(performance.now()+50)});await settle();await page.locator('#now .ac').first().click();ok(at+'works in the Right now line',await page.locator('.acard').count()===1);await shot('core');
 ok(at+'no sideways scroll',await page.evaluate('document.documentElement.scrollWidth<=innerWidth'));ok(at+'no errors',!errors.length);await close()}));
{const {page,errors,close}=await open({width:360,height:740,flat:true});await page.locator('.chain button',{hasText:'UPF'}).click();ok('flat full name',await page.textContent('.detail .fullname')==='User Plane Function');await page.locator('.detail h2 .ac').click();ok('flat card',await page.locator('.acard').count()===1);ok('flat errors',!errors.length);await close()}
console.log(bad?bad+' failed':'all passed','acronyms');process.exit(bad?1:0);
