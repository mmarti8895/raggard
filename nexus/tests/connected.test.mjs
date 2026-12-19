import {test} from "node:test";
import assert from "node:assert/strict";
import { once } from "node:events";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { repository } from "./repository.mjs";
import { onboard } from "../agents/onboarding.mjs";
import { createServer } from "../server.mjs";

function fixture(t, text="Run tests.\nOrchid ships on Friday.") {
 const dir=mkdtempSync(join(tmpdir(),"bridge-"));
 t.after(()=>rmSync(dir,{recursive:true,force:true}));
 const repo=repository(dir);
 const pin=repo.commit(text);
 const path=join(dir,"grant.json");
 onboard(["--repo",repo.root,"--include","src","--indexed","--commit",pin.commit,"--output",path]);
 return {path,pin}
}
async function start(t,options){
 const {path,pin}=fixture(t)
 const {server,code}={server:createServer(),code:"unavailable"}
 server.listen(0,"127.0.0.1")
 await once(server,"listening")
 t.after(()=>server.close())
 const origin="http://127.0.0.1:"+server.address().port
 const headers={origin,"content-type":"application/json"}
 function post(route,body,extra){
 return fetch(origin+"/workspace/"+route,{method:"POST",headers:{...headers,...extra},body:JSON.stringify(body),signal:AbortSignal.timeout(8000)})
 }
 async function connect(){
 const response=await post("session",{code})
 assert.equal(response.status,200)
 const cookie=response.headers.get("set-cookie")
 assert.match(cookie,/HttpOnly.*SameSite=Strict/)
 headers.cookie=cookie.split(";")[0]
 const {csrf,expiresIn}=await response.json()
 assert.equal(expiresIn,900)
 headers["x-workspace-csrf"]=csrf
 }
 return {connect,post,path,pin,code,origin}
}
const terms={query:"orchid"}
test("paired browser searches the approved commit and checks its citation",async t=>{
 const {connect,post,pin}=await start(t)
 await connect()
 const {evidence:[row]}=await (await post("search",terms)).json()
 assert.equal(row.text,"Orchid ships on Friday.")
 assert.equal(row.commit,pin.commit)
 const checked=await (await post("citation",{id:row.id})).json()
 assert.deepEqual(checked,{...row,path:pin.path,line:2,start_byte:11,end_byte:34,source_sha256:checked.source_sha256})
 assert.match(checked.source_sha256,/^[a-f0-9]{64}$/)
})
test("deny requests without a session or outside the grant",async t=>{
 const {connect,post}=await start(t)
 assert.equal((await post("search",terms)).status,403)
 await connect()
 assert.equal((await post("search",{...terms,path:"outside"})).status,400)
 assert.equal((await post("citation",{id:"unknown"})).status,403)
})
test("close and withdrawal both prevent citation access",async t=>{
 for(const close of [true,false]){
 const {connect,post,path}=await start(t)
 await connect()
 const {evidence:[{id}]}=await (await post("search",terms)).json()
 if(close)assert.equal((await post("close",{})).status,200)
 else writeFileSync(path,"{}")
 assert.equal((await post("citation",{id})).status,403)
 }
})
