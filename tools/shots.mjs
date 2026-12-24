// Takes screenshots of the page. Usage: node shots.mjs WIDTH HEIGHT MOBILE(0|1) PREFIX JOB...
// JOB is a place (core), "menu", "find:word" or sequence:step[:seconds[:expert]] (2:4:1.2:1).
import {open} from './browser.mjs';
const [w,h,mobile,prefix,...jobs]=process.argv.slice(2);
const {page,close}=await open({width:+w,height:+h,mobile:mobile==='1'});
for(const [i,job] of jobs.entries()){
 await page.evaluate(job=>{const [a,b,c,x]=job.split(':');
  if(a==='menu'){view.go('core',{now:true});view.list(true)}else if(a==='find'){view.find(true);const q=document.getElementById('query');q.value=b;q.dispatchEvent(new Event('input'))}
  else if(isNaN(a)){view.go(a,{now:true});if(b==='x'){document.getElementById('more').click();view.go(a,{now:true})}}
  else{view.begin(+a,true);const e=document.getElementById('seqmore');if(!!x!==(e.getAttribute('aria-pressed')==='true'))e.click();view.open(+b,true);for(let i=0;i<20;i++)view.run((+c||1.2)/20)}
  view.frame(performance.now())},job);
 await page.screenshot({path:`${prefix}_${String(i).padStart(2,'0')}.jpg`,type:'jpeg',quality:86});
}
console.log(await page.evaluate(()=>({calls:view.info.render.calls,triangles:view.info.render.triangles})));
await close();
