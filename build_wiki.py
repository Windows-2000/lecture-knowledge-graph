"""Day 5: build a searchable wiki and concept graph inside metamorph_bubblesonblue."""
import base64
import hashlib
import json
import shutil
from datetime import date
from html import escape
from pathlib import Path

DB = Path("data/knowledge_base.json")
OUT = Path("site/index.html")
TEMPLATE_DIR = Path("template")
VIS = "https://cdn.jsdelivr.net/npm/vis-network@9.1.9/standalone/umd/vis-network.min.js"
VIS_HASH = "sha384-yxKDWWf0wwdUj/gPeuL11czrnKFQROnLgY8ll7En9NYoXibgg3C6NK/UDHNtUgWJ"

year = date.today().year

WIKI_CSS = """
#wiki-wrap { padding: 20px 25px; color: #1c2333; font: 14px/1.6 Arial, Helvetica, sans-serif; }
#wiki-wrap input#search {
  width: 100%; box-sizing: border-box; padding: 10px 14px; font-size: 15px;
  border: 2px solid #0473b8; border-radius: 6px; margin-bottom: 14px;
}
#graph {
  height: 480px; background: #fff; border: 1px solid #b8d0e8;
  border-radius: 6px; margin: 12px 0;
}
#panel, .card {
  background: #f8fbff; border: 1px solid #c5dcf0;
  border-radius: 6px; padding: 14px 18px; margin: 14px 0; color: #1c2333;
}
.card h2 { color: #0473b8; margin: 0 0 6px 0; font-size: 18px; }
.card h3 { color: #035388; margin: 12px 0 4px 0; font-size: 15px; }
.card ul { margin: 6px 0 10px 20px; list-style: disc; }
.card li { margin-bottom: 4px; }
.card a, #panel a { color: #0473b8; text-decoration: underline; }
.chip {
  border: 1px solid #0473b8; background: #e6f3fc; color: #03436b;
  border-radius: 16px; padding: 4px 11px; margin: 3px; cursor: pointer; font-size: 12px;
}
.chip:hover { background: #0473b8; color: #fff; }
pre {
  background: #eef4fa; border: 1px solid #d0e2f2; padding: 10px;
  overflow-x: auto; border-radius: 4px; font-size: 13px;
}
details summary { cursor: pointer; font-weight: bold; color: #0473b8; margin-top: 8px; }
[hidden] { display: none !important; }
"""

