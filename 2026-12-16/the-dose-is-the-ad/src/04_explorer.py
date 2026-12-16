"""Generate explorer.html: where does your dose sit on the shelf?"""
import json
import os

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")
REF = {"melatonin": 0.3, "vitamin_d": 15, "vitamin_b12": 2.4, "magnesium": 420,
       "zinc": 11, "ashwagandha": 600, "creatine": 5, "l_theanine": 200,
       "berberine": 1500, "nmn": 500, "lions_mane": 1000, "tongkat_ali": 400}
LABELS = {"melatonin": "Melatonin (mg)", "vitamin_d": "Vitamin D (mcg)",
          "vitamin_b12": "Vitamin B12 (mcg)", "magnesium": "Magnesium (mg)",
          "zinc": "Zinc (mg)", "ashwagandha": "Ashwagandha (mg)",
          "creatine": "Creatine (g)", "l_theanine": "L-theanine (mg)",
          "berberine": "Berberine (mg)", "nmn": "NMN (mg)",
          "lions_mane": "Lion's mane (mg)", "tongkat_ali": "Tongkat ali (mg)"}


def main():
    df = pd.read_csv(os.path.join(ROOT, "data", "labels.csv"))
    med = df.groupby("ingredient").dose_per_serving.transform("median")
    df = df[df.dose_daily_max.notna() & (df.dose_per_serving < 100 * med)]
    data = {ing: {"label": LABELS[ing], "ref": REF[ing],
                  "doses": sorted(round(float(x), 3)
                                  for x in g.dose_daily_max)}
            for ing, g in df.groupby("ingredient")}
    html = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>The Dose Is the Ad — shelf explorer</title>
<style>body{font-family:system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px;line-height:1.5}
select,input{font-size:16px;padding:6px} #out{margin-top:20px;font-size:18px}</style></head>
<body><h1>Where does your dose sit on the shelf?</h1>
<p>Daily dose as labeled, from 695 US supplement labels sampled in NIH's
Dietary Supplement Label Database (build #98, Musing with Mike). Pick an
ingredient, enter the daily dose on your bottle.</p>
<select id="ing"></select> <input id="dose" type="number" step="any" placeholder="your daily dose">
<div id="out"></div>
<script>
const DATA = __DATA__;
const sel = document.getElementById('ing');
for (const k in DATA) { const o=document.createElement('option'); o.value=k; o.textContent=DATA[k].label; sel.appendChild(o); }
function update(){
  const d = DATA[sel.value], v = parseFloat(document.getElementById('dose').value);
  const med = d.doses[Math.floor(d.doses.length/2)];
  let txt = `Shelf median: ${med} (n=${d.doses.length}). Reference dose: ${d.ref}.`;
  if (!isNaN(v) && v>0){
    const pct = Math.round(100*d.doses.filter(x=>x<=v).length/d.doses.length);
    txt += ` Your dose sits at the ${pct}th percentile of the shelf and is ${(v/d.ref).toFixed(1)}x the reference dose.`;
  }
  document.getElementById('out').textContent = txt;
}
sel.onchange = update; document.getElementById('dose').oninput = update; update();
</script></body></html>"""
    html = html.replace("__DATA__", json.dumps(data))
    with open(os.path.join(ROOT, "explorer.html"), "w") as f:
        f.write(html)
    print("explorer.html written")


if __name__ == "__main__":
    main()
