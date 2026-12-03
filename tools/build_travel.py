# -*- coding: utf-8 -*-
"""
旅ページ生成: travels/*.json → pages/travel.html（旅の一覧）＋ pages/trips/<ID>.html（各旅）
 - 地図：写真のGPSから足あと（Leafletは外部CDNを使わず、簡易SVG地図で描画）
 - ギャラリー：写真＋動画（A方式＝自サイトで <video> 再生）
使い方: python tools/build_travel.py
"""
import os, re, json, glob, html, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_shiori import section_html  # 旅のしおり欄（shiori/*.json）を一覧の下に残す

ROOT      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAVEL_JS = os.path.join(ROOT, "travels")
PAGES     = os.path.join(ROOT, "pages")
TRIPS     = os.path.join(PAGES, "trips")
os.makedirs(TRIPS, exist_ok=True)

def head(title, desc=""):
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)} | D-STORAGE</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
  <div class="wrap">"""

FOOT = """    <footer class="site-footer">
      <p>&copy; <span id="year">2026</span> D-STORAGE / d-storage.me</p>
    </footer>
  </div>
  <script src="/js/main.js"></script>
</body>
</html>
"""

def period(t):
    s, e = t.get("start", ""), t.get("end", "")
    if s and e and s != e: return f"{s} 〜 {e}"
    return s or e or ""

def cover_of(t):
    for m in t.get("media", []):
        if m["type"] == "image":
            return f"/images/travel/{t['id']}/{m['file']}"
    return "/images/tiles/photo-moc.jpg"

def map_svg(points):
    """GPS点から簡易地図（軌跡）をSVGで描く。外部地図に頼らず自己完結。"""
    if not points: return ""
    lats = [p["lat"] for p in points]; lons = [p["lon"] for p in points]
    la0, la1 = min(lats), max(lats); lo0, lo1 = min(lons), max(lons)
    pad = 0.0025
    la0 -= pad; la1 += pad; lo0 -= pad; lo1 += pad
    W, H = 900, 520
    def xy(p):
        x = (p["lon"] - lo0) / max(lo1 - lo0, 1e-9) * (W - 80) + 40
        y = H - ((p["lat"] - la0) / max(la1 - la0, 1e-9) * (H - 80) + 40)
        return x, y
    pts = [xy(p) for p in points]
    path = " ".join(("M" if i == 0 else "L") + f"{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#38bdf8" stroke="#fff" stroke-width="2.5"/>'
        for x, y in pts)
    start = f'<circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="10" fill="#1e63d0" stroke="#fff" stroke-width="3"/>'
    end   = f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="10" fill="#0b3d91" stroke="#fff" stroke-width="3"/>'
    grid = "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="rgba(255,255,255,.14)"/>' for y in range(0, H, 65)) + \
           "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="rgba(255,255,255,.14)"/>' for x in range(0, W, 65))
    return f"""      <div class="trip-map">
        <svg viewBox="0 0 {W} {H}" role="img" aria-label="旅の足あと（写真の位置情報から生成した軌跡）">
          <rect width="{W}" height="{H}" fill="rgba(11,61,145,.35)"/>
          {grid}
          <path d="{path}" fill="none" stroke="#7dd3fc" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" opacity=".95"/>
          {dots}{start}{end}
        </svg>
        <p class="map-note">写真の位置情報から描いた足あと（{len(points)}地点）。○=各地点／濃い丸=始点・終点</p>
      </div>"""

def render_trip(t):
    gal = []
    for m in t.get("media", []):
        src = f"/images/travel/{t['id']}/{m['file']}"
        if m["type"] == "video":
            gal.append(f'        <figure class="tmedia"><video src="{src}" controls preload="metadata" playsinline loop muted></video></figure>')
        else:
            gal.append(f'        <figure class="tmedia"><a href="{src}" target="_blank" rel="noopener"><img src="{src}" alt="{html.escape(t["title"])}の写真" loading="lazy"></a></figure>')
    meta = " ・ ".join([x for x in [period(t), t.get("area",""), t.get("theme",""), t.get("with",""), t.get("rating","")] if x])
    onsen = ""
    if t.get("onsen"):
        links = "".join(f'<li>{html.escape(o["title"])}</li>' for o in t["onsen"])
        onsen = f'      <section class="card"><h3>この旅で入った温泉</h3><ul>{links}</ul></section>'
    note = f'      <section class="card"><h3>旅のメモ</h3><p>{html.escape(t.get("note",""))}</p></section>' if t.get("note") else ""
    body = f"""{head(t['title'], t['title'] + ' の記録')}
    <header class="page-header">
      <a class="back-link" href="/pages/travel.html">← 旅の一覧にもどる</a>
      <h1 class="page-title">{html.escape(t['title'])}</h1>
      <p class="page-lead">{html.escape(meta)}</p>
    </header>
    <main>
{map_svg(t.get('points', []))}
      <div class="tgallery">
{os.linesep.join(gal) if gal else '        <p class="page-lead">写真・動画がまだありません。</p>'}
      </div>
{onsen}
{note}
    </main>
{FOOT}"""
    open(os.path.join(TRIPS, t["id"] + ".html"), "w", encoding="utf-8").write(body)

def render_list(trips):
    cards = []
    for t in trips:
        cards.append(f"""        <li class="ib-slot">
          <a class="tile" href="/pages/trips/{t['id']}.html">
            <img src="{cover_of(t)}" alt="{html.escape(t['title'])}">
          </a>
          <span class="tile-label">{html.escape(t['title'])}</span>
        </li>""")
    body = f"""{head('旅', '旅の記録。写真の位置情報から地図に足あとを描きます。')}
    <header class="page-header">
      <a class="back-link" href="/">← 母艦にもどる</a>
      <h1 class="page-title">旅</h1>
      <p class="page-lead">旅の足あと。カードを開くと、地図と写真・動画が並びます。</p>
    </header>
    <main>
      <ul class="tiles book-grid">
{os.linesep.join(cards) if cards else '        <li><p class="page-lead">公開中の旅はまだありません。</p></li>'}
      </ul>
{section_html()}
    </main>
{FOOT}"""
    open(os.path.join(PAGES, "travel.html"), "w", encoding="utf-8").write(body)

def main():
    trips = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(TRAVEL_JS, "*.json")))]
    trips.sort(key=lambda t: t.get("start", ""), reverse=True)
    for t in trips: render_trip(t)
    render_list(trips)
    print(f"生成: 旅{len(trips)}件 -> pages/travel.html, pages/trips/*.html")

if __name__ == "__main__":
    main()
