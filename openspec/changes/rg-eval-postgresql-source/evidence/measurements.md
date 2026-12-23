# Synthetic operating limits

22 December 2026, Windows Node 24.14.0. One new Node process per size. Local in-memory adapter only. Zero database connections and zero worker processes. The ordinary scenario used three visible rows. Maximum used four rows with one 256-byte field each for exactly 1 KiB. Times are single observations under concurrent test load. Peak RSS includes Node. Reply bytes cover serialized command results, excluding transport overhead. Elapsed spans preview, approval and count. Cancellation starts with the operation held at the reader barrier. Disposal starts at withdrawal and includes confirmation. No extrapolation to live costs or production limits.

| Input | Selected bytes | Reply bytes | Elapsed ms | Cancel ms | Dispose ms | Peak KiB |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary | 23 | 932 | 5.927 | 0.530 | 0.085 | 57480 |
| Maximum | 1024 | 1425 | 8.117 | 0.516 | 0.102 | 57260 |

The first measurement script expected the count under count. Corrected the script to read value per the approved response. Both measurements then passed. From the repository root use PowerShell with the following input.

~~~powershell
foreach ($size in 'normal','max') {
@'
import assert from "node:assert/strict";
import { fixture } from "./nexus/tests/postgres-fixture.mjs";
import { postgresSession } from "./nexus/postgres.mjs";
const reader=fixture();
if(process.argv[2]==="max"){
  reader.rows=[101,102,103,104].map(key=>({tenant:"red",key:String(key),note:"Cedar".padEnd(256,"x")}));
}
const input=reader.rows.filter(row=>row.tenant==="red");
const bytes=input.reduce((sum,row)=>sum+Buffer.byteLength(row.note),0);
let n=0, replyBytes=0;
const session=postgresSession(reader);
const run=async(op,params={})=>{
  const result=await session.dispatch({op, operationId:String(++n).padStart(32,"0"), ...params});
  replyBytes+=Buffer.byteLength(JSON.stringify(result));
  return result;
};
const started=performance.now();
const {review}=await run("preview",{name:"Lab",view:"notes",columns:["note"]});
const {source,snapshot}=await run("approve",{review});
assert.ok(snapshot);
assert.equal((await run("count",{source,snapshot})).value,input.length);
const elapsed=performance.now()-started;
const barrier=Promise.withResolvers(),held=Promise.withResolvers();
reader.wait=()=>{barrier.resolve();return held.promise;};
const task=run("count",{source,snapshot});
await Promise.race([barrier.promise,task.then(()=>assert.fail())]);
const c=performance.now();
assert.equal((await run("cancel",{operationId:String(n).padStart(32,"0")})).cleanup,"confirmed");
assert.equal((await task).code,"CANCELLED");
const cancel=performance.now()-c;
held.resolve();
const d=performance.now();
assert.equal((await run("withdraw")).state,"withdrawn");
assert.ok(reader.disposed && !reader.frames.length);
console.log({bytes,replyBytes,elapsed,cancel,dispose:performance.now()-d,peakKiB:process.resourceUsage().maxRSS});
'@ | node --input-type=module - $size
if ($LASTEXITCODE) { throw 'measurement' }
}
~~~
