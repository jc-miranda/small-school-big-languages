import base64, json, subprocess, sys
sys.path.insert(0, "/home/hatch/workspace/small-school-big-english/blake3pkg")
from blake3 import blake3

import gzip
data = open("/home/hatch/workspace/small-school-big-english/index.html", "rb").read()
gz64 = base64.b64encode(gzip.compress(data, 9)).decode()
b64 = base64.b64encode(data).decode()
h = blake3((b64 + "html").encode()).hexdigest()[:32]
code = """
async () => {
  const tok = await cloudflare.request({method:"GET", path:`/accounts/${accountId}/pages/projects/small-school-big-english/upload-token`});
  const jwt = tok.result.jwt;
  const H = {Authorization:`Bearer ${jwt}`, "Content-Type":"application/json"};
  const base = "https://api.cloudflare.com/client/v4/pages/assets";
  const hash = "__HASH__";
  let r = await fetch(base + "/check-missing", {method:"POST", headers:H, body:JSON.stringify({hashes:[hash]})});
  let j = await r.json();
  if (!j.success) return {stage:"check-missing", status:r.status, j};
  const missing = j.result;
  if (missing.length) {
    r = await fetch(base + "/upload", {method:"POST", headers:H, body:JSON.stringify([{key:hash, value: await (async()=>{const bin=atob("__GZ64__");const bytes=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)bytes[i]=bin.charCodeAt(i);const ds=new DecompressionStream("gzip");const buf=await new Response(new Blob([bytes]).stream().pipeThrough(ds)).arrayBuffer();const u=new Uint8Array(buf);let out="";for(let i=0;i<u.length;i+=32768)out+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(out);})(), metadata:{contentType:"text/html; charset=utf-8"}, base64:true}])});
    j = await r.json();
    if (!j.success) return {stage:"upload", status:r.status, j};
  }
  r = await fetch(base + "/upsert-hashes", {method:"POST", headers:H, body:JSON.stringify({hashes:[hash]})});
  j = await r.json();
  if (!j.success) return {stage:"upsert", status:r.status, j};
  const form = new FormData();
  form.append("manifest", JSON.stringify({"/index.html": hash}));
  form.append("branch", "main");
  form.append("commit_message", "Small School, Big English - primeira publicacao");
  const dep = await cloudflare.request({method:"POST", path:`/accounts/${accountId}/pages/projects/small-school-big-english/deployments`, body:form});
  return {id:dep.result.id, url:dep.result.url, environment:dep.result.environment, stage:dep.result.latest_stage};
}
""".replace("__HASH__", h).replace("__GZ64__", gz64)
out = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json", json.dumps({"code": code})],
                     capture_output=True, text=True, timeout=300)
print(out.stdout[-4000:])
print(out.stderr[-2000:], file=sys.stderr)
