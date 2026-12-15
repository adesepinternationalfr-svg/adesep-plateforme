// Menu mobile (le site reste utilisable sans JavaScript).
(function () {
  var b = document.querySelector('.menu-btn'), n = document.getElementById('nav');
  if (!b || !n) return;
  b.addEventListener('click', function () {
    var open = n.classList.toggle('open');
    b.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  // Un seul sous-menu ouvert à la fois
  document.querySelectorAll('.menu details').forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (d.open) document.querySelectorAll('.menu details').forEach(function (o) { if (o !== d) o.open = false; });
    });
  });
  // Confirmations des actions destructrices (administration)
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) { if (!confirm(el.getAttribute('data-confirm'))) e.preventDefault(); });
  });
})();
// Application installable (PWA) : enregistrement du service worker
if ("serviceWorker" in navigator) { window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); }); }
