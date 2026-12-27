"""Build explorer.html: pick any of 93 countries, see its 10 closest
Netflix chart neighbours (overall / Films / TV). Data embedded from
data/partner_top10.json so the file works standalone."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
data = json.load(open(BASE / "data" / "partner_top10.json"))

html = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Netflix Chart Twins — Musing with Mike</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:820px;margin:2rem auto;padding:0 1rem;color:#222}
 h1{font-size:1.5rem} select{font-size:1rem;padding:.35rem}
 .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem;margin-top:1rem}
 .card{border:1px solid #ddd;border-radius:10px;padding:1rem}
 .card h2{font-size:1rem;margin-top:0}
 ol{margin:0;padding-left:1.3rem} li{margin:.3rem 0}
 .bar{height:6px;background:#d80621;border-radius:3px;margin-top:2px}
 .note{color:#555;font-size:.9rem}
</style></head><body>
<h1>Who is your country's Netflix twin?</h1>
<p>Mean shared titles per weekly Top 10 list, 286 weeks (2021-07-04 to
2026-12-20), 94 countries. Canada's nearest neighbour is Iceland.
America's is Canada. Nobody's is America.</p>
<label>Country: <select id="pick"></select></label>
<div class="cols" id="out"></div>
<p class="note">Source: Netflix Tudum Top 10 country files. Russia excluded
from partner lists (35 weeks of data). Build #109, Musing with Mike.</p>
<script>
const DATA = __DATA__;
const pick = document.getElementById('pick');
Object.keys(DATA).sort((a,b)=>DATA[a].name.localeCompare(DATA[b].name))
  .forEach(iso=>{const o=document.createElement('option');o.value=iso;
    o.textContent=DATA[iso].name;pick.appendChild(o);});
pick.value='CA';
function render(){
  const d=DATA[pick.value];
  document.getElementById('out').innerHTML =
    [['overall','All lists'],['films','Films only'],['tv','TV only']]
    .map(([k,label])=>`<div class="card"><h2>${label}</h2><ol>`+
      d[k].map(([iso,name,v])=>`<li>${name} — ${v.toFixed(2)} of 10
        <div class="bar" style="width:${v*10}%"></div></li>`).join('')+
      `</ol></div>`).join('');
}
pick.onchange=render; render();
</script></body></html>
"""
out = BASE / "explorer.html"
out.write_text(html.replace("__DATA__", json.dumps(data)))
print(out, out.stat().st_size)
