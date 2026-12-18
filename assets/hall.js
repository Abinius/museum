(function () {
  var el = document.getElementById('hall-data');
  if (!el) return;
  var data = JSON.parse(el.textContent);
  var byCp = {};
  data.forEach(function (it, i) { if (it.cp) byCp[it.cp] = i; });

  var modal = document.getElementById('modal');
  var cur = -1;

  function row(k, v) {
    if (v === '' || v == null) return '';
    return '<dt>' + k + '</dt><dd>' + String(v) + '</dd>';
  }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function render(i) {
    var it = data[i];
    if (!it) return;
    cur = i;
    document.getElementById('m-g').textContent = it.glyph || '○';
    document.getElementById('m-id').textContent = it.id ? it.id : '';
    document.getElementById('m-un').textContent = (it.cp ? 'U+' + it.cp + ' · ' : '') + (it.name || '');
    var h = '';
    if (it.gloss) h += row('释义', esc(it.gloss));
    var r = it.reading || {};
    if (r.translit) h += row('转写', esc(r.translit));
    if (r.ipa) h += row('IPA', esc(r.ipa));
    if (r.values && r.values.length) h += row('读音', esc(r.values.join(' · ')));
    var e = it.ext || {};
    for (var k in e) {
      if (e[k] && typeof e[k] !== 'object') h += row(k, esc(e[k]));
    }
    document.getElementById('m-dl').innerHTML = h;
    modal.classList.add('open');
    document.querySelector('.prev').disabled = cur <= 0;
    document.querySelector('.next').disabled = cur >= data.length - 1;
    if (it.cp) history.replaceState(null, '', '#' + it.cp);
  }

  function close() {
    modal.classList.remove('open');
    history.replaceState(null, '', location.pathname + location.search);
  }
  function step(d) {
    var n = cur + d;
    if (n < 0 || n >= data.length) return;
    render(n);
  }

  var grid = document.querySelector('.grid');
  if (grid) {
    grid.addEventListener('click', function (e) {
      var card = e.target.closest('.card');
      if (card) {
        var i = byCp[card.dataset.cp];
        if (i != null) render(i);
      }
    });
    grid.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      var card = e.target.closest('.card');
      if (card) { e.preventDefault(); var i = byCp[card.dataset.cp]; if (i != null) render(i); }
    });
  }

  modal.addEventListener('click', function (e) {
    if (e.target.id === 'modal' || e.target.classList.contains('close')) close();
  });
  document.querySelector('.prev').addEventListener('click', function () { step(-1); });
  document.querySelector('.next').addEventListener('click', function () { step(1); });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') close();
    if (modal.classList.contains('open')) {
      if (e.key === 'ArrowLeft') step(-1);
      if (e.key === 'ArrowRight') step(1);
    }
    if (e.key === '/' && document.activeElement !== document.getElementById('q')) {
      e.preventDefault();
      document.getElementById('q').focus();
    }
  });

  var h = location.hash.slice(1);
  if (h && byCp[h] != null) render(byCp[h]);
})();
