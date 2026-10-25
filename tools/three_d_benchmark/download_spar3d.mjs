// Import only from the installed Helium wrapper's owned SPAR3D page workflow.
// No cookie/token extraction; Playwright's existing authorized request context
// downloads pinned files in bounded ranges, awaiting actual byte completion.
import * as fs from 'node:fs/promises';
import {createReadStream} from 'node:fs';
import {createHash} from 'node:crypto';

const repo='stabilityai/stable-point-aware-3d';
const revision='5699918cb34f55cd7d828493d2725f3038313761';
const root='D:/Tools/RimQud/3d-benchmark-v1/weights/spar3d';
const evidence='C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1';
async function digest(path){const h=createHash('sha256');for await(const b of createReadStream(path))h.update(b);return h.digest('hex');}

export async function prepareStream(page){
  if(!page.url().startsWith(`https://huggingface.co/${repo}`))throw Error('Wrong owned page');
  const state=JSON.parse(await fs.readFile(`${evidence}/spar3d-download-progress.json`,'utf8'));
  if(state.revision!==revision)throw Error('Revision differs from the verified partial transfer');
  const response=await page.request.head(`https://huggingface.co/${repo}/resolve/${revision}/model.safetensors`,{maxRedirects:0});
  if(response.status()!==302)throw Error(`Expected official file redirect, HTTP ${response.status()}`);
  const headers=response.headers();
  const fileUrl=headers.location;
  if(!fileUrl||!new URL(fileUrl).hostname.endsWith('.hf.co'))throw Error('Expected official Hugging Face file host');
  if(headers['x-linked-etag']?.replaceAll('"','')!==state.expected_sha256)throw Error('Official checkpoint digest changed');
  await fs.writeFile('D:/Temp/rimqud-3d-recovery-20261025/approved-spar3d-url.json',JSON.stringify({
    repo,revision,url:fileUrl,size:state.size,expected_sha256:state.expected_sha256}),{flag:'wx'});
  await response.dispose();
  return {repo,revision,size:state.size,approved_file_url_saved:true,account_credentials_exported:false};
}

export async function run(page){
  if(!page.url().startsWith(`https://huggingface.co/${repo}`))throw Error('Wrong owned page');
  const treeResponse=await page.request.get(`https://huggingface.co/api/models/${repo}/tree/${revision}?expand=true`);
  if(treeResponse.status()!==200)throw Error(`Tree HTTP ${treeResponse.status()}`);
  const tree=await treeResponse.json();await treeResponse.dispose();
  const entry=tree.find(f=>f.path==='model.safetensors');
  const expected=entry?.lfs?.oid?.replace(/^sha256:/,'');
  const size=entry?.lfs?.size??entry?.size;
  if(!/^[a-f0-9]{64}$/.test(expected??'')||!Number.isSafeInteger(size))throw Error('Missing official LFS digest/size');
  await fs.mkdir(root,{recursive:true});
  const configResponse=await page.request.get(`https://huggingface.co/${repo}/resolve/${revision}/config.yaml`);
  if(configResponse.status()!==200)throw Error(`Config HTTP ${configResponse.status()}`);
  const config=await configResponse.body();await configResponse.dispose();
  const configPath=`${root}/config.yaml`;
  try{const prior=await fs.readFile(configPath);if(!prior.equals(config))throw Error('Existing config differs');}
  catch(e){if(e.code!=='ENOENT')throw e;await fs.writeFile(configPath,config,{flag:'wx'});}
  const target=`${root}/model.safetensors`;
  try{await fs.access(target);if(await digest(target)!==expected)throw Error('Existing checkpoint digest differs');return {revision,size,sha256:expected,existing:true};}
  catch(e){if(e.code!=='ENOENT')throw e;}
  const partial=`${target}.partial`;
  const handle=await fs.open(partial,'wx');
  const started=Date.now();let completed=0;
  const state={repo,revision,size,expected_sha256:expected,completed_bytes:0,state:'downloading'};
  try{
    for(let start=0;start<size;start+=32*1024*1024){
      const end=Math.min(size-1,start+32*1024*1024-1);
      const response=await page.request.get(`https://huggingface.co/${repo}/resolve/${revision}/model.safetensors`,
        {headers:{Range:`bytes=${start}-${end}`}});
      if(response.status()!==206)throw Error(`Range HTTP ${response.status()}`);
      const range=response.headers()['content-range'];
      if(range!==`bytes ${start}-${end}/${size}`)throw Error(`Unexpected content range ${range}`);
      const bytes=await response.body();
      if(bytes.length!==end-start+1)throw Error('Incomplete range');
      await handle.writeFile(bytes);await response.dispose();
      completed+=bytes.length;state.completed_bytes=completed;
      await fs.writeFile(`${evidence}/spar3d-download-progress.json`,JSON.stringify(state,null,2));
    }
    await handle.sync();
  }finally{await handle.close();}
  const actual=await digest(partial);
  if(actual!==expected)throw Error('Checkpoint SHA256 differs from official LFS digest');
  await fs.rename(partial,target);
  const receipt={repo,revision,bytes:completed,sha256:actual,
    config_sha256:createHash('sha256').update(config).digest('hex'),
    duration_seconds:(Date.now()-started)/1000,state:'verified',
    authentication:'existing approved browser context; no token or cookies exported'};
  await fs.writeFile(`${evidence}/spar3d-download-receipt.json`,JSON.stringify(receipt,null,2));
  return receipt;
}
