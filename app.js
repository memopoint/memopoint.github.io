// 深浅色切换（记住选择；没选过就跟随系统）
(function () {
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  var root = document.documentElement;
  var btn = document.querySelector(".theme-btn");
  if (btn) btn.addEventListener("click", function () {
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    store("theme", next);
  });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function (e) {
    if (!store("theme")) root.setAttribute("data-theme", e.matches ? "dark" : "light");
  });

  // 语言菜单：记住选择（下次打开根目录时直接去这个语言）；点别处收起
  var langMenu = document.querySelector(".lang-menu");
  if (langMenu) {
    langMenu.querySelectorAll("a[data-lang]").forEach(function (a) {
      a.addEventListener("click", function () { store("lang", a.getAttribute("data-lang")); });
    });
    document.addEventListener("click", function (e) { if (!langMenu.contains(e.target)) langMenu.removeAttribute("open"); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") langMenu.removeAttribute("open"); });
  }

  // 导航栏滚动后出现细线
  var nav = document.querySelector(".nav");
  var onScroll = function () { nav && nav.classList.toggle("scrolled", window.scrollY > 8); };
  addEventListener("scroll", onScroll, { passive: true }); onScroll();

  // 行业 Tab
  var tabs = Array.prototype.slice.call(document.querySelectorAll(".tab"));
  function select(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute("aria-selected", on ? "true" : "false");
      t.tabIndex = on ? 0 : -1;
      var panel = document.getElementById(t.getAttribute("aria-controls"));
      if (panel) panel.classList.toggle("active", on);
    });
    if (focus) tab.focus();
    tab.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" });
    if (location.hash !== "#" + tab.id.replace("tab-", "")) history.replaceState(null, "", "#" + tab.id.replace("tab-", ""));
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { select(t); });
    t.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") select(tabs[(i + 1) % tabs.length], true);
      if (e.key === "ArrowLeft") select(tabs[(i - 1 + tabs.length) % tabs.length], true);
    });
  });
  // 支持直接链接到某个行业：/#insurance
  function openFromHash() {
    var tab = document.getElementById("tab-" + location.hash.slice(1));
    if (!tab) return;
    select(tab);
    setTimeout(function () { document.getElementById("industries").scrollIntoView(); }, 0);
  }
  openFromHash();
  addEventListener("hashchange", openFromHash);

  // 滚动出现
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("in"); });
  }
})();
