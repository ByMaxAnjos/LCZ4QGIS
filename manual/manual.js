/* Manual do LCZ4QGIS: navegação, busca na referência, cópia de código e TOC ativo. */
(function () {
  "use strict";

  var body = document.body;
  var menuBtn = document.querySelector("[data-menu]");
  var backdrop = document.querySelector(".sidebar-backdrop");
  var sidebar = document.getElementById("sidebar");

  function closeNav() {
    body.classList.remove("nav-open");
    if (menuBtn) menuBtn.setAttribute("aria-expanded", "false");
  }
  function toggleNav() {
    var open = body.classList.toggle("nav-open");
    if (menuBtn) menuBtn.setAttribute("aria-expanded", String(open));
  }
  if (menuBtn) menuBtn.addEventListener("click", toggleNav);
  if (backdrop) backdrop.addEventListener("click", closeNav);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") closeNav();
  });
  if (sidebar) {
    sidebar.addEventListener("click", function (e) {
      if (e.target.closest("a")) closeNav();
    });
  }

  /* ---- search in the tool reference ---- */
  var search = document.getElementById("tool-search");
  var cards = Array.prototype.slice.call(document.querySelectorAll(".tool"));
  var groups = Array.prototype.slice.call(document.querySelectorAll(".ref-group"));
  var count = document.getElementById("tool-count");
  var empty = document.getElementById("tool-empty");

  function fold(text) {
    return (text || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }

  function filterTools() {
    if (!search) return;
    var q = fold(search.value.trim());
    var shown = 0;
    cards.forEach(function (card) {
      var hit = !q || card.getAttribute("data-search").indexOf(q) !== -1;
      card.classList.toggle("is-hidden", !hit);
      if (hit) shown += 1;
    });
    groups.forEach(function (group) {
      var any = group.querySelector(".tool:not(.is-hidden)");
      group.classList.toggle("is-hidden", !any);
    });
    if (count) {
      count.textContent = q
        ? "Mostrando " + shown + " de " + cards.length + " ferramentas"
        : cards.length + " ferramentas";
    }
    if (empty) empty.style.display = shown === 0 ? "block" : "none";
  }
  if (search) {
    search.addEventListener("input", filterTools);
    filterTools();
  }
  document.querySelectorAll("[data-clear-search]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (search) {
        search.value = "";
        search.focus();
        filterTools();
      }
    });
  });

  /* ---- copy code buttons ---- */
  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var card = btn.closest(".code-card");
      var code = card ? card.querySelector("code") : null;
      if (!code) return;
      var text = code.innerText;
      var done = function () {
        var old = btn.textContent;
        btn.textContent = "Copiado";
        window.setTimeout(function () { btn.textContent = old; }, 1600);
      };
      var fallback = function () {
        var area = document.createElement("textarea");
        area.value = text;
        area.setAttribute("readonly", "");
        area.style.position = "fixed";
        area.style.top = "-1000px";
        area.style.opacity = "0";
        document.body.appendChild(area);
        area.select();
        area.setSelectionRange(0, text.length);
        try { if (document.execCommand("copy")) done(); } catch (err) { /* ignore */ }
        document.body.removeChild(area);
      };
      if (navigator.clipboard && navigator.clipboard.writeText && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(done, fallback);
      } else {
        fallback();
      }
    });
  });

  /* ---- active link in sidebar ---- */
  var links = Array.prototype.slice.call(document.querySelectorAll("#sidebar a[href^='#']"));
  var linkById = {};
  links.forEach(function (a) { linkById[a.getAttribute("href").slice(1)] = a; });
  var targets = Array.prototype.slice.call(document.querySelectorAll("section.chapter[id], .ref-group[id]"))
    .filter(function (el) { return !!linkById[el.id] || el.closest("#referencia"); });

  function setActive(id) {
    links.forEach(function (a) { a.classList.remove("active"); });
    var direct = linkById[id];
    if (direct) { direct.classList.add("active"); return; }
    var grp = document.getElementById(id);
    var parent = grp && grp.closest("#referencia");
    if (parent && linkById[parent.id]) linkById[parent.id].classList.add("active");
  }

  var ticking = false;
  function updateActive() {
    ticking = false;
    var probe = (parseInt(getComputedStyle(document.documentElement).getPropertyValue("--topbar"), 10) || 56) + 70;
    var current = "sobre";
    for (var i = 0; i < targets.length; i++) {
      var rect = targets[i].getBoundingClientRect();
      if (rect.top <= probe) current = targets[i].id;
      else break;
    }
    setActive(current);
    var top = document.querySelector(".to-top");
    if (top) top.classList.toggle("on", window.scrollY > 800);
  }
  window.addEventListener("scroll", function () {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(updateActive);
    }
  }, { passive: true });
  updateActive();

  var toTop = document.querySelector(".to-top");
  if (toTop) {
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }
})();
