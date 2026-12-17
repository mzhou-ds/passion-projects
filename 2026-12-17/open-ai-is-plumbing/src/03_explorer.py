"""Build explorer.html: searchable table of the top 300 models by downloads."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
top = pd.read_csv(ROOT / "data" / "top5000_models.csv").head(300)
rows = [{
    "rank": i + 1, "id": r.id, "author": r.author, "base": r.base_author,
    "downloads": int(r.downloads), "likes": int(r.likes), "group": r.group,
    "license": r.license, "gated": bool(r.gated),
    "params_m": None if pd.isna(r.params) else round(r.params / 1e6),
    "created": str(r.created)[:10],
} for i, r in enumerate(top.itertuples())]

html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Open AI Is Plumbing - top 300 explorer</title>
<style>
body{font-family:system-ui,sans-serif;margin:2rem auto;max-width:1100px;padding:0 1rem;color:#1a1a2e}
h1{font-size:1.5rem} .sub{color:#555}
input,select{padding:.45rem .6rem;margin:.3rem .4rem .8rem 0;border:1px solid #ccc;border-radius:6px}
table{border-collapse:collapse;width:100%;font-size:.9rem}
th,td{text-align:left;padding:.4rem .5rem;border-bottom:1px solid #eee}
th{cursor:pointer} td.num{text-align:right;font-variant-numeric:tabular-nums}
.badge{background:#fdecea;color:#c0392b;border-radius:4px;padding:0 .35rem;font-size:.78rem}
</style></head><body>
<h1>Open AI Is Plumbing: the top 300</h1>
<p class="sub">Hugging Face models ranked by 30-day downloads, snapshot 2026-12-17.
Downloads are machine file pulls, not people. "Weights by" credits the
underlying base model through repacks. Click a header to sort.</p>
<input id="q" type="search" placeholder="Search model, author, weights by...">
<select id="grp"><option value="">All groups</option></select>
<table><thead><tr>
<th data-k="rank">#</th><th data-k="id">Model</th><th data-k="base">Weights by</th>
<th data-k="group">Group</th><th data-k="downloads">Downloads/mo</th>
<th data-k="likes">Likes</th><th data-k="params_m">Params (M)</th>
<th data-k="license">License</th><th data-k="created">Repo created</th>
</tr></thead><tbody id="tb"></tbody></table>
<script>
const ROWS = __ROWS__;
const tb = document.getElementById('tb'), q = document.getElementById('q'),
      grp = document.getElementById('grp');
[...new Set(ROWS.map(r=>r.group))].sort().forEach(g=>{
  const o=document.createElement('option');o.value=o.textContent=g;grp.appendChild(o);});
let sortK='rank', asc=true;
function render(){
  const needle=q.value.toLowerCase();
  let rows=ROWS.filter(r=>(!grp.value||r.group===grp.value)&&
    (r.id+' '+r.author+' '+r.base).toLowerCase().includes(needle));
  rows.sort((a,b)=>{const x=a[sortK],y=b[sortK];
    return (x<y?-1:x>y?1:0)*(asc?1:-1);});
  tb.innerHTML=rows.map(r=>`<tr><td>${r.rank}</td>
    <td>${r.id}${r.gated?' <span class="badge">gated</span>':''}</td>
    <td>${r.base}</td><td>${r.group}</td>
    <td class="num">${r.downloads.toLocaleString()}</td>
    <td class="num">${r.likes.toLocaleString()}</td>
    <td class="num">${r.params_m==null?'':r.params_m.toLocaleString()}</td>
    <td>${r.license}</td><td>${r.created}</td></tr>`).join('');
}
q.oninput=grp.onchange=render;
document.querySelectorAll('th').forEach(th=>th.onclick=()=>{
  if(sortK===th.dataset.k) asc=!asc; else {sortK=th.dataset.k;asc=true;} render();});
render();
</script></body></html>"""

out = ROOT / "explorer.html"
out.write_text(html.replace("__ROWS__", json.dumps(rows)))
print("wrote", out, len(rows), "rows")
