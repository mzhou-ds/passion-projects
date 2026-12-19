"""Build explorer.html: pick an ancestry group, see its three marriage
markets (married pre-entry / post-entry / US-born) from output/by_group.csv.
Self-contained, no external assets."""
import json
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
grp = pd.read_csv(ROOT / "output" / "by_group.csv")
data = {}
for _, r in grp.iterrows():
    data[r.group] = {
        "overall": None if pd.isna(r.overall_same) else round(r.overall_same, 1),
        "pre": None if pd.isna(r.pre_same) else round(r.pre_same, 1),
        "post": None if pd.isna(r.post_same) else round(r.post_same, 1),
        "usborn": None if pd.isna(r.usborn_same) else round(r.usborn_same, 1),
        "n": int(r.n),
    }

html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Married Before the Flight — explorer</title>
<style>
body{font-family:Georgia,serif;max-width:720px;margin:2rem auto;padding:0 1rem;color:#222}
h1{font-size:1.5rem} select{font-size:1rem;padding:.3rem}
.bar-row{display:flex;align-items:center;gap:.6rem;margin:.55rem 0}
.bar-lab{width:230px;text-align:right;font-size:.9rem}
.bar{height:26px;background:#1f6f5b;border-radius:3px;min-width:2px}
.bar.post{background:#e0a458}.bar.us{background:#7a9cc6}.bar.ov{background:#999}
.val{font-weight:bold}
.note{color:#666;font-size:.85rem;margin-top:1.2rem}
</style></head><body>
<h1>Married Before the Flight</h1>
<p>Share married to someone of the <b>same ancestry</b>, by where the
marriage was formed. ACS 2024 1-year PUMS, married people reporting each
first ancestry. Pick a group:</p>
<select id="g"></select>
<div id="out"></div>
<p class="note">“Pre-entry” = foreign-born, year of most recent marriage
before year of entry to the US: the marriage was formed abroad.
Cells with fewer than 80 sampled people are hidden. Ancestry is
self-reported first ancestry (ANC1P), finer than race.</p>
<script>
const DATA = __DATA__;
const sel = document.getElementById('g');
Object.keys(DATA).forEach(k=>{const o=document.createElement('option');
  o.value=k;o.textContent=k;sel.appendChild(o);});
function row(lab,v,cls){
  if(v===null) return `<div class="bar-row"><div class="bar-lab">${lab}</div>
    <div class="val">too few sampled</div></div>`;
  return `<div class="bar-row"><div class="bar-lab">${lab}</div>
    <div class="bar ${cls}" style="width:${v*3.4}px"></div>
    <div class="val">${v}%</div></div>`;
}
function draw(){
  const d = DATA[sel.value];
  document.getElementById('out').innerHTML =
    row('Foreign-born, married pre-entry', d.pre, '') +
    row('Foreign-born, married post-entry', d.post, 'post') +
    row('US-born', d.usborn, 'us') +
    row('Overall (the headline number)', d.overall, 'ov') +
    `<p class="note">Sampled married people: ${d.n.toLocaleString()}</p>`;
}
sel.onchange = draw; sel.value = 'Chinese'; draw();
</script></body></html>
""".replace("__DATA__", json.dumps(data))

(ROOT / "explorer.html").write_text(html)
print("wrote explorer.html", len(html))
