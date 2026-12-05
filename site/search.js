/* The search box on the help pages of the TT HostKit website.

   It filters the page you are on as you type, and lists matching answers on the other help pages.
   It runs only in your browser: it loads search.json from this same site, sends nothing anywhere,
   sets no cookie and keeps nothing. Without scripts the pages still show everything. */
(function () {
  "use strict";
  var box = document.querySelector(".docsearch");
  var doc = document.querySelector(".doc");
  if (!box || !doc) return;
  var input = box.querySelector("input");
  var status = box.querySelector(".status");
  var others = box.querySelector(".others");
  var toc = doc.querySelector(".toc");
  var here = box.getAttribute("data-page");
  box.hidden = false;

  /* The page as sections (one per main heading), each holding items (one per question, or the whole
     section when it has no questions). */
  var sections = [];
  var lead = [];                       /* what stands before the first heading: hidden while searching */
  var sec = null, item = null;
  Array.prototype.forEach.call(doc.children, function (el) {
    if (el === toc || el === box) return;
    if (el.tagName === "H2") {
      sec = { head: el, items: [], title: el.textContent };
      item = { nodes: [], head: "" };
      sec.items.push(item);
      sections.push(sec);
    } else if (!sec) {
      lead.push(el);
    } else if (el.tagName === "H3") {
      item = { nodes: [el], head: el.textContent };
      sec.items.push(item);
    } else {
      item.nodes.push(el);
    }
  });
  sections.forEach(function (s) {
    s.items.forEach(function (it) {
      it.rows = [];
      it.plain = (s.title + " " + it.head).toLowerCase();
      var rest = "";
      it.nodes.forEach(function (n) {
        var rows = n.querySelectorAll ? n.querySelectorAll("tbody tr") : [];
        if (rows.length) {
          Array.prototype.forEach.call(rows, function (r) { it.rows.push({ el: r, text: r.textContent.toLowerCase() }); });
        } else {
          rest += " " + n.textContent;
        }
      });
      it.rest = rest.toLowerCase();
    });
  });

  function all(terms, text) {
    for (var i = 0; i < terms.length; i++) if (text.indexOf(terms[i]) < 0) return false;
    return true;
  }
  function show(el, on) { el.style.display = on ? "" : "none"; }

  function filter(terms) {
    var found = 0;
    lead.forEach(function (el) { show(el, !terms.length); });
    if (toc) show(toc, !terms.length);
    sections.forEach(function (s) {
      var any = false;
      s.items.forEach(function (it) {
        var whole = !terms.length || all(terms, it.plain + it.rest);
        var hit = whole, n = 0;
        it.rows.forEach(function (r) {
          var ok = whole || all(terms, it.plain + " " + r.text);
          show(r.el, ok);
          if (ok) { hit = true; n++; }
        });
        it.nodes.forEach(function (el) { show(el, hit); });
        if (hit && terms.length) found += it.rows.length && !whole ? n : (it.rows.length ? Math.max(n, 1) : 1);
        any = any || hit;
      });
      show(s.head, any);
    });
    return found;
  }

  var index = null, asked = false;
  // the words the box shows, from its data attributes (the page is written in the reader's language); English if none
  var box = document.querySelector(".docsearch"), D = (box && box.dataset) || {};
  var S = { others: D.others || "On other help pages", one: D.one || "match on this page",
            many: D.many || "matches on this page", none: D.none || "Nothing on this page for that. Try one plain word, such as record, phone or update." };
  function elsewhere(terms) {
    others.textContent = "";
    if (!terms.length || !index) return;
    var hits = index.filter(function (e) { return e.p !== here && all(terms, e.x); }).slice(0, 8);
    if (!hits.length) return;
    var h = document.createElement("div");
    h.className = "oh";
    h.textContent = S.others;
    others.appendChild(h);
    hits.forEach(function (e) {
      var a = document.createElement("a");
      a.href = e.p + (e.a ? "#" + e.a : "");
      a.textContent = e.t;
      var s = document.createElement("span");
      s.textContent = e.s;
      a.appendChild(s);
      others.appendChild(a);
    });
  }

  function run() {
    var q = input.value.trim().toLowerCase();
    var terms = q ? q.split(/\s+/) : [];
    var n = filter(terms);
    status.textContent = !terms.length ? "" : n ? n + " " + (n === 1 ? S.one : S.many)
      : S.none;
    if (terms.length && !asked) {
      asked = true;
      fetch("search.json").then(function (r) { return r.json(); }).then(function (d) { index = d; run(); }).catch(function () {});
    }
    elsewhere(terms);
  }

  var timer = 0;
  input.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(run, 90); });
  input.addEventListener("keydown", function (e) { if (e.key === "Escape") { input.value = ""; run(); } });
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement !== input && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); input.focus(); }
  });
  var m = /[?&]q=([^&]*)/.exec(location.search);
  if (m) { input.value = decodeURIComponent(m[1].replace(/\+/g, " ")); run(); }
})();
