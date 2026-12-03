/* 旅のしおり：確認・予約チェックをこの端末に保存 */
(function () {
  var box = document.querySelector('.sh-check');
  if (!box) return;
  var key = 'shiori:' + box.getAttribute('data-id');
  var state = {};
  try { state = JSON.parse(localStorage.getItem(key) || '{}'); } catch (e) { state = {}; }
  box.querySelectorAll('input[type=checkbox]').forEach(function (cb) {
    var k = cb.getAttribute('data-k');
    cb.checked = !!state[k];
    cb.closest('li').classList.toggle('is-done', cb.checked);
    cb.addEventListener('change', function () {
      state[k] = cb.checked;
      cb.closest('li').classList.toggle('is-done', cb.checked);
      try { localStorage.setItem(key, JSON.stringify(state)); } catch (e) {}
    });
  });
})();
