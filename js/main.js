/* =========================================================
   d-storage.me  —  main.js
   最小限の動き（プレーンJS、ライブラリなし）
   ========================================================= */

// フッターの年号を自動更新
document.querySelectorAll('#year').forEach(function (el) {
  el.textContent = new Date().getFullYear();
});

// タイルのホバー演出（軽いズーム）は CSS 側で実装。JSでの装飾は不要。


/* =========================================================
   相棒の白いモフモフ犬（動き・表情は /js/buddy-dog.js）
   ========================================================= */
(function () {
  var s = document.createElement('script');
  s.src = '/js/buddy-dog.js';
  s.defer = true;
  document.body.appendChild(s);
})();

/* =========================================================
   アイテムボックス：スロットにホバー/フォーカスで左の詳細を更新
   （クリックは通常どおりリンク遷移）
   ========================================================= */
(function () {
  var box = document.querySelector('.item-box');
  if (!box) return;
  var img  = document.getElementById('ibImg');
  var name = document.getElementById('ibName');
  var desc = document.getElementById('ibDesc');
  var go   = document.getElementById('ibGo');
  var slots = Array.prototype.slice.call(box.querySelectorAll('.ib-slot'));

  function select(li) {
    var a  = li.querySelector('a.tile');
    var im = li.querySelector('img');
    var lb = li.querySelector('.tile-label');
    if (im && img)  img.src = im.getAttribute('src');
    if (lb && name) name.textContent = lb.textContent;
    if (desc) desc.textContent = li.getAttribute('data-desc') || '';
    if (a && go) go.setAttribute('href', a.getAttribute('href'));
    slots.forEach(function (s) { s.classList.remove('is-sel'); });
    li.classList.add('is-sel');
  }

  var locked = null;
  function lock(li) {
    locked = li;
    select(li);
    slots.forEach(function (s) { s.classList.remove('is-locked'); });
    li.classList.add('is-locked');
  }
  slots.forEach(function (li) {
    var a = li.querySelector('a.tile');
    // ホバー中：未ロックなら、当たっているカードを下見表示
    li.addEventListener('pointerenter', function () { if (!locked) select(li); });
    if (a) {
      a.addEventListener('focus', function () { if (!locked) select(li); });
      a.addEventListener('click', function (e) {
        if (locked === li) return;   // 2回目：ロック中のカード → そのまま遷移
        e.preventDefault();          // 1回目：ロックして詳細を固定（遷移しない）
        lock(li);
      });
    }
  });
  if (slots[0]) select(slots[0]);    // 初期表示（未ロック：ホバーで変わる）
})();
