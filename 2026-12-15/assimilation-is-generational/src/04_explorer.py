"""Build explorer.html: pick a nutrient, see the assimilation clock."""
import json
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "explorer.html")

clock = pd.read_csv(os.path.join(DATA, "assimilation_clock.csv"))
clock = clock[clock.nutrient.isin(
    ["protein", "sugar", "fiber", "satfat", "sodium", "potassium",
     "alcohol", "caffeine", "calcium", "folate"])]
records = clock[["nutrient", "ethnicity", "white_ref", "gap0",
                 "slope_per_decade", "years_to_close", "pct_closed_30y",
                 "pct_closed_gen2"]].round(2).to_dict("records")

html = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>The Assimilation Clock — explorer</title>
<style>
body{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;
padding:0 1rem;color:#222} select{font-size:1rem;padding:.3rem}
.bar-row{display:flex;align-items:center;gap:.6rem;margin:.45rem 0}
.bar-lab{width:210px;text-align:right;font-size:.92rem}
.bar-track{flex:1;background:#eee;height:22px;position:relative}
.bar{height:100%} .teal{background:#1b7f79}.rust{background:#c7512c}
.note{color:#555;font-size:.9rem}
</style></head><body>
<h1>The Assimilation Clock</h1>
<p>How much of an immigrant group's arrival diet gap (vs US-born White
adults, per 1,000 kcal, age-adjusted) is closed after 30 years of US
residence, and how much is closed in the US-born generation?
NHANES 2011-2018. Build #97, Musing with Mike.</p>
<label>Nutrient <select id="nut"></select></label>
<div id="out"></div>
<p class="note">Gaps near zero at arrival (Hispanic sugar, calcium) make
percentages explode; those rows are shown for completeness and excluded
from the headline medians. Years-to-close extrapolates the linear
residence slope; treat it as a clock speed, not a forecast.</p>
<script>
const DATA = __DATA__;
const sel = document.getElementById('nut');
[...new Set(DATA.map(d=>d.nutrient))].forEach(n=>{
  const o=document.createElement('option');o.value=n;o.textContent=n;
  sel.appendChild(o);});
function bar(lab,val,cls){
  const w=Math.max(0,Math.min(130,val));
  return `<div class="bar-row"><div class="bar-lab">${lab}</div>
  <div class="bar-track"><div class="bar ${cls}" style="width:${w/1.3}%"></div></div>
  <div>${val.toFixed(0)}%</div></div>`;}
function render(){
  const rows=DATA.filter(d=>d.nutrient===sel.value);
  document.getElementById('out').innerHTML=rows.map(d=>`
   <h3>${d.ethnicity==='Asian'?'Asian':'Hispanic'} immigrants</h3>
   <p class="note">Arrival gap ${d.gap0>0?'+':''}${d.gap0} per 1,000 kcal
   vs White reference ${d.white_ref}; slope ${d.slope_per_decade} per decade;
   linear clock ${isFinite(d.years_to_close)?Math.round(d.years_to_close)+' years to close':'does not close'}.</p>
   ${bar('closed after 30 years',d.pct_closed_30y,'teal')}
   ${bar('closed in US-born generation',d.pct_closed_gen2,'rust')}`).join('');
}
sel.addEventListener('change',render); render();
</script></body></html>
"""
with open(OUT, "w") as f:
    f.write(html.replace("__DATA__", json.dumps(records)))
print("wrote", OUT)
