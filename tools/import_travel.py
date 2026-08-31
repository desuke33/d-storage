# -*- coding: utf-8 -*-
"""
旅の記録 取込: Notion「旅の記録」DB →
  - travels/<ID>.json      旅のメタ＋メディア一覧＋GPS座標
  - images/travel/<ID>/    写真・動画（写真はEXIFのGPSを読んだ後、公開用に位置情報を除去）
「公開」チェックONの旅だけを対象にする。
写真列に動画（mp4/mov/webm）が入っていれば動画として取り込む（A方式：自サイトで再生）。
使い方: python tools/import_travel.py  →  python tools/build_travel.py
"""
import os, re, json, urllib.request, urllib.parse

ROOT      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAVEL_JS = os.path.join(ROOT, "travels")
MEDIA_DIR = os.path.join(ROOT, "images", "travel")
os.makedirs(TRAVEL_JS, exist_ok=True); os.makedirs(MEDIA_DIR, exist_ok=True)

VIDEO_EXT = (".mp4", ".mov", ".m4v", ".webm")
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".heic", ".webp")

def load_env():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
load_env()
TOKEN = os.environ.get("NOTION_TOKEN", "")
DB    = os.environ.get("NOTION_TRAVEL_DB", "")
NH = {"Authorization": "Bearer " + TOKEN, "Notion-Version": "2022-06-28"}

