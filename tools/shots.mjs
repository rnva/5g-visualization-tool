// Takes screenshots of the page. Usage: node shots.mjs WIDTH HEIGHT MOBILE(0|1) PREFIX JOB...
// JOB is a place (core), place:+seconds[:option] for a close-up in motion (nrf:+6:1), layers, lens:security[:link], lens:coverage[:users], tour:step[:seconds], "menu", "find:word" or sequence:step[:seconds[:expert]] (2:4:1.2:1).
import {open} from './browser.mjs';
const [w,h,mobile,prefix,...jobs]=process.argv.slice(2);
const {page,close}=await open({width:+w,height:+h,mobile:mobile==='1'});
for(const [i,job] of jobs.entries()){
 await page.evaluate(job=>{const [a,b,c,x]=job.split(':');
  if(a==='lens'||a==='tour'||a==='layers'){view.skip(true);let t=performance.now();const run=n=>{for(let i=0;i<n;i++)view.frame(t+=50)};return(async()=>{await view.layersReady;if(a==='layers')document.getElementById('lenses').click();else if(a==='tour')view.guide(+b,true);else{await view.openLens(b);if(c)b==='security'?view.pickLink(+c):(document.querySelectorAll('#edges button')[1].click(),document.getElementById('users').value=c,document.getElementById('users').oninput())}run(a==='tour'?20*(+c||2):70);view.skip(false);view.frame(t+50)})()}if(a==='menu'){view.go('core',{now:true});view.list(true)}else if(a==='find'){view.find(true);const q=document.getElementById('query');q.value=b;q.dispatchEvent(new Event('input'))}
  else if(isNaN(a)){view.go(a,{now:true});if(b?.startsWith('+')){view.skip(true);if(c)document.querySelectorAll('#options button')[+c].click();let t=performance.now();for(let i=0;i<+b*20;i++)view.frame(t+=50);view.skip(false);view.frame(t+50);return}if(b==='x'){document.getElementById('more').click();view.go(a,{now:true})}}
  else{view.begin(+a,true);const e=document.getElementById('seqmore');if(!!x!==(e.getAttribute('aria-pressed')==='true'))e.click();view.open(+b,true);for(let i=0;i<20;i++)view.run((+c||1.2)/20)}
  view.frame(performance.now())},job);
 await page.screenshot({path:`${prefix}_${String(i).padStart(2,'0')}.jpg`,type:'jpeg',quality:86});
}
console.log(await page.evaluate(()=>({calls:view.info.render.calls,triangles:view.info.render.triangles})));
await close();
