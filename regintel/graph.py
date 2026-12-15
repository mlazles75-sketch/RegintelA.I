"""An Obsidian-style knowledge graph of signals: desks and agencies are hubs, each signal links to them.

The layout is computed here in Python (a small force simulation: everything pushes
apart, links pull together), so the browser only has to draw it and handle hovering.
"""

import html
import json

import numpy as np

from regintel.signals import DESK_COLORS


def build_graph(signals, max_signals: int = 90):
    nodes, edges, index = [], [], {}

    def add(key, **attrs):
        if key not in index:
            index[key] = len(nodes)
            nodes.append({"id": key, **attrs})
        return index[key]

    for s in signals[:max_signals]:
        sid = add(f"s:{s['link'] or s['title']}", kind="signal", label=s["title"],
                  color=DESK_COLORS.get(s["desks"][0], "#8b949e"), link=s["link"],
                  meta=f"{s['agency']} · {s['kind']} · {s['date'] or ''}")
        for d in s["desks"]:
            edges.append((sid, add(f"d:{d}", kind="desk", label=d, color=DESK_COLORS.get(d, "#8b949e"))))
        edges.append((sid, add(f"a:{s['agency']}", kind="agency", label=s["agency"], color="#8b949e")))
    return nodes, edges


def layout(nodes, edges, iterations: int = 350, seed: int = 7) -> np.ndarray:
    """Positions in a 0..1 box. Hubs repel strongly; links behave like springs."""
    n = len(nodes)
    if n == 0:
        return np.zeros((0, 2))
    rng = np.random.default_rng(seed)
    pos = rng.uniform(-1, 1, (n, 2))
    mass = np.array([6.0 if nd["kind"] == "desk" else 3.0 if nd["kind"] == "agency" else 1.0 for nd in nodes])
    e = np.array(edges, dtype=int).reshape(-1, 2)
    for step in range(iterations):
        delta = pos[:, None, :] - pos[None, :, :]
        dist2 = (delta ** 2).sum(-1) + 0.01
        rep = (delta / dist2[..., None] * (mass[:, None] * mass[None, :])[..., None]).sum(1) * 0.0022
        force = rep - pos * 0.06                       # gentle pull to the center
        if len(e):
            d = pos[e[:, 1]] - pos[e[:, 0]]
            pull = d * 0.08
            np.add.at(force, e[:, 0], pull)
            np.add.at(force, e[:, 1], -pull / mass[e[:, 1], None])
        cool = 1 - step / iterations
        pos += np.clip(force, -0.08, 0.08) * cool
    lo, hi = pos.min(0), pos.max(0)
    return (pos - lo) / np.where(hi - lo == 0, 1, hi - lo)


