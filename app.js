// MemoPoint 官网：语言菜单、销售的一天（滚到哪一步换哪一张）、行业切换（支持 /#insurance 直达）
(function () {
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }

  // AI 图标的渐变
  document.body.insertAdjacentHTML("afterbegin", '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><linearGradient id="aig" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5e9cff"/><stop offset=".55" stop-color="#bf5af2"/><stop offset="1" stop-color="#ff6a45"/></linearGradient></defs></svg>');

  // 语言菜单：记住选择（下次打开根目录时直接去这个语言）；点别处收起
  var langMenu = document.querySelector(".lang-menu");
  if (langMenu) {
    langMenu.querySelectorAll("a[data-lang]").forEach(function (a) {
      a.addEventListener("click", function () { store("lang", a.getAttribute("data-lang")); });
    });
    document.addEventListener("click", function (e) { if (!langMenu.contains(e.target)) langMenu.removeAttribute("open"); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") langMenu.removeAttribute("open"); });
  }

  // 销售的一天
  var steps = Array.prototype.slice.call(document.querySelectorAll(".step"));
  var screens = Array.prototype.slice.call(document.querySelectorAll(".stack img"));
  function step(i) {
    steps.forEach(function (s, k) { s.classList.toggle("on", k === i); });
    screens.forEach(function (m, k) { m.classList.toggle("on", k === i); });
  }
  // 按滚动进度点亮（外层 .story 留出滚动距离，里面固定在屏幕中间）；手机屏宽时每一步下面直接是截图，不需要
  var story = document.querySelector(".story");
  var wide = matchMedia("(min-width: 761px)");
  var current = 0;
  function onScroll() {
    if (!story || !wide.matches) return;
    var r = story.getBoundingClientRect(), span = r.height - innerHeight;
    var p = span > 0 ? Math.min(Math.max(-r.top / span, 0), 0.9999) : 0;
    var i = Math.floor(p * steps.length);
    if (i !== current) { current = i; step(i); }
  }
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", onScroll);
  onScroll();
  steps.forEach(function (s, i) {
    s.addEventListener("click", function () {
      if (!wide.matches) return;
      var r = story.getBoundingClientRect(), span = r.height - innerHeight;
      scrollTo({ top: scrollY + r.top + span * (i + 0.5) / steps.length, behavior: "smooth" });
    });
  });

  // 行业切换
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.bar [role="tab"]'));
  function select(tab, focus, keepHash) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute("aria-selected", on ? "true" : "false");
      t.tabIndex = on ? 0 : -1;
      var panel = document.getElementById(t.getAttribute("aria-controls"));
      if (panel) panel.classList.toggle("active", on);
    });
    if (focus) tab.focus();
    var bar = tab.parentElement.parentElement;
    if (bar.scrollWidth > bar.clientWidth) bar.scrollTo({ left: tab.offsetLeft - bar.clientWidth / 2 + tab.offsetWidth / 2, behavior: "smooth" });
    if (!keepHash) history.replaceState(null, "", "#" + tab.id.replace("tab-", ""));
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { select(t); });
    t.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") select(tabs[(i + 1) % tabs.length], true);
      if (e.key === "ArrowLeft") select(tabs[(i - 1 + tabs.length) % tabs.length], true);
    });
  });
  function openFromHash() {
    var tab = document.getElementById("tab-" + location.hash.slice(1));
    if (!tab) return;
    select(tab, false, true);
    setTimeout(function () { document.getElementById("industries").scrollIntoView(); }, 0);
  }
  openFromHash();
  addEventListener("hashchange", openFromHash);

  // 截图预览用：?static 关闭过渡
  if (location.search.indexOf("static") >= 0) {
    document.documentElement.classList.add("static");
    document.querySelectorAll('img[loading="lazy"]').forEach(function (i) { i.loading = "eager"; });
  }
})();
