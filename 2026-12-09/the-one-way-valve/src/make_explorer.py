"""Build ../explorer.html from ../output/explorer_data.json (self-contained)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = (ROOT / "output" / "explorer_data.json").read_text()

html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The One-Way Valve — name explorer</title>
<style>
 body{font-family:Georgia,serif;max-width:860px;margin:2rem auto;padding:0 1rem;color:#1a1a2e}
 h1{font-size:1.6rem} .sub{color:#555}
 select{font-size:1rem;padding:.4rem;width:100%;max-width:340px}
 canvas{width:100%;height:420px}
 .legend span{display:inline-block;margin-right:1.2rem}
 .sw{display:inline-block;width:14px;height:4px;vertical-align:middle;margin-right:.35rem}
</style></head><body>
<h1>The One-Way Valve: name explorer</h1>
<p class="sub">Share of babies given each name, Canada vs the United States,
1991-2024. Pick a name. Red is Canada, blue is the US. Data: Statistics
Canada table 17-10-0147-01 and SSA baby-name files.</p>
<select id="pick"></select>
<p class="legend"><span><i class="sw" style="background:#c0392b"></i>Canada</span>
<span><i class="sw" style="background:#2471a3"></i>United States</span>
<span id="note"></span></p>
<canvas id="c" width="1600" height="840"></canvas>
<script>
const DATA = __DATA__;
const pick = document.getElementById('pick');
Object.keys(DATA.names).sort().forEach(n=>{
  const o=document.createElement('option');o.value=n;
  o.textContent=n+' ('+(DATA.names[n].sex==='M'?'boys':'girls')+')';pick.appendChild(o);});
pick.value = DATA.names['Charlotte'] ? 'Charlotte' : Object.keys(DATA.names)[0];
function draw(){
  const e = DATA.names[pick.value], years = DATA.years;
  const cv = document.getElementById('c'), ctx = cv.getContext('2d');
  const W=cv.width,H=cv.height,L=110,R=30,T=30,B=70;
  ctx.clearRect(0,0,W,H);
  const ymax = Math.max(...e.ca,...e.us)*1.15 || 1;
  ctx.strokeStyle='#ccc';ctx.fillStyle='#555';ctx.font='26px Georgia';
  for(let i=0;i<=4;i++){const y=T+(H-T-B)*i/4,v=ymax*(1-i/4);
    ctx.beginPath();ctx.moveTo(L,y);ctx.lineTo(W-R,y);ctx.stroke();
    ctx.fillText(v.toFixed(2)+'%',10,y+8);}
  years.forEach((yr,i)=>{if(yr%5===1||yr===2024){
    const x=L+(W-L-R)*i/(years.length-1);ctx.fillText(yr,x-24,H-25);}});
  [['ca','#c0392b'],['us','#2471a3']].forEach(([k,col])=>{
    ctx.strokeStyle=col;ctx.lineWidth=5;ctx.beginPath();
    e[k].forEach((v,i)=>{const x=L+(W-L-R)*i/(years.length-1),
      y=T+(H-T-B)*(1-v/ymax); i?ctx.lineTo(x,y):ctx.moveTo(x,y);});
    ctx.stroke();});
  const last=i=>e[i][e[i].length-1];
  document.getElementById('note').textContent =
    '2024: Canada '+last('ca').toFixed(2)+'% vs US '+last('us').toFixed(2)+'% of babies';
}
pick.addEventListener('change',draw);draw();
</script></body></html>
"""
(ROOT / "explorer.html").write_text(html.replace("__DATA__", data))
print("explorer.html written,", len(json.loads(data)["names"]), "names")