def graph_html(signals, height: int = 520) -> str:
    nodes, edges = build_graph(signals)
    pos = layout(nodes, edges)
    w, h, pad = 1000, height, 46
    for nd, (x, y) in zip(nodes, pos):
        nd["x"], nd["y"] = round(pad + x * (w - 2 * pad), 1), round(pad + y * (h - 2 * pad), 1)
    data = json.dumps({"nodes": nodes, "edges": edges}).replace("</", "<\\/")  # safe inside <script>
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;background:transparent;font-family:Inter,system-ui,sans-serif;}}
.wrap{{position:relative;border:1px solid #232A33;border-radius:12px;overflow:hidden;
  background:radial-gradient(circle at 50% 40%,#141A22 0%,#0E1116 70%);}}
.wrap:before{{content:"";position:absolute;inset:0;background-image:radial-gradient(#1E252E 1px,transparent 1px);
  background-size:22px 22px;opacity:.55;pointer-events:none;}}
svg{{display:block;width:100%;height:auto;position:relative;}}
line{{stroke:#3A4452;stroke-opacity:.35;stroke-width:.8;transition:stroke-opacity .15s;}}
line.hl{{stroke:#9CC9FF;stroke-opacity:.9;stroke-width:1.3;}}
circle{{transition:opacity .15s, r .15s;cursor:pointer;}}
.dim circle:not(.hl), .dim text:not(.hl){{opacity:.15;}} .dim line:not(.hl){{stroke-opacity:.06;}}
text{{fill:#C9D1D9;font-size:12px;pointer-events:none;}}
text.desk{{font-weight:600;font-size:13px;fill:#E6EDF3;}} text.agency{{fill:#8B949E;font-size:10.5px;}}
.hub{{filter:url(#glow);}}
@keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:.8}}}} .halo{{animation:pulse 3.2s ease-in-out infinite;}}
#tip{{position:absolute;pointer-events:none;background:#161B22;border:1px solid #30363D;border-radius:8px;
  padding:8px 10px;color:#E6EDF3;font-size:12px;max-width:320px;display:none;box-shadow:0 8px 24px rgba(0,0,0,.4);}}
#tip small{{color:#8B949E;display:block;margin-top:3px;}}
.legend{{position:absolute;left:12px;bottom:10px;font-size:11px;color:#8B949E;}}
</style></head><body><div class="wrap" id="wrap">
<svg id="g" viewBox="0 0 {w} {h}"><defs><filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
<feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs></svg>
<div id="tip"></div><div class="legend">Hover a dot to see the signal · click to open the source</div></div>
<script>
const D={data};const W={w};const svg=document.getElementById('g'),tip=document.getElementById('tip'),wrap=document.getElementById('wrap');
const NS='http://www.w3.org/2000/svg';const el=(t,a)=>{{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e;}};
const nb=D.nodes.map(()=>new Set());const lines=D.edges.map(([a,b])=>{{nb[a].add(b);nb[b].add(a);
  const l=el('line',{{x1:D.nodes[a].x,y1:D.nodes[a].y,x2:D.nodes[b].x,y2:D.nodes[b].y}});svg.appendChild(l);return l;}});
const circles=[],labels=[];
D.nodes.forEach((n,i)=>{{const r=n.kind==='desk'?11:n.kind==='agency'?5:3.6;
  if(n.kind==='desk'){{svg.appendChild(el('circle',{{cx:n.x,cy:n.y,r:22,fill:n.color,opacity:.18,class:'halo'}}));}}
  const c=el('circle',{{cx:n.x,cy:n.y,r:r,fill:n.kind==='agency'?'#1C232C':n.color,stroke:n.kind==='agency'?'#8B949E':'#0E1116',
    'stroke-width':n.kind==='agency'?1.2:1.5,class:n.kind==='desk'?'hub':''}});
  c.addEventListener('mouseenter',ev=>focus(i,ev));c.addEventListener('mousemove',ev=>move(ev));c.addEventListener('mouseleave',blur);
  if(n.link)c.addEventListener('click',()=>window.open(n.link,'_blank'));svg.appendChild(c);circles[i]=c;
  if(n.kind!=='signal'){{const off=n.kind==='desk'?16:9,flip=n.x>W*0.78;const t=el('text',{{x:flip?n.x-off:n.x+off,y:n.y+4,class:n.kind,'text-anchor':flip?'end':'start'}});t.textContent=n.label;svg.appendChild(t);labels[i]=t;}}
}});
function focus(i,ev){{svg.classList.add('dim');circles[i].classList.add('hl');if(labels[i])labels[i].classList.add('hl');
  nb[i].forEach(j=>{{circles[j].classList.add('hl');if(labels[j])labels[j].classList.add('hl');}});
  D.edges.forEach(([a,b],k)=>{{if(a===i||b===i)lines[k].classList.add('hl');}});
  const n=D.nodes[i];tip.innerHTML=n.kind==='signal'?`${{esc(n.label)}}<small>${{esc(n.meta)}}</small>`:
    `<b>${{esc(n.label)}}</b><small>${{nb[i].size}} connected signals</small>`;tip.style.display='block';move(ev);}}
function move(ev){{const r=wrap.getBoundingClientRect();tip.style.left=Math.min(ev.clientX-r.left+14,r.width-330)+'px';tip.style.top=(ev.clientY-r.top+14)+'px';}}
function blur(){{svg.classList.remove('dim');document.querySelectorAll('.hl').forEach(e=>e.classList.remove('hl'));tip.style.display='none';}}
function esc(s){{return String(s).replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);}}
</script></body></html>"""
