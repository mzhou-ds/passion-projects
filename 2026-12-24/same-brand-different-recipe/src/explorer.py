"""Build explorer.html: pick a category and nutrient, see country medians
(product level) and the brand-matched recipe ratio vs the US."""
import json
import pandas as pd

med = pd.read_csv("output/category_country_medians.csv")
r = pd.read_csv("output/matched_ratios.csv")
agg = (r.groupby(["category", "country", "nutrient"])
         .agg(ratio=("ratio", "median"), n=("ratio", "size")).reset_index())
data = {"medians": med.where(med.notna(), None).to_dict("records"),
        "ratios": agg.where(agg.notna(), None).to_dict("records")}
html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Same Brand, Different Recipe — explorer</title>
<style>
body{font-family:system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem;color:#222}
select{font-size:1rem;padding:.3rem;margin-right:.6rem}
table{border-collapse:collapse;margin-top:1rem;width:100%}
td,th{border-bottom:1px solid #ddd;padding:.45rem .6rem;text-align:right}
td:first-child,th:first-child{text-align:left}
.bar{height:14px;background:#2471a3;display:inline-block;vertical-align:middle}
.note{color:#555;font-size:.9rem}
</style></head><body>
<h1>Same Brand, Different Recipe</h1>
<p>Pick a shelf category and a nutrient. <b>Product median</b> is what the
country's shelf looks like. <b>Recipe ratio</b> compares the same brand in the
same category against its US version, so it strips out assortment.
A ratio of 1.00 means the recipe crossed the border unchanged.</p>
<select id="cat"></select><select id="nut"></select>
<div id="out"></div>
<p class="note">Source: Open Food Facts bulk export, single-country products,
brand x category cells with at least 4 products. See README for methods and caveats.</p>
<script>
const DATA = __DATA__;
const NUTS = {"sugar":"sugars_100g","salt":"salt_100g","saturated fat":"saturated-fat_100g",
"protein":"proteins_100g","fiber":"fiber_100g","energy":"energy-kcal_100g"};
const cats=[...new Set(DATA.medians.map(d=>d.category))].sort();
const catSel=document.getElementById('cat'), nutSel=document.getElementById('nut');
cats.forEach(c=>catSel.add(new Option(c,c)));
Object.keys(NUTS).forEach(n=>nutSel.add(new Option(n,n)));
catSel.value='sodas';
function render(){
  const cat=catSel.value, nut=nutSel.value, col=NUTS[nut];
  const rows=DATA.medians.filter(d=>d.category===cat);
  const max=Math.max(...rows.map(d=>d[col]||0));
  let h='<table><tr><th>country</th><th>products</th><th>product median /100g</th><th></th><th>recipe ratio vs US</th><th>brands matched</th></tr>';
  for(const d of rows){
    const rr=DATA.ratios.find(x=>x.category===cat&&x.country===d.country&&x.nutrient===nut);
    const v=d[col];
    h+='<tr><td>'+d.country+'</td><td>'+d.n.toLocaleString()+'</td><td>'+
      (v==null?'—':v.toFixed(2))+'</td><td style="text-align:left"><span class="bar" style="width:'+
      (v&&max?Math.round(160*v/max):0)+'px"></span></td><td>'+
      (d.country==='US'?'1.00 (base)':(rr?rr.ratio.toFixed(2):'—'))+'</td><td>'+
      (rr?rr.n:'—')+'</td></tr>';
  }
  document.getElementById('out').innerHTML=h+'</table>';
}
catSel.onchange=render; nutSel.onchange=render; render();
</script></body></html>"""
html = html.replace("__DATA__", json.dumps(data))
open("explorer.html", "w").write(html)
print("explorer.html", len(html))
