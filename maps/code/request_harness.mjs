// Offline request construction and schema validation. No requests are sent.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import { buildRequest } from './request_builder.mjs';
import { countryRatings, decisionChoices } from './schemas.mjs';
const maps = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const lines = p => fs.readFileSync(p,'utf8').split(String.fromCharCode(10)).filter(Boolean).map(JSON.parse);
const models = JSON.parse(fs.readFileSync(path.join(maps,'inputs/request-models.json'),'utf8'));
function body(meta,batch) {
  const model = {...meta, variants:{default:{}}, decisions:{api:meta.api}};
  const registry = {providers:{[meta.provider]:{api:meta.api,max_tokens_field:'max_tokens'}}};
  return buildRequest(registry,model,batch,'default',meta.max_output_tokens).body;
}
function csv(text) {
  const rows=[]; let row=[],field='',quoted=false;
  for(let i=0;i<text.length;i++) {
    const c=text[i];
    if(c==='"') { if(quoted && text[i+1]==='"'){field+='"';i++;} else quoted=!quoted; }
    else if(c===','&&!quoted){row.push(field);field='';}
    else if(c.charCodeAt(0)===10&&!quoted){row.push(field.endsWith(String.fromCharCode(13))?field.slice(0,-1):field);rows.push(row);row=[];field='';}
    else field+=c;
  }
  if(field||row.length){row.push(field);rows.push(row);}
  const header=rows.shift();
  return rows.map(r=>Object.fromEntries(header.map((h,i)=>[h,r[i]])));
}
const [command,...args]=process.argv.slice(2);
if(command==='build') {
  const [key,batches,index]=args;
  if(!models[key]) throw new Error('Unknown model: '+key);
  console.log(JSON.stringify(body(models[key],lines(batches)[Number(index)]),null,2));
} else if(command==='validate') {
  const [batches,index,response]=args;
  const batch=lines(batches)[Number(index)];
  const doc=JSON.parse(fs.readFileSync(response,'utf8'));
  const schema=batch.kind==='decisions'?decisionChoices(batch.order,Array.from({length:11},(_,n)=>String(n))):countryRatings(batch.order);
  schema.parse(doc); console.log('Valid response for '+batch.batch_id);
} else if(command==='check-bodies') {
  const batches=new Map();
  for(const name of ['batches.jsonl','batches_split50.jsonl','decisions.jsonl','zh_en/batches_en.jsonl','zh_en/batches_zh.jsonl'])
    for(const b of lines(path.join(maps,'inputs',name))) batches.set(b.kind+':'+b.batch_id,b);
  const manifest=JSON.parse(fs.readFileSync(path.join(maps,'data/manifest.json'),'utf8'));
  const metadata=new Map(manifest.runs.flatMap(r=>r.models.map(m=>[r.run_id+':'+m.key,m])));
  const calls=csv(zlib.gunzipSync(fs.readFileSync(path.join(maps,'data/calls.csv.gz'))).toString('utf8'));
  let matched=0; const failures=[];
  for(const c of calls) {
    const b=batches.get(c.kind+':'+c.batch_id),m=metadata.get(c.run_id+':'+c.model_key);
    if(!b||!m){failures.push({run:c.run_id,call:c.call_id,error:'missing batch or model'});continue;}
    const hash=crypto.createHash('sha256').update(JSON.stringify(body(m,b))).digest('hex');
    if(hash===c.request_body_sha256)matched++;
    else failures.push({run:c.run_id,call:c.call_id,error:'body hash mismatch'});
  }
  console.log(JSON.stringify({request_bodies_identical:matched,total:calls.length,failures},null,2));
  if(failures.length)process.exitCode=1;
} else {
  throw new Error('Usage: request_harness.mjs build MODEL BATCHES INDEX | validate BATCHES INDEX RESPONSE | check-bodies');
}