def http_json(url, body=None, method="GET"):
    d = json.dumps(body).encode() if body is not None else None
    h = dict(NH)
    if body is not None: h["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(url, data=d, headers=h, method=method), timeout=60) as r:
        return json.load(r)

def download(url, dst):
    req = urllib.request.Request(url, headers={"User-Agent": "d-storage-bot"})
    with urllib.request.urlopen(req, timeout=120) as r:
        open(dst, "wb").write(r.read())

def prop(props, *names):
    low = {k.lower(): v for k, v in props.items()}
    for n in names:
        if n.lower() in low: return low[n.lower()]
    return None

def read_text(p):
    if not p: return ""
    t = p.get("type")
    if t == "title":     return "".join(x.get("plain_text","") for x in p["title"])
    if t == "rich_text": return "".join(x.get("plain_text","") for x in p["rich_text"])
    if t == "select":    return (p.get("select") or {}).get("name","")
    if t == "date":      return (p.get("date") or {}).get("start","")
    if t == "multi_select": return ", ".join(x["name"] for x in p.get("multi_select", []))
    if t == "checkbox":  return bool(p.get("checkbox"))
    if t == "number":    return str(p.get("number") or "")
    return ""

# ---- EXIF から GPS と撮影時刻を取り出す ----
def exif_gps(path):
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS, GPSTAGS
        im = Image.open(path)
        ex = im.getexif()
        if not ex: return None, None
        gps_ifd = ex.get_ifd(0x8825)
        when = None
        for tid, val in ex.items():
            if TAGS.get(tid) == "DateTimeOriginal": when = str(val)
        if not gps_ifd: return None, when
        g = {GPSTAGS.get(k, k): v for k, v in gps_ifd.items()}
        def dms(v, ref):
            d = float(v[0]); m = float(v[1]); s = float(v[2])
            x = d + m/60 + s/3600
            if ref in ("S", "W"): x = -x
            return round(x, 6)
        if "GPSLatitude" in g and "GPSLongitude" in g:
            lat = dms(g["GPSLatitude"], g.get("GPSLatitudeRef", "N"))
            lon = dms(g["GPSLongitude"], g.get("GPSLongitudeRef", "E"))
            return (lat, lon), when
        return None, when
    except Exception:
        return None, None

def strip_exif_and_optimize(path):
    """公開用に位置情報を除去し、Web用に縮小。"""
    try:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        w, h = im.size
        if max(w, h) > 1600:
            s = 1600 / max(w, h); im = im.resize((int(w*s), int(h*s)), Image.LANCZOS)
        clean = Image.new("RGB", im.size); clean.putdata(list(im.getdata()))   # EXIFなしで保存
        clean.save(path, "JPEG", quality=82, optimize=True, progressive=True)
    except Exception as e:
        print("   ! 画像最適化失敗:", e)

def query_db():
    out, cursor = [], None
    while True:
        body = {"page_size": 100}
        if cursor: body["start_cursor"] = cursor
        j = http_json(f"https://api.notion.com/v1/databases/{DB}/query", body, "POST")
        out += j.get("results", [])
        if j.get("has_more"): cursor = j.get("next_cursor")
        else: break
    return out

def rel_titles(props, name):
    """リレーション先のタイトルを取得（例: 紐づく温泉名）"""
    p = prop(props, name)
    out = []
    if p and p.get("type") == "relation":
        for r in p.get("relation", []):
            try:
                pg = http_json(f"https://api.notion.com/v1/pages/{r['id']}")
                for k, v in pg.get("properties", {}).items():
                    if v.get("type") == "title":
                        out.append({"id": r["id"].replace("-", ""),
                                    "title": "".join(x.get("plain_text","") for x in v["title"])})
                        break
            except Exception: pass
    return out

def main():
    if not TOKEN or not DB:
        print("!! tools/.env に NOTION_TOKEN / NOTION_TRAVEL_DB が必要です。"); return
    rows = query_db()
    n_trip = n_img = n_vid = 0
    for pg in rows:
        props = pg.get("properties", {})
        title = read_text(prop(props, "名前", "Title", "Name"))
        if not title: continue
        published = read_text(prop(props, "公開", "Public"))
        if not published:
            print(f"  - {title}（非公開のためスキップ）"); continue

        tid = pg["id"].replace("-", "")
        mdir = os.path.join(MEDIA_DIR, tid); os.makedirs(mdir, exist_ok=True)

        media, points = [], []
        fp = prop(props, "写真", "Photos", "Media")
        files = fp.get("files", []) if fp and fp.get("type") == "files" else []
        for i, f in enumerate(files[:10], 1):     # 上限10件
            ft = f.get("type"); url = f.get(ft, {}).get("url") if ft in ("file", "external") else None
            if not url: continue
            name = (f.get("name") or "").lower()
            path_l = urllib.parse.urlparse(url).path.lower()
            is_vid = name.endswith(VIDEO_EXT) or path_l.endswith(VIDEO_EXT)
            ext = os.path.splitext(path_l)[1] or (".mp4" if is_vid else ".jpg")
            fn = f"{i:02d}{ext}"
            dst = os.path.join(mdir, fn)
            try:
                download(url, dst)
            except Exception as e:
                print("   ! DL失敗:", e); continue
            if is_vid:
                media.append({"type": "video", "file": fn}); n_vid += 1
            else:
                gps, when = exif_gps(dst)
                if gps: points.append({"lat": gps[0], "lon": gps[1], "file": fn, "time": when})
                strip_exif_and_optimize(dst)         # 公開用にGPS除去＋軽量化
                media.append({"type": "image", "file": fn, "gps": bool(gps)})
                n_img += 1

        data = {
            "id": tid, "title": title,
            "start": read_text(prop(props, "開始日", "Start")),
            "end":   read_text(prop(props, "終了日", "End")),
            "area":  read_text(prop(props, "エリア")),
            "country": read_text(prop(props, "国")),
            "with":  read_text(prop(props, "同行者")),
            "transport": read_text(prop(props, "移動手段")),
            "stay":  read_text(prop(props, "宿泊")),
            "theme": read_text(prop(props, "テーマ")),
            "rating": read_text(prop(props, "評価")),
            "note":  read_text(prop(props, "感想")),
            "onsen": rel_titles(props, "温泉"),
            "media": media, "points": points,
        }
        json.dump(data, open(os.path.join(TRAVEL_JS, tid + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        n_trip += 1
        print(f"  ・{title}  写真{sum(1 for m in media if m['type']=='image')}・動画{sum(1 for m in media if m['type']=='video')}  GPS点{len(points)}  温泉{len(data['onsen'])}件")

    print(f"\n取込: 旅{n_trip}件 / 画像{n_img} / 動画{n_vid}")
    print("次: python tools/build_travel.py")

if __name__ == "__main__":
    main()
