document.addEventListener('keydown', function (e) {
  if (e.key !== '/') return;
  var q = document.getElementById('q');
  if (!q || document.activeElement === q) return;
  e.preventDefault();
  q.focus();
});
