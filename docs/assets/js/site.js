/* Ulivina · sito. Solo piccoli ritocchi: il sito funziona anche senza JavaScript. */
(function () {
  "use strict";
  var doc = document.documentElement;
  var LANGS = ["it", "es", "en"];
  var store = {
    get: function (k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { window.localStorage.setItem(k, v); } catch (e) {} }
  };

  // 1. ulivina.com apre la lingua della persona (la prima volta), poi ricorda la scelta.
  var path = window.location.pathname;
  if (path === "/" || path === "/index.html") {
    var chosen = store.get("lang");
    var want = chosen;
    if (!want) {
      var list = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language || "it"];
      for (var i = 0; i < list.length && !want; i++) {
        var c = String(list[i]).slice(0, 2).toLowerCase();
        if (LANGS.indexOf(c) > -1) want = c;
      }
      if (!want) want = "en";
    }
    if (want !== "it") { window.location.replace("/" + want + "/" + window.location.hash); return; }
  }

  doc.classList.add("js");

  document.addEventListener("DOMContentLoaded", function () {
    // Ricorda la lingua scelta a mano
    var links = document.querySelectorAll("[data-lang]");
    for (var i = 0; i < links.length; i++) {
      links[i].addEventListener("click", function () { store.set("lang", this.getAttribute("data-lang")); });
    }

    // Pagina 404 nella lingua del browser
    var nf = document.querySelectorAll(".nf");
    if (nf.length) {
      var l = store.get("lang") || String(navigator.language || "it").slice(0, 2).toLowerCase();
      var hit = document.querySelector('.nf[data-l="' + l + '"]');
      if (hit) { doc.classList.add("has-lang"); hit.classList.add("on"); }
    }

    // Testata con riga sottile quando si scorre
    var top = document.querySelector(".top");
    if (top) {
      var onScroll = function () { top.classList.toggle("scrolled", window.pageYOffset > 8); };
      window.addEventListener("scroll", onScroll, { passive: true }); onScroll();
    }

    // Comparsa morbida delle sezioni
    var items = document.querySelectorAll(".reveal");
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
      }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
      for (var j = 0; j < items.length; j++) io.observe(items[j]);
    } else {
      for (var k = 0; k < items.length; k++) items[k].classList.add("in");
    }

    // «Scrivi come parli»: la frase si scrive da sola, poi Ulivina mostra cosa ha capito
    var demo = document.querySelector(".demo");
    var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (demo && !still) {
      var data; try { data = JSON.parse(demo.getAttribute("data-demo")); } catch (e) { data = null; }
      if (!data || !data.length) return;
      var txt = demo.querySelector(".demo-text"), res = demo.querySelector(".demo-result");
      var kind = demo.querySelector(".demo-kind"), val = demo.querySelector(".demo-val");
      var n = 0, started = false;
      var play = function () {
        var d = data[n % data.length], c = 0;
        res.classList.add("hide"); txt.textContent = "";
        var type = setInterval(function () {
          c++; txt.textContent = d.q.slice(0, c);
          if (c >= d.q.length) {
            clearInterval(type);
            setTimeout(function () { kind.textContent = d.k; val.textContent = d.v; res.classList.remove("hide"); }, 380);
            setTimeout(function () { n++; play(); }, 4200);
          }
        }, 52);
      };
      var go = function () { if (!started) { started = true; play(); } };
      if ("IntersectionObserver" in window) {
        var dio = new IntersectionObserver(function (e) { if (e[0].isIntersecting) { go(); dio.disconnect(); } }, { threshold: 0.4 });
        dio.observe(demo);
      } else { go(); }
    }
  });
})();
