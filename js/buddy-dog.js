/* =========================================================
   相棒の白いモフモフ犬
   - 画面の下を自由にお散歩（カーソルには付いてこない）
   - 歩く / 走る / くんくん / おすわり / おひるね を気まぐれに切り替え
   - 表情は3パターン：ふつう・にっこり・おねむ
   - タップ（クリック）すると、ぴょんと跳ねてにっこり
   ========================================================= */
(function () {
  if (document.getElementById('buddy-dog')) return;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var C = '#ffffff', L = '#e3dccf', CREAM = '#f6efe3', INK = '#3a2a15';
  var svg =
    '<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">' +
      '<ellipse class="dog-shadow" cx="60" cy="112" rx="34" ry="4" fill="rgba(0,0,0,.25)"/>' +
      '<g class="dog-all">' +
        // しっぽ（くるんと巻いたモフモフ）
        '<g class="dog-tail">' +
          '<path d="M30 70 C14 66 12 46 24 40 C30 37 36 42 32 48 C28 54 30 60 38 64 Z" fill="' + C + '" stroke="' + L + '" stroke-width="2" stroke-linejoin="round"/>' +
        '</g>' +
        // うしろ足（奥）
        '<g class="dog-leg leg-bl"><rect x="36" y="86" width="11" height="22" rx="5.5" fill="' + CREAM + '" stroke="' + L + '" stroke-width="2"/></g>' +
        '<g class="dog-leg leg-fl"><rect x="70" y="86" width="11" height="22" rx="5.5" fill="' + CREAM + '" stroke="' + L + '" stroke-width="2"/></g>' +
        // からだ
        '<g class="dog-body">' +
          '<ellipse cx="58" cy="76" rx="32" ry="21" fill="' + C + '" stroke="' + L + '" stroke-width="2"/>' +
          '<circle cx="38" cy="70" r="11" fill="' + C + '"/><circle cx="54" cy="62" r="12" fill="' + C + '"/><circle cx="70" cy="64" r="11" fill="' + C + '"/>' +
          '<ellipse cx="60" cy="86" rx="20" ry="7" fill="' + CREAM + '" opacity=".8"/>' +
        '</g>' +
        // 手前の足
        '<g class="dog-leg leg-br"><rect x="44" y="88" width="11" height="21" rx="5.5" fill="' + C + '" stroke="' + L + '" stroke-width="2"/></g>' +
        '<g class="dog-leg leg-fr"><rect x="77" y="88" width="11" height="21" rx="5.5" fill="' + C + '" stroke="' + L + '" stroke-width="2"/></g>' +
        // あたま
        '<g class="dog-head">' +
          // 耳
          '<path class="ear ear-b" d="M78 40 L74 20 L91 34 Z" fill="' + C + '" stroke="' + L + '" stroke-width="2" stroke-linejoin="round"/>' +
          '<path class="ear ear-f" d="M98 37 L108 20 L106 41 Z" fill="' + C + '" stroke="' + L + '" stroke-width="2" stroke-linejoin="round"/>' +
          '<path d="M78 36 L76 25 L86 33 Z" fill="#f7c6cf"/>' +
          '<path d="M101 36 L106 26 L105 38 Z" fill="#f7c6cf"/>' +
          // 顔のモフ
          '<circle cx="90" cy="54" r="21" fill="' + C + '" stroke="' + L + '" stroke-width="2"/>' +
          '<circle cx="76" cy="60" r="8" fill="' + C + '"/><circle cx="84" cy="70" r="8" fill="' + C + '"/>' +
          // マズル
          '<ellipse cx="99" cy="62" rx="11" ry="8" fill="' + CREAM + '"/>' +
          '<ellipse cx="103" cy="58" rx="3.6" ry="2.8" fill="' + INK + '"/>' +
          '<circle cx="102" cy="57" r="1" fill="#fff"/>' +
          // ほっぺ
          '<ellipse class="cheek" cx="84" cy="62" rx="4.5" ry="3" fill="#ffb3c1" opacity=".75"/>' +
          // 表情①ふつう
          '<g class="face face-normal">' +
            '<circle cx="88" cy="50" r="3.2" fill="' + INK + '"/><circle cx="89" cy="49" r="1.1" fill="#fff"/>' +
            '<circle cx="99" cy="49" r="3" fill="' + INK + '"/><circle cx="100" cy="48" r="1" fill="#fff"/>' +
            '<path d="M99 64 Q102 67 105 64" fill="none" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"/>' +
          '</g>' +
          // 表情②にっこり
          '<g class="face face-happy">' +
            '<path d="M84.5 51 Q88 46 91.5 51" fill="none" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"/>' +
            '<path d="M96 50 Q99 45.5 102 50" fill="none" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"/>' +
            '<path d="M97 63 Q102 71 107 63 Z" fill="#8c2f39" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>' +
            '<path d="M99.5 66.5 Q102 70.5 104.5 66.5 Q102 65 99.5 66.5 Z" fill="#ff8fa3"/>' +
          '</g>' +
          // 表情③おねむ
          '<g class="face face-sleepy">' +
            '<path d="M84.5 50 Q88 53.5 91.5 50" fill="none" stroke="' + INK + '" stroke-width="2" stroke-linecap="round"/>' +
            '<path d="M96 49 Q99 52.5 102 49" fill="none" stroke="' + INK + '" stroke-width="2" stroke-linecap="round"/>' +
            '<path d="M100 65 Q102 66.5 104 65" fill="none" stroke="' + INK + '" stroke-width="1.4" stroke-linecap="round"/>' +
          '</g>' +
          // 首輪（サイトの青×金）
          '<path d="M74 66 Q88 78 104 70" fill="none" stroke="#1e63d0" stroke-width="4" stroke-linecap="round"/>' +
          '<circle cx="90" cy="75" r="3.6" fill="#e0b463" stroke="#b98a35" stroke-width="1"/>' +
        '</g>' +
      '</g>' +
      // おひるねの Zzz（おしりの向きに関係なく読めるよう、反転しない別グループ）
    '</svg>' +
    '<span class="dog-zzz" aria-hidden="true">z<span>z</span><span>Z</span></span>' +
    '<span class="dog-heart" aria-hidden="true">♥</span>';

  var dog = document.createElement('div');
  dog.id = 'buddy-dog';
  dog.setAttribute('role', 'img');
  dog.setAttribute('aria-label', '画面の下をお散歩している白い犬');
  dog.innerHTML = svg;
  document.body.appendChild(dog);

  var vw = window.innerWidth, dw = dog.offsetWidth || 120;
  window.addEventListener('resize', function () { vw = window.innerWidth; dw = dog.offsetWidth || 120; });

  function setFace(f) { dog.setAttribute('data-face', f); }
  function setMode(m) { dog.setAttribute('data-mode', m); }
  function rand(a, b) { return a + Math.random() * (b - a); }

  var x = rand(20, Math.max(40, vw - dw - 20)), dir = Math.random() < .5 ? -1 : 1;
  var mode = 'walk', speed = 0, until = 0, jumpT = 0;

  // 気まぐれに次の行動を選ぶ（重み付き）
  function next(now) {
    var r = Math.random(), m;
    if (mode === 'nap') m = 'sit';                 // 起きたらまずおすわり
    else if (r < 0.45) m = 'walk';
    else if (r < 0.58) m = 'run';
    else if (r < 0.74) m = 'sniff';
    else if (r < 0.90) m = 'sit';
    else m = 'nap';
    if ((m === 'walk' || m === 'run') && Math.random() < 0.4) dir = -dir;  // ときどき回れ右
    mode = m; setMode(m);
    if (m === 'walk')  { speed = rand(28, 46);  until = now + rand(3000, 7000); setFace('normal'); }
    if (m === 'run')   { speed = rand(95, 140); until = now + rand(1200, 2600); setFace('happy'); }
    if (m === 'sniff') { speed = 0;             until = now + rand(1500, 3000); setFace('normal'); }
    if (m === 'sit')   { speed = 0;             until = now + rand(2500, 5000); setFace(Math.random() < .6 ? 'happy' : 'normal'); }
    if (m === 'nap')   { speed = 0;             until = now + rand(5000, 9000); setFace('sleepy'); }
  }

  // タップ・クリックで、ぴょん＆にっこり（おひるね中でも起きる）
  dog.addEventListener('click', function () {
    var now = performance.now();
    mode = 'sit'; setMode('sit'); setFace('happy'); speed = 0;
    until = now + 2200; jumpT = now;
    dog.classList.remove('is-jump'); void dog.offsetWidth; dog.classList.add('is-jump');
    dog.classList.add('is-love'); setTimeout(function () { dog.classList.remove('is-love'); }, 1400);
  });

  function place() {
    dog.style.transform = 'translateX(' + x.toFixed(1) + 'px)';
    dog.setAttribute('data-dir', dir > 0 ? 'r' : 'l');
  }

  if (reduce) { setMode('sit'); setFace('happy'); x = 24; place(); return; }

  var last = performance.now();
  next(last);
  function frame(now) {
    var dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (now > until) next(now);
    if (speed > 0) {
      x += dir * speed * dt;
      var maxX = Math.max(0, vw - dw);
      if (x <= 0)    { x = 0;    dir = 1; }
      if (x >= maxX) { x = maxX; dir = -1; }
    }
    place();
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