JS = """
const data = JSON.parse(document.getElementById('data').textContent);
const panel = document.getElementById('panel');
const search = document.getElementById('search');
const graphEl = document.getElementById('graph');
const byId = new Map(data.nodes.map(n => [n.id, n]));

function add(tag, text) {
  const el = document.createElement(tag);
  el.textContent = text;
  panel.appendChild(el);
}
function show(id) {
  const n = byId.get(id);
  if (!n) return;
  panel.replaceChildren();
  add('h3', n.label);
  add('p', n.category + ': ' + n.definition);
  add('p', 'Lectures: ' + n.lectures.join('; '));
  data.edges.filter(e => e.from === id || e.to === id).forEach(e =>
    add('li', byId.get(e.from).label + ' ' + e.label + ' ' + byId.get(e.to).label));
}

document.querySelectorAll('.chip').forEach(b =>
  b.addEventListener('click', () => show(Number(b.dataset.id))));

let nodes = null;
let svgFilter = null;

if (window.vis) {
  nodes = new vis.DataSet(data.nodes.map(n => ({id: n.id, label: n.label, group: n.category})));
  const net = new vis.Network(graphEl,
    {nodes, edges: new vis.DataSet(data.edges)},
    {nodes: {shape: 'dot', size: 14}, edges: {arrows: 'to', font: {size: 10}},
     physics: {stabilization: {iterations: 200}}});
  net.on('click', p => p.nodes.length && show(p.nodes[0]));
} else {
  const W = 880, H = 480;
  const palette = ['#0473b8', '#0d9488', '#d97706', '#7c3aed', '#dc2626', '#2563eb'];
  const cats = [...new Set(data.nodes.map(n => n.category))];
  const catColor = c => palette[cats.indexOf(c) % palette.length];
  const pos = new Map();
  const N = data.nodes.length || 1;
  data.nodes.forEach((n, i) => {
    const angle = (2 * Math.PI * i) / N;
    const r = Math.min(W, H) * 0.38;
    pos.set(n.id, { x: W / 2 + r * Math.cos(angle), y: H / 2 + r * Math.sin(angle) });
  });
  for (let step = 0; step < 80; step++) {
    for (let i = 0; i < data.nodes.length; i++) {
      for (let j = i + 1; j < data.nodes.length; j++) {
        const a = pos.get(data.nodes[i].id), b = pos.get(data.nodes[j].id);
        let dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1;
        if (d < 95) {
          const f = (95 - d) * 0.04;
          a.x -= (dx / d) * f; a.y -= (dy / d) * f;
          b.x += (dx / d) * f; b.y += (dy / d) * f;
        }
      }
    }
    data.edges.forEach(e => {
      const a = pos.get(e.from), b = pos.get(e.to);
      if (!a || !b) return;
      let dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1;
      const f = (d - 130) * 0.01;
      a.x += (dx / d) * f; a.y += (dy / d) * f;
      b.x -= (dx / d) * f; b.y -= (dy / d) * f;
    });
    pos.forEach(p => {
      p.x = Math.max(55, Math.min(W - 55, p.x));
      p.y = Math.max(30, Math.min(H - 30, p.y));
    });
  }
  const NS = 'http://w3.org';
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.style.width = '100%';
  svg.style.height = '100%';
  const edgeEls = data.edges.map(e => {
    const a = pos.get(e.from), b = pos.get(e.to);
    const line = document.createElementNS(NS, 'line');
    line.setAttribute('x1', a.x); line.setAttribute('y1', a.y);
    line.setAttribute('x2', b.x); line.setAttribute('y2', b.y);
    line.setAttribute('stroke', '#b8d0e8'); line.setAttribute('stroke-width', '1.3');
    svg.appendChild(line);
    return { e, line };
  });
  const nodeEls = data.nodes.map(n => {
    const p = pos.get(n.id);
    const g = document.createElementNS(NS, 'g');
    g.style.cursor = 'pointer';
    const c = document.createElementNS(NS, 'circle');
    c.setAttribute('cx', p.x); c.setAttribute('cy', p.y); c.setAttribute('r', '9');
    c.setAttribute('fill', catColor(n.category));
    c.setAttribute('stroke', '#fff'); c.setAttribute('stroke-width', '2');
    const t = document.createElementNS(NS, 'text');
    t.setAttribute('x', p.x); t.setAttribute('y', p.y - 12);
    t.setAttribute('text-anchor', 'middle');
    t.setAttribute('font-size', '11');
    t.setAttribute('fill', '#1c2333');
    t.textContent = n.label;
    g.appendChild(c); g.appendChild(t);
    g.addEventListener('click', () => show(n.id));
    svg.appendChild(g);
    return { n, g };
  });
  graphEl.replaceChildren(svg);
  svgFilter = q => {
    const visible = new Set();
    nodeEls.forEach(({ n, g }) => {
      const match = (n.label + ' ' + n.definition).toLowerCase().includes(q);
      g.style.display = match ? '' : 'none';
      if (match) visible.add(n.id);
    });
    edgeEls.forEach(({ e, line }) => {
      line.style.display = (visible.has(e.from) && visible.has(e.to)) ? '' : 'none';
    });
  };
}

search.addEventListener('input', () => {
  const q = search.value.trim().toLowerCase();
  document.querySelectorAll('.card, .chip').forEach(el =>
    el.hidden = !el.textContent.toLowerCase().includes(q));
  if (nodes) nodes.update(data.nodes.map(n => ({id: n.id,
    hidden: !(n.label + ' ' + n.definition).toLowerCase().includes(q)})));
  if (svgFilter) svgFilter(q);
});
"""


def build_graph(lectures):
    """Merge concepts with the same name across lectures."""
    nodes, edges = {}, {}
    for lecture in lectures:
        for node in lecture["nodes"]:
            key = node["name"].strip().lower()
            entry = nodes.setdefault(key, {
                "id": len(nodes), "label": node["name"], "category": node["category"],
                "definition": node["definition"], "lectures": []})
            if lecture["title"] not in entry["lectures"]:
                entry["lectures"].append(lecture["title"])
    for lecture in lectures:
        for edge in lecture["edges"]:
            a = nodes.get(edge["source"].strip().lower())
            b = nodes.get(edge["target"].strip().lower())
            if a and b:
                edges[(a["id"], b["id"], edge["relation"])] = {
                    "from": a["id"], "to": b["id"], "label": edge["relation"]}
    return {"nodes": list(nodes.values()), "edges": list(edges.values())}


def stamp(video_id, seconds):
    seconds = int(seconds)
    label = f"{seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"
    url = f"https://www.youtube.com/watch?v={video_id}&t={seconds}s"
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{label}</a>'


