"""Build explorer.html: searchable occupation homogamy table (from output CSV)."""
import json
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
g = pd.read_csv(ROOT / "output" / "occupation_homogamy_by_sex.csv")
g = g[g.n >= 100].copy()
rows = [
    {"label": r.label, "sex": r.sex_label, "n": int(r.n),
     "share": round(float(r.share_same) * 100, 1),
     "expected": round(float(r.expected_share) * 100, 2),
     "lift": round(float(r.lift), 1)}
    for r in g.itertuples()
]
html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Marry Inside the Job: occupation explorer</title>
<style>
body{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;margin:2rem auto;max-width:900px;padding:0 1rem;color:#1a1a1a}
input{width:100%;padding:.6rem;font-size:1rem;margin:.5rem 0 1rem}
table{border-collapse:collapse;width:100%}th,td{padding:.4rem .6rem;border-bottom:1px solid #ddd;text-align:left}
th{cursor:pointer;background:#f4f6f8}td.num,th.num{text-align:right}
.bar{height:10px;background:#38618c;display:inline-block;vertical-align:middle}
</style></head><body>
<h1>Does your job marry itself?</h1>
<p>Share of coupled, both-employed people whose partner has the exact same
detailed occupation, ACS 2024 1-year PUMS (householder couples, opposite-sex,
weighted). "Expected" is the share under random pairing given how common the
job is among partners of the other sex. Lift = share / expected. Occupations
with fewer than 100 sampled people of that sex are hidden. Click a header to sort.</p>
<input id="q" placeholder="Search an occupation, e.g. software, nurse, teacher, police">
<table><thead><tr>
<th data-k="label">Occupation</th><th data-k="sex">Sex</th>
<th data-k="share" class="num">Partner same job %</th><th></th>
<th data-k="expected" class="num">Expected %</th>
<th data-k="lift" class="num">Lift</th><th data-k="n" class="num">Sample n</th>
</tr></thead><tbody id="tb"></tbody></table>
<script>
const DATA = __DATA__;
let rows = DATA.slice().sort((a,b)=>b.share-a.share);
function render(){
  const q = document.getElementById('q').value.toLowerCase();
  const tb = document.getElementById('tb');
  tb.innerHTML = rows.filter(r=>r.label.toLowerCase().includes(q)).slice(0,300)
    .map(r=>`<tr><td>${r.label}</td><td>${r.sex}</td><td class="num">${r.share}</td>
      <td><span class="bar" style="width:${Math.min(r.share*2.2,110)}px"></span></td>
      <td class="num">${r.expected}</td><td class="num">${r.lift}x</td>
      <td class="num">${r.n}</td></tr>`).join('');
}
document.getElementById('q').addEventListener('input', render);
document.querySelectorAll('th[data-k]').forEach(th=>th.addEventListener('click',()=>{
  const k=th.dataset.k;
  rows.sort((a,b)=> typeof a[k]==='string' ? a[k].localeCompare(b[k]) : b[k]-a[k]);
  render();
}));
render();
</script></body></html>
""".replace("__DATA__", json.dumps(rows))
(ROOT / "explorer.html").write_text(html)
print("wrote explorer.html with", len(rows), "rows")
