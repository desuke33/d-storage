# -*- coding: utf-8 -*-
"""
旅のしおり生成: shiori/*.json → pages/shiori/<ID>.html（各しおり）
                 ＋ pages/travel.html の「旅のしおり」欄（SHIORI_START〜SHIORI_END の間）
使い方: python tools/build_shiori.py
しおりを増やす: shiori/ に JSON を1つ足して、このスクリプトを実行するだけ。
（build_travel.py も同じ欄を出力するので、どちらを先に実行しても消えない）
"""
import os, re, json, glob, html
from urllib.parse import quote

ROOT   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC    = os.path.join(ROOT, "shiori")
PAGES  = os.path.join(ROOT, "pages")
OUT    = os.path.join(PAGES, "shiori")
TRAVEL = os.path.join(PAGES, "travel.html")
MARK_S, MARK_E = "<!-- SHIORI_START -->", "<!-- SHIORI_END -->"

def e(s):
    """HTMLエスケープ。文中の改行(\n)はスマホ向けの改行<br>にする"""
    return html.escape(str(s or "")).replace("\n", "<br>")
WD = "月火水木金土日"


def load_all():
    items = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(SRC, "*.json")))]
    items.sort(key=lambda t: t.get("start", ""), reverse=True)
    return items


def period(t):
    def fmt(d):
        try:
            y, m, dd = map(int, d.split("-"))
            import datetime
            w = WD[datetime.date(y, m, dd).weekday()]
            return f"{y}/{m}/{dd}({w})"
        except Exception:
            return d
    s, en = t.get("start", ""), t.get("end", "")
    if s and en and s != en:
        return f"{fmt(s)} 〜 {fmt(en)}"  # 一覧カード用（ページ見出しは下で改行）
    return fmt(s or en)


def link_of(x):
    if x.get("url"):
        return x["url"]
    if x.get("map"):
        return "https://www.google.com/maps/search/?api=1&query=" + quote(x["map"])
    return ""


def a(text, href):
    if not href:
        return e(text)
    if href.startswith("#"):
        return f'<a href="{e(href)}">{e(text)}</a>'
    return f'<a href="{e(href)}" target="_blank" rel="noopener">{e(text)}</a>'


# ---------- 一覧欄（旅ページに差し込む） ----------
def section_html(items=None):
    items = load_all() if items is None else items
    if not items:
        cards = '        <li><p class="page-lead">しおりはまだありません。</p></li>'
    else:
        cards = "\n".join(f"""        <li class="ib-slot">
          <a class="tile" href="/pages/shiori/{e(t['id'])}.html">
            <img src="{e(t.get('cover') or '/images/tiles/photo-moc.jpg')}" alt="{e(t['title'])}のしおり">
          </a>
          <span class="tile-label">{e(t['title'])}<br><small>{e(period(t))}</small></span>
        </li>""" for t in items)
    return f"""      {MARK_S}
      <section class="shiori-list">
        <h2 class="shiori-list-title">旅のしおり</h2>
        <p class="page-lead">これから行く旅の予定表。日程・お店・持ち物をまとめています。</p>
        <ul class="tiles book-grid">
{cards}
        </ul>
      </section>
      {MARK_E}"""