def card(lecture, idx):
    vid = lecture["video_id"]
    html = [f"<article class='card' id='lec-{idx}'><h2>{escape(lecture['title'])}</h2>",
            f"<p><i>{escape(lecture['channel'])}</i> &middot; {stamp(vid, 0)} (watch)</p>",
            f"<p>{escape(lecture['summary'])}</p><details open><summary>Study notes</summary>"]
    for note in lecture["notes"]:
        points = "".join(f"<li>{escape(p)}</li>" for p in note["points"])
        html.append(f"<h3>{stamp(vid, note['seconds'])} {escape(note['heading'])}</h3><ul>{points}</ul>")
    for s in lecture["snippets"]:
        html.append(f"<p>{stamp(vid, s['seconds'])} {escape(s['explanation'])}</p>"
                    f"<pre><code>{escape(s['code'])}</code></pre>")
    return "".join(html) + "</details></article>"


def copy_template_assets(out_dir):
    """Copy styles.css and images/ from template/ into site/."""
    css_src = TEMPLATE_DIR / "styles.css"
    img_src = TEMPLATE_DIR / "images"
    if css_src.exists():
        shutil.copy2(css_src, out_dir / "styles.css")
    if img_src.exists():
        shutil.copytree(img_src, out_dir / "images", dirs_exist_ok=True)


def build(db):
    lectures = db["lectures"]
    graph = build_graph(lectures)
    data = json.dumps(graph).replace("<", "\\u003c")
    js_hash = base64.b64encode(hashlib.sha256(JS.encode()).digest()).decode()
    csp = (
        "default-src 'none'; "
        "script-src 'self' https://cdn.jsdelivr.net "
        f"'sha256-{js_hash}'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; base-uri 'none'; form-action 'none'"
    )

    chips = "".join(
        f"<button class='chip' data-id='{node['id']}'>{escape(node['label'])}</button>"
        for node in graph["nodes"]
    )
    lecture_links = "".join(
        f"<li><a href='#lec-{i}'>{escape(lecture['title'])}</a></li>"
        for i, lecture in enumerate(lectures)
    )
    cards_html = "".join(card(lecture, i) for i, lecture in enumerate(lectures))
    stats = (
        f"{len(lectures)} lectures &middot; "
        f"{len(graph['nodes'])} concepts &middot; "
        f"{len(graph['edges'])} links"
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="{escape(csp)}">
  <title>Lecture Knowledge Graph</title>
  <link rel="stylesheet" href="styles.css">
  <style>{WIKI_CSS}</style>
</head>
<body>
  <div id="main">
    <div id="header">
      <div id="logo">
        <h1><a href="#top">Lecture Knowledge Graph</a></h1>
        <h2><a href="#lectures">{stats}</a></h2>
      </div>
      <div id="buttons">
        <a href="#top" class="but1">Home</a>
        <a href="#graph-sec" class="but2">Graph</a>
        <a href="#concepts-sec" class="but3">Concepts</a>
        <a href="#lectures-sec" class="but4">Lectures</a>
        <a href="#footer" class="but5">About</a>
      </div>
    </div>

    <div id="box_all">
      <div class="box_munth">
        <div class="munth">
          <h1>Lectures</h1>
          <ul>{lecture_links}</ul>
        </div>
      </div>
      <div style="clear: both;"></div>
    </div>

    <div id="tb">
      <div id="wiki-wrap">
        <input id="search" type="search" placeholder="Search notes, code snippets, and concepts...">

        <div id="graph-sec">
          <div id="graph"></div>
          <div id="panel">Click a node in the graph or a concept chip below to inspect connections.</div>
        </div>

        <div id="concepts-sec" style="margin:14px 0">{chips}</div>
        <div id="lectures-sec">{cards_html}</div>
      </div>
    </div>

    <div id="footer">
      <p>AI-written study notes - verify against the original lecture videos.</p>
      <p>Template by The Metamorphosis Design, &copy; April 2010</p>
      <p>&copy; {year} All rights reserved.</p>

    </div>
  </div>

  <script type="application/json" id="data">{data}</script>
  <script src="{VIS}" integrity="{VIS_HASH}" crossorigin="anonymous"></script>
  <script>{JS}</script>
</body>
</html>"""


if __name__ == "__main__":
    database = json.loads(DB.read_text(encoding="utf-8"))
    OUT.parent.mkdir(exist_ok=True)
    copy_template_assets(OUT.parent)
    broken_vis = OUT.parent / "vis-network.min.js"
    if broken_vis.exists():
        broken_vis.unlink()
    OUT.write_text(build(database), encoding="utf-8", newline="\n")
    print(f"Built {OUT} with {len(database['lectures'])} lectures.")
