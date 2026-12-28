"""Build explorer.html: look up any county's friendship geography."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
county = pd.read_csv(DATA / "county_stats.csv", dtype={"fips": str})
regions = pd.read_csv(DATA / "friendship_regions.csv")
top_dest = json.loads((DATA / "top_destinations.json").read_text())
anchor = dict(zip(regions.friendship_region, regions.anchor))

records = []
for _, r in county.iterrows():
    if pd.isna(r.over500):
        continue
    records.append({
        "name": f"{r['name']}, {r.state}", "pop": int(r["pop"]),
        "self": round(r.self_share * 100, 1), "instate": round(r.instate_share * 100, 1),
        "over500": round(r.over500 * 100, 1), "med": round(r.med_friend_dist),
        "region_anchor": anchor.get(r.friendship_region, ""),
        "top": top_dest.get(r.fips, []),
    })
records.sort(key=lambda x: -x["pop"])

html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Where do your county's friends live? — Musing with Mike, build #110</title>
<style>
body{font-family:Georgia,serif;max-width:760px;margin:40px auto;padding:0 20px;color:#222;line-height:1.55}
h1{font-size:28px} input{width:100%;padding:10px;font-size:16px;box-sizing:border-box}
.card{border:1px solid #ddd;border-radius:8px;padding:16px 20px;margin:14px 0}
.bar{background:#eee;height:10px;border-radius:5px;overflow:hidden}.bar div{background:#1f3a5f;height:100%}
small{color:#666} table{border-collapse:collapse;width:100%} td{padding:3px 8px 3px 0}
</style></head><body>
<h1>Where do your county's friends live?</h1>
<p>Meta's Social Connectedness Index measures, for every pair of US counties, the
relative probability that two residents are Facebook friends. Search a county to see
how local its friendships are, and where its friends actually live.
Part of <b>America's Friendship Capital Is Phoenix</b> (Musing with Mike, build #110).</p>
<input id="q" placeholder="Type a county, e.g. San Francisco, Maricopa, Cook..." autocomplete="off">
<div id="out"></div>
<script>
const DATA = __DATA__;
const out = document.getElementById('out');
function render(list){
  out.innerHTML = list.slice(0,6).map(c => `
  <div class="card"><h2 style="margin:0">${c.name}</h2>
  <small>Population ${c.pop.toLocaleString()} · friendship region anchored by ${c.region_anchor}</small>
  <p><b>${c.self}%</b> of friends live in the same county ·
     <b>${c.instate}%</b> in the same state ·
     <b>${c.over500}%</b> live 500+ miles away ·
     median friend is <b>${c.med} miles</b> away</p>
  <div class="bar"><div style="width:${c.over500}%"></div></div>
  <small>Share of friends 500+ miles away</small>
  <h3>Top friend destinations</h3>
  <table>${c.top.map(t=>`<tr><td>${t.name}</td><td>${(t.share*100).toFixed(1)}%</td><td><small>${t.dist} mi</small></td></tr>`).join('')}</table>
  </div>`).join('') || '<p>No match.</p>';
}
render(DATA.filter(c => ['San Francisco County, CA','Maricopa County, AZ','Cook County, IL'].includes(c.name)));
document.getElementById('q').addEventListener('input', e => {
  const q = e.target.value.toLowerCase();
  render(q ? DATA.filter(c => c.name.toLowerCase().includes(q)) : DATA.slice(0,6));
});
</script></body></html>"""
html = html.replace("__DATA__", json.dumps(records))
(ROOT / "explorer.html").write_text(html)
print("explorer.html", len(html) // 1024, "KB,", len(records), "counties")
