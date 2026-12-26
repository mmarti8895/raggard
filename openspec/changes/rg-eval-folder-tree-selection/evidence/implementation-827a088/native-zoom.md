# FT02 native zoom

The installed Windows Edge browser used four disposable profiles, one for each theme and zoom pair. This is a local keyboard and geometry check. There was no listening session. The first run saved the four native screenshots under browser. The integrated rerun below reads those captures to compare them without overwriting any file. Run from the repository root with PowerShell and Node.

~~~powershell
@'
import {readFileSync,mkdtempSync,mkdirSync,writeFileSync,existsSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createServer} from './nexus/server.mjs';
import {chromium} from './nexus/node_modules/playwright/index.mjs';
import {once} from 'node:events';
import assert from 'node:assert/strict';
const server=createServer();let browser;
try{
server.listen(0,'127.0.0.1');await once(server,'listening');
const origin='http://127.0.0.1:'+server.address().port;

for(const zoom of [0,3.8017840169239308])for(const dark of [false,true]){
const dir=mkdtempSync(join(tmpdir(),'rg-focus-zoom-'));
try{
mkdirSync(join(dir,'Default')); writeFileSync(join(dir,'Default','Preferences'),JSON.stringify({partition:{default_zoom_level:{x:zoom}}}));
const context=await chromium.launchPersistentContext(dir,{channel:'msedge',headless:true,viewport:null,timeout:25000,args:['--window-size=1440,900','--disable-background-networking','--no-first-run','--disable-sync','--disable-component-update','--no-proxy-server','--force-renderer-accessibility','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']});
try{
const p=context.pages()[0];p.setDefaultTimeout(5500);
await context.route('**/*',r=>r.request().url().startsWith(origin+'/')?r.continue():r.abort());
 const folder=join(dir,"Sample");
 for(const side of ["north","south"]){mkdirSync(join(folder,side),{recursive:true});writeFileSync(join(folder,side,"README.md"),side+" flower guide.")}
 await p.goto(origin);await context.setOffline(true);
 const key=k=>p.keyboard.press(k);
 await p.locator('#askForm [data-action=add]').focus();await key('Enter');
 await p.getByRole('radio',{name:'Folder',exact:true}).check();await p.fill('#folderName','Guide');
 await p.locator('#curated').focus();await key('Space');await key('Tab');
 assert(await p.locator("#directory").evaluate(e=>e===document.activeElement));
 const [chooser]=await Promise.all([p.waitForEvent("filechooser"),key("Enter")]);
 assert.equal(await chooser.element().getAttribute("id"),"directory");await chooser.setFiles(folder);
 await p.locator("#folderAll").waitFor();
 assert(await p.locator('#approve').isDisabled());
 await p.evaluate(t=>document.body.classList.toggle("nx-dark",t),dark);
 const [width,height,dpr,scale]=await p.evaluate(()=>[innerWidth,innerHeight,devicePixelRatio,visualViewport.scale]);assert.equal(scale,1);assert.equal(dpr,zoom?2:1);
 await key('Tab');await key('Tab');await key('Space');
 assert.equal(await p.evaluate(()=>document.activeElement.getAttribute("aria-label")),"Select folder north");
 assert(await p.locator('#folderAll').evaluate(e=>e.indeterminate));assert.match(await p.locator('#folderTotals').textContent(),/^1 selected/);
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth && document.activeElement.getBoundingClientRect().bottom<=document.querySelector("#modal footer").getBoundingClientRect().top));
 const cdp=await context.newCDPSession(p);const img=await cdp.send('Page.captureScreenshot',{fromSurface:true,format:'png'});
 console.log('matches earlier capture',readFileSync('openspec/changes/rg-eval-folder-tree-selection/evidence/implementation-827a088/browser/native-'+dpr+(dark?'-dark':'-light')+'.png').equals(Buffer.from(img.data,'base64')));
 for(let i=0;i<20&&!(await p.locator('#approve').evaluate(e=>e===document.activeElement));i++)await key('Tab');
 assert(await p.locator('#approve').evaluate(e=>e===document.activeElement&&e.getBoundingClientRect().bottom<=innerHeight));
 await key('Enter');await p.locator('#modal').waitFor({state:'hidden'});assert.equal(await p.locator('.nx-docs > *').count(),4);assert.match(await p.locator('#notice').textContent(),/1 indexed/);console.log("native subset",dark,width,height,dpr,await p.evaluate(()=>document.activeElement.getAttribute("data-action")));
}finally{await context.close()}
}finally{if(dir.startsWith(join(tmpdir(),'rg-focus-zoom-')))rmSync(dir,{recursive:true,maxRetries:3,retryDelay:250});assert(!existsSync(dir));console.log('profile disposed')}
}
}finally{await browser?.close();server.close();await once(server,'close');console.log("closed", !server.listening)}
'@ | node --input-type=module -
~~~

Four passes on both runs. At 1416 × 808, DPR 1, focus landed on doc:3. At 708 × 404, DPR 2, focus landed on sources. Measured viewport scale was one. In each case Add was initially disabled, Space selected a single branch, the parent became mixed and the confirmation was reachable by Tab. Enter added only one child. All four profiles were disposed and the loopback server closed each run. Three PNGs were byte-identical in the rerun. The second light 200% capture differed from the first. No screenshot identity claim for that case.