# ---------- 各しおりページ ----------
def render(t):
    days_nav = "".join(f'<a href="#day{i+1}">{e(d["label"])}</a>' for i, d in enumerate(t.get("days", [])))
    for L in t.get("lists", []):
        days_nav += f'<a href="#{e(L.get("id") or "lists")}">{e(L.get("nav") or L["title"].split()[-1].split("(")[0])}</a>'
    if t.get("checklist"):
        days_nav += '<a href="#check">確認・予約</a>'

    info = []
    if t.get("meet"):    info.append(("集合", e(t["meet"])))
    if t.get("goodbye"): info.append(("解散", e(t["goodbye"])))
    if t.get("stay"):
        s = t["stay"]
        info.append(("宿", a(s.get("name", ""), link_of({"map": s.get("address")})) +
                     (f'<br><small>{e(s.get("address"))}・{e(s.get("nights"))}</small>' if s.get("address") else "")))
    if t.get("car"):     info.append(("車", e(t["car"])))
    if t.get("members"):
        info.append((f"メンバー({len(t['members'])}人)",
                     "".join(f'<span class="badge">{e(m)}</span>' for m in t["members"])))
    info_html = "\n".join(f"          <dt>{k}</dt><dd>{v}</dd>" for k, v in info)

    days = []
    for i, d in enumerate(t.get("days", [])):
        rows = []
        for it in d.get("items", []):
            title = e(it.get("title"))
            place = it.get("place")
            href = link_of(it)
            if place:
                title += f'<span class="sh-place">{a(place, href)}</span>'
            elif href:
                title = a(it.get("title"), href)
            note = f'<p class="sh-note">{e(it["note"])}</p>' if it.get("note") else ""
            cls = "sh-item is-strong" if it.get("strong") else "sh-item"
            rows.append(f"""          <li class="{cls}">
            <span class="sh-time">{e(it.get('time'))}</span>
            <div class="sh-what"><span class="sh-icon">{e(it.get('icon', '・'))}</span><div>{title}{note}</div></div>
          </li>""")
            if it.get("move"):
                rows.append(f'          <li class="sh-move">{e(it["move"])}</li>')
        days.append(f"""      <section class="card sh-day" id="day{i+1}">
        <h2>{e(d['label'])} <small>{e(d.get('title'))}</small></h2>
        <ol class="sh-timeline">
{chr(10).join(rows)}
        </ol>
      </section>""")

    lists = []
    for L in t.get("lists", []):
        groups = []
        for g in L.get("groups", []):
            lis = "".join(f"""
            <li><span class="sh-shop">{'💀 ' if x.get('craft') else ''}{a(x['name'], link_of(x))}</span>
              <span class="sh-desc">{e(x.get('desc'))}</span><span class="sh-hours">{e(x.get('hours'))}</span></li>"""
                          for x in g.get("items", []))
            groups.append(f'          <h3>{e(g["title"])}</h3>\n          <ul class="sh-shops">{lis}\n          </ul>')
        lists.append(f"""      <section class="card" id="{e(L.get('id') or 'lists')}">
        <h2>{e(L['title'])}</h2>
        <p class="sh-lead">{e(L.get('lead'))}</p>
{chr(10).join(groups)}
      </section>""")

    check = ""
    if t.get("checklist"):
        lis = "".join(f'\n          <li><label><input type="checkbox" data-k="{i}"> {e(c)}</label></li>'
                      for i, c in enumerate(t["checklist"]))
        check = f"""      <section class="card" id="check">
        <h2>確認・予約</h2>
        <p class="sh-lead">チェックはこの端末のブラウザにだけ保存されます。</p>
        <ul class="sh-check" data-id="{e(t['id'])}">{lis}
        </ul>
      </section>"""
    caution = ""
    if t.get("cautions"):
        caution = '      <section class="card"><h2>⚠️ 注意</h2><ul>' + \
                  "".join(f"<li>{e(c)}</li>" for c in t["cautions"]) + "</ul></section>"

    body = f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(t['title'])} 旅のしおり | D-STORAGE</title>
  <meta name="description" content="{e(t.get('lead'))}">
  <meta property="og:title" content="{e(t['title'])} 旅のしおり">
  <meta property="og:description" content="{e(period(t))} {e(t.get('area'))}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="https://d-storage.me/pages/shiori/{e(t['id'])}.html">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
  <div class="wrap sh-page">
    <header class="page-header">
      <a class="back-link" href="/pages/travel.html">← 旅にもどる</a>
      <h1 class="page-title">{e(t['title'])}</h1>
      <p class="page-lead sh-period">{e(period(t))}<br>{e(t.get('area'))}</p>
      <p class="page-lead sh-headlead">{e(t.get('lead'))}</p>
    </header>
    <nav class="sh-nav">{days_nav}</nav>
    <main>
      <section class="card">
        <dl class="sh-info">
{info_html}
        </dl>
      </section>
{chr(10).join(days)}
{chr(10).join(lists)}
{check}
{caution}
      <p class="sh-updated">最終更新: {e(t.get('updated'))}・移動時間は目安です</p>
    </main>
    <footer class="site-footer">
      <p>&copy; <span id="year">2026</span> D-STORAGE / d-storage.me</p>
    </footer>
  </div>
  <script src="/js/main.js"></script>
  <script src="/js/shiori.js"></script>
</body>
</html>
"""
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, t["id"] + ".html"), "w", encoding="utf-8").write(body)


def inject_into_travel(items):
    if not os.path.exists(TRAVEL):
        return
    s = open(TRAVEL, encoding="utf-8").read()
    sec = section_html(items)
    if MARK_S in s and MARK_E in s:
        s = re.sub(r"[ \t]*" + re.escape(MARK_S) + r".*?" + re.escape(MARK_E), lambda m: sec, s, flags=re.S)
    else:
        s = s.replace("    </main>", sec + "\n    </main>", 1)
    open(TRAVEL, "w", encoding="utf-8").write(s)


def main():
    items = load_all()
    for t in items:
        render(t)
    inject_into_travel(items)
    print(f"生成: しおり{len(items)}件 -> pages/shiori/*.html, pages/travel.html")


if __name__ == "__main__":
    main()
