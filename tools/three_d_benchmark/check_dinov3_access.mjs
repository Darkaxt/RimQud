// Access-only request through the existing authenticated browser context. No page navigation,
// account token extraction, checkpoint transfer or modification of account data.
import * as fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
const evidence='C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1';
const repo='facebook/dinov3-vitl16-pretrain-lvd1689m';
const revision='ea8dc2863c51be0a264bab82070e3e8836b02d51';

export async function run(page){
  // A fresh owned about:blank page shares this browser context's cookie jar.
  // No model-page navigation or restored/suspended tab initialization is needed.
  // The server enforces access on the exact checkpoint request. Do not make
  // the token-oriented whoami API an extra prerequisite for cookie-based access.
  const response=await page.request.head(`https://huggingface.co/${repo}/resolve/${revision}/model.safetensors`,{maxRedirects:0});
  const status=response.status();const headers=response.headers();await response.dispose();
  const record=JSON.parse(await fs.readFile(`${evidence}/access-status.json`,'utf8'));
  record.dinov3.last_checkpoint_head_status=status;record.dinov3.checked_utc=new Date().toISOString();
  if(status===302){
    const url=headers.location;
    const expected_sha256=headers['x-linked-etag']?.replaceAll('"','');
    const size=Number(headers['x-linked-size']);
    if(!url||!new URL(url).hostname.endsWith('.hf.co')||!/^[a-f0-9]{64}$/.test(expected_sha256??'')||!Number.isSafeInteger(size))throw Error('Official redirect metadata incomplete');
    await fs.writeFile('D:/Temp/rimqud-3d-recovery-20261025/approved-dinov3-url.json',JSON.stringify({repo,revision,url,size,expected_sha256}),{flag:'wx'});
    record.dinov3.observed_status='Approved account can retrieve the official pinned checkpoint';
    record.dinov3.checkpoint_access_confirmed=true;
  }
  await fs.writeFile(`${evidence}/access-status.json`,JSON.stringify(record,null,2));
  return {authentication:'existing browser session; exact checkpoint access enforced by Hugging Face',repo,revision,http_status:status,checkpoint_access_confirmed:status===302,
          file_url_saved_to_private_scratch:status===302,account_credentials_exported:false};
}

export async function configuration(page){
  const response=await page.request.get(`https://huggingface.co/${repo}/resolve/${revision}/config.json`);
  if(response.status()!==200)throw Error(`Official configuration HTTP ${response.status()}`);
  const data=await response.body();await response.dispose();JSON.parse(data.toString('utf8'));
  const folder='D:/Tools/RimQud/3d-benchmark-v1/weights/shared/dinov3';
  await fs.mkdir(folder,{recursive:true});const file=`${folder}/config.json`;
  try{const existing=await fs.readFile(file);if(!existing.equals(data))throw Error('Existing configuration differs');}
  catch(e){if(e.code!=='ENOENT')throw e;await fs.writeFile(file,data,{flag:'wx'});}
  const record={repo,revision,path:file,sha256:createHash('sha256').update(data).digest('hex'),bytes:data.length};
  await fs.writeFile(`${evidence}/dinov3-config-receipt.json`,JSON.stringify(record,null,2));
  return record;
}
