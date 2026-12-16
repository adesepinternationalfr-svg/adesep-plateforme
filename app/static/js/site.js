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

// Carte des implantations : affiche le détail d'un point (souris, toucher ou clavier)
(function () {
  var info = document.getElementById("carte-info");
  if (!info) return;
  function show(g) {
    var tpl = document.getElementById("pin-" + g.getAttribute("data-pin"));
    if (!tpl) return;
    info.innerHTML = "";
    info.appendChild(tpl.content.cloneNode(true));
    document.querySelectorAll(".pin.on").forEach(function (p) { p.classList.remove("on"); });
    g.classList.add("on");
  }
  document.querySelectorAll(".pin").forEach(function (g) {
    g.addEventListener("click", function () { show(g); });
    g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); show(g); } });
  });
})();
