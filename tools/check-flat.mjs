// Checks the flat version, which replaces the 3D view on devices without WebGL 2. Usage: node check-flat.mjs [PREFIX for screenshots]
import {open} from './browser.mjs';
let bad=0;const ok=(name,v)=>{if(!v){bad++;console.log('FAILED',name)}};
for(const [width,height] of [[360,740],[1100,760]]){const {page,errors,close}=await open({width,height,flat:true});
 for(const name of ['Phone','Packet steps','MAC']){await page.locator('#flat button',{hasText:new RegExp('^'+name+'$')}).first().click()}
 ok('reaches MAC',(await page.textContent('.detail h2')).startsWith('MAC'));
 await page.getByRole('button',{name:'Back to Packet steps'}).click();await page.locator('.chain button',{hasText:'UPF'}).click();await page.locator('.detail summary').click();
 ok('expert detail opens',await page.locator('.detail details p').isVisible());ok('sequences, tour and layers',await page.locator('#flat>details').count()===9);
 ok('no sideways scroll',await page.evaluate('document.documentElement.scrollWidth<=innerWidth'));ok('no errors',!errors.length);
 if(process.argv[2])await page.screenshot({path:`${process.argv[2]}_${width}.jpg`,type:'jpeg',quality:86});await close()}
console.log(bad?bad+' failed':'all passed','flat');process.exit(bad?1:0);
