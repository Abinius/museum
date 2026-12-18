document.addEventListener('keydown', function (e) {
  if (e.key !== '/') return;
  var q = document.getElementById('q');
  if (!q || document.activeElement === q) return;
  e.preventDefault();
  q.focus();
});

/* 分类标签单行自适应：放不下的藏起来，只留「更多」 */
(function () {
  var bar = document.querySelector('.catbar');
  var more = document.getElementById('tagMore');
  if (!bar || !more) return;
  var pills = [].slice.call(bar.children).filter(function (el) { return el !== more; });
  function fit() {
    pills.forEach(function (p) { p.hidden = false; });
    var used = 0, overflow = false;
    var avail = bar.clientWidth - more.offsetWidth - 8;
    for (var i = 0; i < pills.length; i++) {
      used += pills[i].offsetWidth + 8;
      if (used > avail) { overflow = true; break; }
    }
    if (overflow) {
      for (var j = i; j < pills.length; j++) pills[j].hidden = true;
      more.hidden = false;
    } else {
      more.hidden = true;
    }
  }
  fit();
  window.addEventListener('resize', fit);
})();

/* 「更多」弹窗：居中展示全部分类，可上下滑动 */
(function () {
  var modal = document.getElementById('tagModal');
  var more = document.getElementById('tagMore');
  if (!modal || !more) return;
  function open() { modal.hidden = false; document.body.classList.add('nav-lock'); more.setAttribute('aria-expanded', 'true'); }
  function close() { modal.hidden = true; document.body.classList.remove('nav-lock'); }
  more.addEventListener('click', open);
  modal.addEventListener('click', function (e) {
    if (e.target.closest('[data-tagclose]') || e.target.closest('.tag-modal-list a')) close();
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !modal.hidden) close(); });
})();
