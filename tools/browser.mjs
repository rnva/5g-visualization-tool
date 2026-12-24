// Serves ../site and opens it in Chrome with the draw loop stopped, so that tests draw only the frames they need.
import {chromium} from 'playwright-core';
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const site=path.join(path.dirname(fileURLToPath(import.meta.url)),'../site'),types={'.js':'text/javascript','.css':'text/css','.html':'text/html'};
export async function open({width,height,mobile=false,reducedMotion='no-preference',flat=false}){
 const server=http.createServer((q,r)=>{const f=path.join(site,path.normalize(q.url.split('?')[0].replace(/^\/$/,'/index.html')));
  if(!f.startsWith(site)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'text/plain'});fs.createReadStream(f).pipe(r)});
 await new Promise(ok=>server.listen(0,ok));
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const context=await browser.newContext({viewport:{width,height},isMobile:mobile,hasTouch:mobile,reducedMotion}),page=await context.newPage(),errors=[];
 page.on('pageerror',e=>{errors.push(e.message);console.log('PAGE ERROR',e.message)});
 await page.goto(`http://localhost:${server.address().port}/#${flat?'flat':'test'}`);await page.waitForFunction(flat?'window.flatReady':'window.ready',null,{timeout:60000});
 return{page,errors,close:async()=>{await browser.close();server.close()}};
}
