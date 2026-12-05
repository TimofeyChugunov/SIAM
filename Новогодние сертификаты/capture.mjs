import {spawn} from 'node:child_process';
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
await mkdir(path.join(root,'.qa'),{recursive:true});
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=9338','--remote-allow-origins=http://localhost:9338','--user-data-dir='+path.join(root,'.qa/chrome-profile'),'about:blank'],{stdio:'ignore',windowsHide:true});
let targets;
for(let i=0;i<50;i++){try{targets=await(await fetch('http://127.0.0.1:9338/json')).json();break}catch{await new Promise(r=>setTimeout(r,200))}}
if(!targets)throw Error('Browser did not start');
const ws=new WebSocket(targets.find(x=>x.type==='page').webSocketDebuggerUrl);
await new Promise(r=>ws.addEventListener('open',r,{once:true}));
let id=0;const pending=new Map(), errors=[];
ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(m.error):p.resolve(m.result)}else if(m.method==='Runtime.exceptionThrown'){errors.push(m.params.exceptionDetails.text)}});
function send(method,params={}){return new Promise((resolve,reject)=>{const n=++id;pending.set(n,{resolve,reject});ws.send(JSON.stringify({id:n,method,params}))})}
async function evaluate(expression){const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value}
await send('Page.enable');await send('Runtime.enable');await send('Emulation.setFocusEmulationEnabled',{enabled:true});
const report=[];
async function screenshot(name,full=true){const dim=await send('Page.getLayoutMetrics');const size=dim.cssContentSize;const r=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:full,...(full?{clip:{x:0,y:0,width:size.width,height:size.height,scale:1}}:{})});await writeFile(path.join(root,name),Buffer.from(r.data,'base64'))}
for(const width of [1440,1024,768,390,360,320]){
 await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url:pathToFileURL(path.join(root,'index.html')).href});
 await new Promise(r=>setTimeout(r,350));
 await evaluate(`(async()=>{await document.fonts.ready; await Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode().catch(()=>{})}));return true})()`);
 const metrics=await evaluate(`({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,height:document.documentElement.scrollHeight,images:[...document.images].map(i=>({src:i.getAttribute('src'),ok:i.complete&&i.naturalWidth>0})),cards:document.querySelectorAll('.gift-card').length,programs:document.querySelectorAll('.programs a').length,h1:document.querySelector('h1').innerText,font:getComputedStyle(document.querySelector('h1')).fontFamily})`);
 report.push(metrics);
 if(width===1440){await screenshot('desktop.png');await screenshot('.qa/desktop-hero.png',false);await evaluate("document.documentElement.style.scrollBehavior='auto';document.querySelector('#certificates').scrollIntoView({behavior:'instant'})");await screenshot('.qa/desktop-cards.png',false)}
 if(width===1024){await screenshot('.qa/tablet-1024.png',false)}
 if(width===390){await screenshot('mobile.png');await screenshot('.qa/mobile-hero.png',false);await evaluate("document.documentElement.style.scrollBehavior='auto';document.querySelector('#certificates').scrollIntoView({behavior:'instant'})");await screenshot('.qa/mobile-card.png',false)}
 metrics.removed=await evaluate(`!document.querySelector('header,footer,.main-nav,#faq')`);
 metrics.nominals=await evaluate(`[...document.querySelectorAll('.gift-card')].map(c=>Number(c.id.replace('gift-','')))`);
 metrics.onlinePrices=await evaluate(`Array.from(document.querySelectorAll('.gift-card'), card=>{
  const price=card.querySelector('.online-price strong');
  const label=card.querySelector('.online-price span');
  const button=card.querySelector('.gift-body>.button');
  const readAmount=element=>Number(element.textContent.replace(/[^0-9]/g,''));
  return price ? {amount:readAmount(price), label:label.textContent, buttonAmount:readAmount(button)} : null;
 })`);
 metrics.discountBadgeCount=await evaluate(`document.querySelectorAll('.online-discount').length`);
 metrics.descriptions=await evaluate(`(()=>{const ds=[...document.querySelectorAll('.program-details')];const allClosed=ds.every(d=>!d.open);const checks=ds.map(d=>{const s=d.querySelector('summary');s.click();const opens=d.open&&d.querySelector('.program-description').getBoundingClientRect().height>0;const fits=document.documentElement.scrollWidth<=innerWidth;const hasText=d.querySelector('.program-description p').textContent.length>40;const link=d.querySelector('a');const validLink=link.target==='_blank'&&link.rel.includes('noopener')&&link.href.startsWith('https://');s.click();return opens&&!d.open&&fits&&hasText&&validLink});return {count:ds.length,allClosed,allToggle:checks.every(Boolean)}})()`);
 await evaluate(`document.querySelector('#gift-5000 summary').focus()`);
 await send('Input.dispatchKeyEvent',{type:'keyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13,text:'\r',unmodifiedText:'\r'});
 await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
 metrics.keyboard=await evaluate(`document.querySelector('#gift-5000 details').open`);
 if(width===1440||width===390){await evaluate("document.documentElement.style.scrollBehavior='auto';document.querySelector('#gift-5000').scrollIntoView({behavior:'instant'})");await screenshot(width===1440?'.qa/desktop-description.png':'.qa/mobile-description.png',false)}
 await send('Input.dispatchKeyEvent',{type:'keyDown',key:' ',code:'Space',windowsVirtualKeyCode:32,text:' ',unmodifiedText:' '});
 await send('Input.dispatchKeyEvent',{type:'keyUp',key:' ',code:'Space',windowsVirtualKeyCode:32});
 metrics.keyboard=metrics.keyboard&&await evaluate(`!document.querySelector('#gift-5000 details').open`);
 const anchor=await evaluate(`(()=>{document.querySelector('.hero .button').click();return location.hash})()`);
 metrics.anchor=anchor;
 if(width===1440){metrics.buyLinks=await evaluate(`(()=>{const seen=[];document.addEventListener('siam:analytics',e=>seen.push(e.detail));const buttons=[...document.querySelectorAll('.gift-body>.button')];buttons.forEach(b=>{b.addEventListener('click',e=>e.preventDefault(),{once:true});b.click()});return seen})()`);metrics.fontLoaded=await evaluate("document.fonts.check('16px Philosopher')");}
}
// Render the provided local reference at the same width, with its source assets.
await send('Emulation.setDeviceMetricsOverride',{width:1024,height:900,deviceScaleFactor:1,mobile:false});
const ref=path.join(root,'../Корпоративным клиентам/СИАМ — Битрикс24 с заглушками.html');
await send('Page.navigate',{url:pathToFileURL(ref).href});
await new Promise(r=>setTimeout(r,500));
await evaluate(`(async()=>{await document.fonts.ready;document.querySelector('.siam-corp').style.setProperty('--sc-hero-image','url('+${JSON.stringify(pathToFileURL(path.join(root,'assets/hero.webp')).href)}+')');return true})()`);
await new Promise(r=>setTimeout(r,200));await screenshot('.qa/reference-1024.png',false);
await writeFile(path.join(root,'.qa/checks.json'),JSON.stringify({viewports:report,errors},null,2));
await send('Browser.close').catch(()=>{});ws.close();chrome.kill();
console.log(JSON.stringify({viewports:report.map(x=>({width:x.width,overflow:x.scrollWidth>x.width,imagesOK:x.images.every(i=>i.ok),cards:x.cards,programs:x.programs,descriptions:x.descriptions,keyboard:x.keyboard,removed:x.removed,anchor:x.anchor})),errors}));
