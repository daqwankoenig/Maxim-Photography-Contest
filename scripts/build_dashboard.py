#!/usr/bin/env python3
"""Build the static GitHub Pages standings dashboard.

Reads data/snapshots.csv + data/competitions.csv, takes the latest capture
(max checked_at_et), and writes:
  docs/standings.json  machine-readable latest standings
  docs/index.html      self-contained dashboard (embedded data, no deps)

Neutral public data only: rank, contestant display name, public profile
link. No vote totals/gaps (not published by Maxim).
Usage: python3 scripts/build_dashboard.py [--repo-root PATH]
"""
import argparse, csv, json, pathlib, sys
from collections import OrderedDict

REPO_URL = "https://github.com/daqwankoenig/Maxim-Photography-Contest"
RELEASES_URL = REPO_URL + "/releases"


def pool_label(pool):
    if pool == "round-2":
        return "Round 2 pool"
    if pool.startswith("group-"):
        return "Group " + pool.split("-", 1)[1]
    return pool.replace("-", " ").title()


def load(root):
    comps = {}
    with open(root / "data/competitions.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            comps[r["competition_id"]] = r["name"]
    with open(root / "data/snapshots.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("snapshots.csv is empty")
    latest = max(r["checked_at_et"] for r in rows)
    rows = [r for r in rows if r["checked_at_et"] == latest]
    pools = OrderedDict()
    for r in rows:
        key = (r["competition_id"], r["round"], r["pool"])
        pools.setdefault(key, []).append(r)
    competitions = OrderedDict()
    for (cid, rnd, pool), members in pools.items():
        members.sort(key=lambda r: int(r["rank"]))
        competitions.setdefault(cid, {"id": cid, "name": comps.get(cid, cid), "pools": []})
        competitions[cid]["pools"].append({
            "round": rnd,
            "pool": pool,
            "label": f"{rnd} — {pool_label(pool)}",
            "count": len(members),
            "standings": [{
                "rank": int(r["rank"]),
                "contestant": r["contestant"],
                "profile_url": r["profile_url"],
            } for r in members],
        })
    # Stable competition order: Paradise, Flash, Contrast, then any others.
    order = ["paradise-in-frame", "flash", "contrast", "passport", "focus", "grit"]
    ordered = [competitions[c] for c in order if c in competitions]
    ordered += [v for k, v in competitions.items() if k not in order]
    return {
        "checked_at_et": latest,
        "timezone": "America/New_York",
        "source": "Public Maxim profiles/leaderboards, recorded in data/snapshots.csv",
        "note": "Full listed standings including places outside the top 10. "
                "Vote totals and vote gaps are not included; Maxim does not "
                "publish absolute vote totals. Other parallel pools beyond "
                "tracked entry profiles may exist and are not included. "
                "Passport, Focus, and Grit omitted — no confirmed standings yet.",
        "repo_url": REPO_URL,
        "releases_url": RELEASES_URL,
        "competitions": ordered,
        "pool_count": sum(len(c["pools"]) for c in ordered),
        "contestant_rows": sum(p["count"] for c in ordered for p in c["pools"]),
    }


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Maxim Photography Competitions — Standings</title>
<style>
:root{--navy:#14213d;--gold:#c9a227;--bg:#f6f7f9;--card:#fff;--ink:#1a1a1a;--muted:#5a6472;--line:#e2e6ec}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink)}
header{background:var(--navy);color:#fff;padding:28px 20px 22px;border-bottom:4px solid var(--gold)}
header h1{margin:0 0 6px;font-size:1.55rem}header p{margin:2px 0;color:#cfd8e6}
header a{color:#f2d06b}main{max-width:1080px;margin:0 auto;padding:20px}
.controls{display:flex;flex-wrap:wrap;gap:10px;margin:6px 0 18px}
.controls input,.controls select{padding:10px 12px;border:1px solid var(--line);border-radius:8px;font-size:1rem;background:var(--card)}
.controls input{flex:1;min-width:220px}
h2{margin:30px 0 4px;font-size:1.3rem}.sub{color:var(--muted);margin:0 0 12px}
.podiums{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.podium{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.podium h3{margin:0 0 10px;font-size:1rem}
.step{display:flex;align-items:center;gap:10px;padding:6px 0;border-top:1px solid var(--line)}
.step:first-of-type{border-top:none}
.medal{width:28px;height:28px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-weight:700;flex:none}
.m1{background:#f2d06b}.m2{background:#d9dee6}.m3{background:#e0a878}
a{color:#1450b4;text-decoration:none}a:hover{text-decoration:underline}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;margin-bottom:18px}
th{background:var(--navy);color:#fff;text-align:left;padding:10px 14px}
td{padding:8px 14px;border-top:1px solid var(--line)}
tr:nth-child(even) td{background:#f0f3f8}
td.rank{font-weight:700;width:64px}
.poolhead{margin:22px 0 8px;font-size:1.05rem}
footer{max-width:1080px;margin:0 auto;padding:10px 20px 34px;color:var(--muted);font-size:.92rem}
.hidden{display:none}
</style>
</head>
<body>
<header>
<h1>Maxim Photography Competitions — Standings</h1>
<p id="checked"></p>
<p>Confirmed public standings · <a id="releases" href="#">Daily PDF releases</a> · <a id="repo" href="#">Repository &amp; data</a> · <a href="standings.json">standings.json</a></p>
</header>
<main>
<div class="controls">
<input id="q" type="search" placeholder="Search contestant…" aria-label="Search contestant">
<select id="comp" aria-label="Competition"><option value="">All competitions</option></select>
</div>
<div id="app"></div>
<p id="none" class="hidden">No contestants match.</p>
</main>
<footer id="foot"></footer>
<script>
const DATA = __DATA__;
document.getElementById('checked').textContent =
  'Checked ' + DATA.checked_at_et + ' ET (' + DATA.timezone + ') · ' +
  DATA.pool_count + ' tracked pools · ' + DATA.contestant_rows + ' listed places';
document.getElementById('releases').href = DATA.releases_url;
document.getElementById('repo').href = DATA.repo_url;
document.getElementById('foot').textContent = DATA.note + ' Source: ' + DATA.source + '.';
const sel = document.getElementById('comp');
DATA.competitions.forEach(c => { const o=document.createElement('option'); o.value=c.id; o.textContent=c.name; sel.appendChild(o); });
function link(row){ const a=document.createElement('a'); a.href=row.profile_url; a.textContent=row.contestant; a.rel='noopener'; return a; }
function render(){
  const q=document.getElementById('q').value.trim().toLowerCase(), cf=sel.value;
  const app=document.getElementById('app'); app.textContent=''; let any=false;
  DATA.competitions.forEach(c=>{
    if(cf && c.id!==cf) return;
    const pools=c.pools.map(p=>({p, rows:p.standings.filter(r=>!q||r.contestant.toLowerCase().includes(q))}))
                        .filter(x=>x.rows.length);
    if(!pools.length) return; any=true;
    const h=document.createElement('h2'); h.textContent=c.name; app.appendChild(h);
    const sub=document.createElement('p'); sub.className='sub';
    sub.textContent=c.pools.length+' tracked pool(s)'; app.appendChild(sub);
    if(!q){
      const grid=document.createElement('div'); grid.className='podiums';
      c.pools.forEach(p=>{
        const card=document.createElement('section'); card.className='podium';
        const t=document.createElement('h3'); t.textContent='Pool leaders — '+p.label+' ('+p.count+' listed)'; card.appendChild(t);
        [2,1,3].forEach(rank=>{
          const row=p.standings.find(r=>r.rank===rank); if(!row) return;
          const d=document.createElement('div'); d.className='step';
          const m=document.createElement('span'); m.className='medal m'+rank; m.textContent=rank;
          d.appendChild(m); d.appendChild(link(row)); card.appendChild(d);
        });
        grid.appendChild(card);
      });
      app.appendChild(grid);
    }
    pools.forEach(({p,rows})=>{
      const ph=document.createElement('h3'); ph.className='poolhead';
      ph.textContent=p.label+' — full standings ('+p.count+' listed)'; app.appendChild(ph);
      const table=document.createElement('table');
      const thead=document.createElement('thead'); const hr=document.createElement('tr');
      ['Rank','Contestant','Public profile'].forEach(x=>{const th=document.createElement('th');th.textContent=x;hr.appendChild(th);});
      thead.appendChild(hr); table.appendChild(thead);
      const tb=document.createElement('tbody');
      rows.forEach(r=>{
        const tr=document.createElement('tr');
        const td1=document.createElement('td'); td1.className='rank'; td1.textContent=r.rank;
        const td2=document.createElement('td'); td2.appendChild(link(r));
        const td3=document.createElement('td'); const a=link(r); a.textContent=r.profile_url; td3.appendChild(a);
        tr.append(td1,td2,td3); tb.appendChild(tr);
      });
      table.appendChild(tb); app.appendChild(table);
    });
  });
  document.getElementById('none').classList.toggle('hidden', any);
}
document.getElementById('q').addEventListener('input', render);
sel.addEventListener('change', render);
render();
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    args = ap.parse_args()
    root = pathlib.Path(args.repo_root)
    data = load(root)
    (root / "docs/standings.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    embedded = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    (root / "docs/index.html").write_text(
        HTML.replace("__DATA__", embedded), encoding="utf-8")
    print(f"checked {data['checked_at_et']} ET: {data['pool_count']} pools, "
          f"{data['contestant_rows']} rows -> docs/index.html, docs/standings.json")


if __name__ == "__main__":
    main()
