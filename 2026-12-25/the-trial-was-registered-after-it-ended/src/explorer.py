"""Build explorer.html: filterable scatter + molecule table, no dependencies."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

df = pd.read_csv(ROOT / "output" / "analysis_set.csv.gz", low_memory=False)
df = df[df["sponsor_group"].isin(["Industry", "Academic/other", "Government"])]
rows = []
for _, r in df.iterrows():
    rows.append({
        "nct": r["nct_id"], "cohort": r["cohort"], "mol": r["molecule"],
        "sponsor": r["sponsor_group"], "name": str(r["sponsor_name"])[:60],
        "lag": None if pd.isna(r["reg_lag_days"]) else int(r["reg_lag_days"]),
        "enroll": None if pd.isna(r["enrollment"]) else int(r["enrollment"]),
        "status": r["status"], "results": bool(r["has_results"]),
        "afterPc": bool(r["registered_after_pc"]) if pd.notna(r["registered_after_pc"]) else False,
        "fda": bool(r["fda_regulated_drug"]) if pd.notna(r["fda_regulated_drug"]) else False,
        "title": str(r["title"])[:140],
    })
mol = pd.read_csv(ROOT / "output" / "per_molecule.csv")

html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>The Trial Was Registered After It Ended: explorer</title>
<style>
body{font-family:system-ui,sans-serif;max-width:980px;margin:2rem auto;padding:0 1rem;color:#1a1a1a}
h1{font-size:1.5rem} .sub{color:#555}
.controls{display:flex;gap:1rem;flex-wrap:wrap;margin:1rem 0}
label{font-size:.9rem} select{margin-left:.35rem}
#stats{font-weight:600;margin:.6rem 0}
table{border-collapse:collapse;width:100%;font-size:.88rem;margin-top:1rem}
th,td{border-bottom:1px solid #ddd;padding:.35rem .5rem;text-align:right}
th:first-child,td:first-child{text-align:left}
canvas{width:100%;border:1px solid #ddd}
#tip{position:absolute;background:#111;color:#fff;padding:.4rem .6rem;border-radius:6px;
font-size:.8rem;pointer-events:none;display:none;max-width:340px}
</style></head><body>
<h1>The Trial Was Registered After It Ended</h1>
<p class="sub">Interventional trials started 2018-2026 on ClinicalTrials.gov.
Supplement shelf vs prescription pharma control. Snapshot 2026-12-25.
Each dot is one trial: registration lag (x, days after start, clipped) vs
enrollment (y, log scale). Hover a dot for the trial.</p>
<div class="controls">
<label>Cohort<select id="cohort"><option value="">All</option>
<option value="supplement">Supplement</option><option value="pharma">Pharma</option></select></label>
<label>Sponsor<select id="sponsor"><option value="">All</option>
<option>Industry</option><option>Academic/other</option><option>Government</option></select></label>
<label>Molecule<select id="mol"><option value="">All</option></select></label>
<label><input type="checkbox" id="due"> Completed and due for results only</label>
</div>
<div id="stats"></div>
<canvas id="plot" width="940" height="460"></canvas>
<div id="tip"></div>
<h2>Per molecule</h2>
<div id="moltable"></div>
<script>
const DATA = __DATA__;
const MOL = __MOL__;
const molSel = document.getElementById('mol');
[...new Set(DATA.map(d=>d.mol))].sort().forEach(m=>{
  const o=document.createElement('option');o.textContent=m;molSel.appendChild(o);});
const canvas=document.getElementById('plot'), ctx=canvas.getContext('2d');
const tip=document.getElementById('tip');
let points=[];
function filtered(){
  const c=document.getElementById('cohort').value,
        s=document.getElementById('sponsor').value,
        m=molSel.value, due=document.getElementById('due').checked;
  return DATA.filter(d=>(!c||d.cohort===c)&&(!s||d.sponsor===s)&&(!m||d.mol===m)
    &&(!due||d.status==='COMPLETED'));
}
function draw(){
  const rows=filtered().filter(d=>d.lag!==null&&d.enroll);
  const after=rows.filter(d=>d.lag>0).length, afterPc=rows.filter(d=>d.afterPc).length;
  const res=rows.filter(d=>d.results).length;
  document.getElementById('stats').textContent =
    `${rows.length} trials · ${Math.round(100*after/rows.length)}% registered after start · `+
    `${Math.round(100*afterPc/rows.length)}% after primary completion · `+
    `${Math.round(100*res/rows.length)}% have results posted`;
  ctx.clearRect(0,0,940,460); points=[];
  const x0=60,x1=920,y0=20,y1=410;
  const X=lag=>x0+(Math.max(-730,Math.min(1095,lag))+730)/1825*(x1-x0);
  const Y=e=>y1-(Math.log10(Math.max(5,e))-0.7)/3.3*(y1-y0);
  ctx.strokeStyle='#999';ctx.beginPath();ctx.moveTo(X(0),y0);ctx.lineTo(X(0),y1);ctx.stroke();
  ctx.fillStyle='#555';ctx.font='12px system-ui';
  ctx.fillText('trial start',X(0)+5,y0+12);
  [-730,-365,0,365,730,1095].forEach(v=>ctx.fillText(v+'d',X(v)-12,y1+18));
  [10,50,200,1000,5000].forEach(v=>ctx.fillText(v,18,Y(v)+4));
  ctx.fillText('enrollment',8,y0-6);
  for(const d of rows){
    const x=X(d.lag),y=Y(d.enroll);
    ctx.fillStyle=d.cohort==='supplement'?'rgba(192,57,43,.55)':'rgba(36,113,163,.55)';
    ctx.beginPath();ctx.arc(x,y,d.sponsor==='Industry'?3.4:2.4,0,7);ctx.fill();
    points.push({x,y,d});
  }
}
canvas.addEventListener('mousemove',e=>{
  const r=canvas.getBoundingClientRect();
  const mx=(e.clientX-r.left)*940/r.width, my=(e.clientY-r.top)*460/r.height;
  let best=null,bd=100;
  for(const p of points){const dd=(p.x-mx)**2+(p.y-my)**2;if(dd<bd){bd=dd;best=p;}}
  if(best){const d=best.d;tip.style.display='block';
    tip.style.left=(e.pageX+12)+'px';tip.style.top=(e.pageY+12)+'px';
    tip.textContent=`${d.nct} · ${d.mol} · ${d.name} · lag ${d.lag}d · n=${d.enroll} · `+
      `${d.status}${d.results?' · results posted':' · no results'} — ${d.title}`;}
  else tip.style.display='none';
});
document.querySelectorAll('select,input').forEach(el=>el.addEventListener('change',draw));
draw();
const cols=[['molecule','Molecule'],['cohort','Cohort'],['n','Trials'],
 ['reg_after_start','Reg. after start'],['reg_after_pc','Reg. after completion'],
 ['median_enrollment','Median n'],['due_n','Due'],['results_rate','Results posted']];
let t='<table><tr>'+cols.map(c=>`<th>${c[1]}</th>`).join('')+'</tr>';
for(const r of MOL){t+='<tr>'+cols.map(c=>{
  let v=r[c[0]];
  if(typeof v==='number'&&c[0].includes('reg_')||c[0]==='results_rate')v=Math.round(v*100)+'%';
  return `<td>${v}</td>`;}).join('')+'</tr>';}
document.getElementById('moltable').innerHTML=t+'</table>';
</script></body></html>
"""
html = html.replace("__DATA__", json.dumps(rows))
html = html.replace("__MOL__", mol.to_json(orient="records"))
(ROOT / "explorer.html").write_text(html)
print(f"explorer.html written, {len(rows)} trials embedded")
