// node gift_album_draw.mjs jobs.json slides.html : draws every deck as OUT/NN.png with headless Chrome (gift_album.py). Prints one JSON line per deck.
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
const jobs = JSON.parse(fs.readFileSync(process.argv[2])), CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const prof=fs.mkdtempSync(path.join(os.tmpdir(),'gift-album-'));
const ch=spawn(CHROME,['--headless=new','--remote-debugging-port=0',`--user-data-dir=${prof}`,'--hide-scrollbars','--no-first-run','--allow-file-access-from-files','about:blank'],{stdio:'ignore'});
// Chrome picks a free port and writes it in its profile, so many can start at once
let url; for(let i=0;i<200&&!url;i++){try{const port=fs.readFileSync(path.join(prof,'DevToolsActivePort'),'utf8').split('\n')[0]; url=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t=>t.type==='page')?.webSocketDebuggerUrl}catch{} await new Promise(r=>setTimeout(r,150))}
if(!url){console.error('Chrome did not start'); ch.kill(); process.exit(1)}
const ws=new WebSocket(url); await new Promise(r=>ws.addEventListener('open',r,{once:true})); let id=0; const w=new Map();
ws.addEventListener('message',e=>{const m=JSON.parse(e.data); if(w.has(m.id)){w.get(m.id)(m);w.delete(m.id)}});
const cdp=(method,params={})=>new Promise(r=>{w.set(++id,r);ws.send(JSON.stringify({id,method,params}))});
const ev=async x=>{const r=(await cdp('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true})).result; if(r.exceptionDetails){console.error('JS', r.exceptionDetails.exception?.description?.slice(0,300)); return null} return r.result?.value};
await cdp('Emulation.setDeviceMetricsOverride',{width:1080,height:1350,deviceScaleFactor:1,mobile:false});
await cdp('Page.navigate',{url:'file://'+path.resolve(process.argv[3])}); for(let i=0;i<80&&(await ev('document.title'))!=='ready';i++) await new Promise(r=>setTimeout(r,100));
for(const j of jobs){const r=await ev(`build(${JSON.stringify(j)})`); if(!r){console.log(JSON.stringify({id:j.id,problems:['the slides were not drawn']}));continue} console.log(JSON.stringify({id:j.id,problems:r.problems})); fs.mkdirSync(j.out,{recursive:true});
 for(let n=0;n<r.n;n++){await ev(`document.querySelectorAll('.s').forEach((x,k)=>x.style.display=k===${n}?'block':'none')`); const s=(await cdp('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width:1080,height:1350,scale:1}})).result.data; fs.writeFileSync(path.join(j.out,String(n+1).padStart(2,'0')+'.png'),Buffer.from(s,'base64'))}}
ws.close(); ch.kill(); fs.rmSync(prof,{recursive:true,force:true,maxRetries:5,retryDelay:200});
