"""07_explorer.py — build a small self-contained explorer.html: pick a
food, see the brand spread (p10 / median / p90 for sugar and sodium),
the lowest- and highest-sugar brands, and the named extremes.
"""
import json

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>The Brand Is the Nutrient — explorer</title>
<style>
  body { font-family: Georgia, serif; max-width: 760px; margin: 40px auto;
         padding: 0 20px; color: #222; line-height: 1.5; }
  h1 { font-size: 26px; margin-bottom: 4px; }
  .sub { color: #666; margin-top: 0; }
  select { font-size: 18px; padding: 8px; margin: 12px 0; }
  table { border-collapse: collapse; width: 100%; margin: 16px 0; }
  th, td { border-bottom: 1px solid #ddd; padding: 8px 10px; text-align: left; }
  th { background: #f4f4f4; }
  .big { font-size: 20px; font-weight: bold; }
  .note { color: #666; font-size: 14px; }
  .bar { height: 14px; background: #e07a5f; border-radius: 3px; }
  .barwrap { background: #eee; border-radius: 3px; }
</style>
</head>
<body>
<h1>The Brand Is the Nutrient</h1>
<p class="sub">Same food, different brand, different food. Pick a food and see
how far apart the brands sit. All values per 100 g, from 5,154 US products
in Open Food Facts.</p>
<label for="food"><b>Food:</b></label>
<select id="food"></select>
<div id="out"></div>
<p class="note">p10 / p90 are the 10th and 90th percentile products in that food.
Brand medians use brands with at least 5 products in the food. See the
README for methods, robustness checks and limitations.</p>
<script>
const DATA = __DATA__;
const sel = document.getElementById('food');
DATA.forEach((r, i) => {
  const o = document.createElement('option');
  o.value = i; o.textContent = r.food + '  (n=' + r.n + ')';
  sel.appendChild(o);
});
function fmt(v, digits) { return v === null || v === undefined ? '—' : v.toFixed(digits); }
function row(nut, label, unit) {
  const n = nut; if (!n) return '';
  return `<tr><td>${label}</td><td>${fmt(n.p10, 1)}</td><td><b>${fmt(n.median, 1)}</b></td>`
    + `<td>${fmt(n.p90, 1)}</td><td>${fmt(n.gap_p90_p10, 1)}</td></tr>`;
}
function render() {
  const r = DATA[+sel.value];
  const s = r.nutrients.sugars_100g || {};
  const na = r.nutrients.sodium_100g || {};
  const bm = r.brand_medians || {};
  const bs = bm.sugars_100g;
  let h = `<h2>${r.food} <span class="note">(n=${r.n} products)</span></h2>`;
  h += `<table><tr><th></th><th>Best 10%</th><th>Median</th><th>Worst 10%</th><th>Gap</th></tr>`
    + row(s, 'Sugar (g/100g)', 'g') + row(na, 'Sodium (g/100g)', 'g') + `</table>`;
  if (bs) {
    h += `<p>Lowest-sugar brand: <b>${bs.lowest_brand.brand}</b> `
      + `(${bs.lowest_brand.median} g/100g, n=${bs.lowest_brand.n})<br>`
      + `Highest-sugar brand: <b>${bs.highest_brand.brand}</b> `
      + `(${bs.highest_brand.median} g/100g, n=${bs.highest_brand.n})</p>`;
  }
  if (s.lowest) {
    h += `<p>Least sugar on the shelf: <b>${s.lowest.product}</b> `
      + (s.lowest.brand ? `(${s.lowest.brand})` : '') + ` — ${s.lowest.value} g/100g<br>`
      + `Most sugar on the shelf: <b>${s.highest.product}</b> `
      + (s.highest.brand ? `(${s.highest.brand})` : '') + ` — ${s.highest.value} g/100g</p>`;
  }
  document.getElementById('out').innerHTML = h;
}
sel.addEventListener('change', render);
sel.value = DATA.findIndex(r => r.food === 'Peanut butter');
render();
</script>
</body>
</html>
"""


def main():
    rows = json.load(open("data/spread.json"))
    html = HTML_TEMPLATE.replace("__DATA__", json.dumps(rows))
    with open("explorer.html", "w") as f:
        f.write(html)
    print("explorer.html written,", len(html), "bytes")


if __name__ == "__main__":
    main()
