# d-storage.me — だいすけの個人サイト

名刺代わりの個人サイト。1枚のトップページ(母艦)から、体験・学習・好きなもの・信じるもの・GitHub・連絡先・AI向け入口(llms.txt)へ辿れる構成。

- コンセプト: 白基調 × 優雅な青 × 透明感（グラスモーフィズム）
- 参考: Brittany Chiang（1ページ母艦）× TAMURA Ikuho（サイズ固定の画像タイル）
- 技術: プレーン HTML / CSS / JavaScript（静的サイト）

## ドメイン情報
- ドメイン: **d-storage.me**
- 取得先: **Cloudflare Registrar**
- 取得日: **2026-08-05**（初めて取得したドメイン）
- 自動更新: Cloudflareダッシュボードで ON 推奨
- 管理画面: Cloudflare にログイン →「Domain Registration」から `d-storage.me`
  （※アカウントIDを含むダッシュボードURLは、公開リポジトリに載せないためここには記載しない）
- 次にやること: Cloudflare DNS に GitHub Pages 用レコード（A/AAAA + www の CNAME）を設定して接続

## フォルダ構成
```
d-storage/
├── index.html          母艦（7タイル）
├── llms.txt            AI向け自己紹介
├── robots.txt          クローラ向け案内
├── sitemap.xml         サイトマップ
├── CNAME               独自ドメイン(d-storage.me)設定
├── css/style.css       共通スタイル（テーマ変数あり）
├── js/main.js          最小限の動き
├── images/tiles/       タイル画像（SVGプレースホルダ）
├── assets/             favicon / OGP
└── pages/              下層ページ（体験/学習/好きなもの/信じるもの/連絡先）
```

## ローカルでの確認方法
このフォルダを web ルートとして静的サーバで開く（例）:
```bash
python -m http.server 8000
```
→ ブラウザで http://localhost:8000/ を開く。

## タイルを増やすには
`index.html` の `<ul class="tiles">` 内の `<li>...</li>` を複製し、
`images/tiles/` に画像を追加、`pages/` に遷移先ページを足すだけ。

## 旅のしおりを追加・更新するには
しおりは「旅」ページ（`/pages/travel.html`）の下の「旅のしおり」欄から開けます。

1. `shiori/` に JSON を1つ置く（`shiori/2026-12-atami.json` をコピーして書き換えるのが早い）
   - `id` がページ名になる（例: `2026-12-atami` → `/pages/shiori/2026-12-atami.html`）
   - 日程は `days[].items[]`（`time` / `title` / `place` / `url` か `map`（地図の検索語）/ `note` / `move`）
   - 食べ歩きなどは `lists[].groups[].items[]`。`"craft": true` で 💀（クラフトビールあり）が付く
   - `checklist`（確認・予約、チェックは閲覧した端末に保存）、`cautions`（注意）
2. `python tools/build_shiori.py` を実行 → `pages/shiori/<id>.html` と旅ページの一覧欄が更新される
3. コミットして push（GitHub Pages に反映）

※ 旅ページは `tools/build_travel.py` でも生成されるが、しおり欄（`SHIORI_START`〜`SHIORI_END`）も一緒に出力するので消えない。

## 今後の予定
- [x] ローカル(C:\dev\d-storage)へ移設し Git 管理（初回コミット済み）
- [x] 独自ドメイン d-storage.me を取得（Cloudflare / 2026-08-05）
- [ ] GitHub リポジトリ作成 → GitHub Pages で公開
- [ ] d-storage.me を接続（Cloudflare DNS 設定 + Pages のカスタムドメイン）
- [ ] プレースホルダを実コンテンツ・実写真へ差し替え
- [ ] GitHub API で活動を1タイルに表示（任意）

