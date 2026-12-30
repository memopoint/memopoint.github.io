#!/usr/bin/env python3
"""生成网站：在仓库根目录运行 `python3 _src/build.py`。

多语言：
- 默认语言（英文）在根目录，其他语言在各自的子目录（/zh-hans/ …）。
- 每种语言 = `_src/i18n/<模块>.py`（UI 文案、DAY 销售的一天、AI_TILES、INDUSTRIES、SIMPLE、PRIVACY、MORE）
  + `_src/pages/<代码>/{privacy,terms,support}.html`（正文）
  + `img/shots/<代码>/*.jpg`（手机图：真实 App 截图装进 Apple 官方外框，由 App 仓库的 tools/site_images.sh 生成）。
- 繁体中文的文案由简体生成：`python3 _src/make_hant.py`。
- 加一种语言：在下面 LANGS 加一行，补上以上三样即可；排版与模板所有语言共用。
"""
import html, json, re, runpy, pathlib

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent
SITE = "https://memopoint.app/"
EMAIL = "support@memopoint.app"   # 支持与反馈邮箱（与 App 内「反馈与建议」一致）

# (代码, 子目录, 语言菜单里的名字, 导航栏缩写, i18n 模块)；第一个是默认语言（根目录）
LANGS = [
    ("en", "", "English", "EN", "en.py"),
    ("zh-hans", "zh-hans/", "简体中文", "简中", "zh_hans.py"),
    ("zh-hant", "zh-hant/", "繁體中文", "繁中", "zh_hant.py"),
    ("ja", "ja/", "日本語", "日本語", "ja.py"),
    ("ko", "ko/", "한국어", "한국어", "ko.py"),
]
DEFAULT = LANGS[0][0]
PAGES = ["privacy", "terms", "support"]
SHOT_W, SHOT_H = 640, 1306   # 手机图尺寸（外框 1470×3000 按 640 宽导出）

APPLE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.37 12.62c-.02-2.2 1.8-3.27 1.88-3.32-1.03-1.5-2.62-1.7-3.19-1.73-1.36-.14-2.65.8-3.34.8-.69 0-1.75-.78-2.88-.76-1.48.02-2.85.86-3.61 2.19-1.54 2.67-.39 6.62 1.11 8.79.73 1.06 1.6 2.25 2.74 2.21 1.1-.04 1.52-.71 2.85-.71 1.33 0 1.71.71 2.87.69 1.19-.02 1.94-1.08 2.66-2.15.84-1.23 1.19-2.42 1.21-2.48-.03-.01-2.32-.89-2.34-3.53zM14.18 6.15c.6-.73 1.01-1.75.9-2.76-.87.04-1.92.58-2.55 1.31-.56.65-1.05 1.68-.92 2.67.97.08 1.96-.49 2.57-1.22z"/></svg>'
# 单色线条图标（24×24）
ICON = {
    "mic": "M12 3a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21",
    "spark": "M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9zM19 15v4M17 17h4",
    "mail": "M3.5 6h17v12h-17zM3.5 7l8.5 6 8.5-6",
    "search": "M11 4a7 7 0 1 1 0 14a7 7 0 0 1 0-14zM20.5 20.5l-4.5-4.5",
    "chat": "M4 5h16v11H9.5L5 19.5V16H4z",
    "pen": "M4 20l4.2-1L19 8.2 15.8 5 5 15.8zM13.8 7l3.2 3.2",
    "user": "M12 11.5a3.75 3.75 0 1 0 0-7.5a3.75 3.75 0 0 0 0 7.5zM4.5 20.5c.9-3.6 3.9-5.5 7.5-5.5s6.6 1.9 7.5 5.5",
    "grid": "M4 4h6.5v6.5H4zM13.5 4H20v6.5h-6.5zM4 13.5h6.5V20H4zM13.5 13.5H20V20h-6.5z",
    "send": "M4 12l16-8-6 16-2.6-6.6z",
    "card": "M5 3.5h12.5a1.5 1.5 0 0 1 1.5 1.5v14a1.5 1.5 0 0 1-1.5 1.5H5zM11.5 11a2.4 2.4 0 1 0 0-4.8a2.4 2.4 0 0 0 0 4.8zM7.8 16.8c.8-1.9 2.1-2.8 3.7-2.8s2.9.9 3.7 2.8",
    "bell": "M6 16.5V11a6 6 0 0 1 12 0v5.5l1.8 1.8H4.2zM10 21h4",
    "phone": "M5.5 3.5h3.3l1.7 4.4-2.2 1.4a11.5 11.5 0 0 0 6.4 6.4l1.4-2.2 4.4 1.7v3.3a1.6 1.6 0 0 1-1.7 1.6A15.5 15.5 0 0 1 3.9 5.2 1.6 1.6 0 0 1 5.5 3.5z",
    "doc": "M6 3h8.5L19 7.5V21H6zM14 3v5h5M9 13h7M9 16.5h5",
    "money": "M3 6.5h18v11H3zM12 14.8a2.8 2.8 0 1 0 0-5.6a2.8 2.8 0 0 0 0 5.6zM6 9.5v5M18 9.5v5",
    "target": "M12 3a9 9 0 1 1 0 18a9 9 0 0 1 0-18zM12 7.5a4.5 4.5 0 1 1 0 9a4.5 4.5 0 0 1 0-9zM12 11.2a.8.8 0 1 1 0 1.6a.8.8 0 0 1 0-1.6z",
    "globe": "M12 3a9 9 0 1 1 0 18a9 9 0 0 1 0-18zM3 12h18M12 3c2.8 2.6 2.8 15.4 0 18M12 3c-2.8 2.6-2.8 15.4 0 18",
    "lock": "M5 10.5h14v10H5zM8 10.5V7.5a4 4 0 0 1 8 0v3",
}

def read(name): return (SRC / name).read_text()
def esc(s): return html.escape(s, quote=True)
def icon(n): return f'<div class="ic" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="{ICON[n]}"/></svg></div>'

def shot(base, lang, name, alt, cls="", eager=False):
    """一台完整的手机（截图已装进官方外框）；按 Apple 营销指南：不裁切、不倾斜、不遮挡、不加阴影"""
    lazy = "" if eager else ' loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="{base}img/shots/{lang}/{name}.jpg" width="{SHOT_W}" height="{SHOT_H}" '
            f'alt="{esc(alt)}"{lazy} decoding="async">')

def page_url(page):
    return "" if page == "index" else f"{page}.html"

def shared(lang, sub, short, ui, page):
    base = "../" * sub.count("/")
    url = page_url(page)
    lang_map = {code: s for code, s, *_ in LANGS}
    links = "\n".join(
        f'          <a role="menuitem" href="{base}{s}{url or "./"}" data-lang="{code}"'
        f'{" aria-current=\"true\"" if code == lang else ""} lang="{code}">{name}</a>'
        for code, s, name, *_ in LANGS)
    hreflang = "\n".join(f'  <link rel="alternate" hreflang="{code}" href="{SITE}{s}{url}">' for code, s, *_ in LANGS)
    hreflang += f'\n  <link rel="alternate" hreflang="x-default" href="{SITE}{url}">'
    rep = {"{{HEAD}}": read("head.partial.html"), "{{NAV}}": read("nav.partial.html"), "{{FOOTER}}": read("footer.partial.html")}
    def fill(text):
        for k, v in rep.items(): text = text.replace(k, v)
        text = (text.replace("{{HREFLANG}}", hreflang).replace("{{LANG_LINKS}}", links)
                    .replace("{{LANG_MAP}}", json.dumps(lang_map)).replace("{{LANG}}", lang)
                    .replace("{{DEFAULT_LANG}}", DEFAULT).replace("{{PAGE_URL}}", url)
                    .replace("{{LANG_SHORT}}", short).replace("{{HOME}}", "./")
                    .replace("{{CANONICAL}}", f"{SITE}{sub}{url}").replace("{{SITE}}", SITE)
                    .replace("{{BASE}}", base).replace("{{APPLE}}", APPLE).replace("{{EMAIL}}", EMAIL))
        text = re.sub(r"\{\{UI:(\w+)\}\}", lambda m: ui[m.group(1)], text)
        missing = re.findall(r"\{\{[\w:]+\}\}", text)
        assert not missing, (lang, page, missing)
        return text
    return base, fill

def head(ui, eyebrow, h2, intro=None, extra=""):
    p = f"<p>{intro}</p>" if intro else ""
    return f'<div class="head{extra}"><div class="eyebrow">{eyebrow}</div><h2>{h2}</h2>{p}</div>'

def tiles(items, cls=""):
    return (f'<div class="grid{cls}">' + "".join(
        f'<div class="tile">{icon(i)}<h3>{h}</h3><p>{p}</p></div>' for i, h, p in items) + "</div>")

def build_index(lang, base, d):
    ui = d["UI"]
    cta = f'<span class="btn fill" aria-disabled="true">{APPLE} App Store · {ui["soon"]}</span>'
    hero = f'''
<header class="hero">
  <div class="wrap">
    <div class="eyebrow">{ui["hero_eyebrow"]}</div>
    <h1>{ui["hero_h1"]}</h1>
    <p class="sub">{ui["hero_sub"]}</p>
    <div class="cta">{cta}<a class="link" href="#day">{ui["hero_link"]}</a></div>
  </div>
  <div class="trio">
    {shot(base, lang, "home", ui["alt_home"], "side", eager=True)}
    {shot(base, lang, "client", ui["alt_client"], "center", eager=True)}
    {shot(base, lang, "log", ui["alt_log"], "side", eager=True)}
  </div>
</header>'''
    steps = "".join(
        f'<div class="step{" on" if i == 0 else ""}" data-i="{i}"><div class="t">{t}{"<em>AI</em>" if ai else ""}</div>'
        f'<h3>{h}</h3><p>{p}</p><div class="m">{shot(base, lang, img, h)}</div></div>'
        for i, (t, ai, h, p, img) in enumerate(d["DAY"]))
    screens = "".join(
        f'<img{" class=\"on\"" if i == 0 else ""} src="{base}img/shots/{lang}/{img}.jpg" width="{SHOT_W}" height="{SHOT_H}" alt="{esc(h)}" loading="lazy" decoding="async">'
        for i, (t, ai, h, p, img) in enumerate(d["DAY"]))
    day = f'''
<section id="day"><div class="wrap">
  {head(ui, ui["day_eyebrow"], ui["day_h2"], ui["day_intro"])}
  <div class="story" style="--n:{len(d["DAY"])}"><div class="story-in"><div class="steps">{steps}</div><div class="stage"><div class="stack">{screens}</div></div></div></div>
</div></section>'''
    ai_tiles = "".join(f'<div class="tile">{icon(i)}<h3>{h}</h3><p>{p}</p></div>' for i, h, p in d["AI_TILES"])
    ai = f'''
<section id="ai" class="ai-sec"><div class="wrap">
  {head(ui, ui["ai_eyebrow"], ui["ai_h2"], ui["ai_intro"])}
  <div class="grid ai-grid">
    <div class="tile big"><div class="tx">{icon("mic")}<h3>{ui["ai_big_h3"]}</h3><p>{ui["ai_big_p"]}</p></div>
      {shot(base, lang, "voice-card", ui["ai_big_h3"])}</div>
    {ai_tiles}
  </div>
  <p class="note">{ui["ai_note"]}</p>
</div></section>'''
    tabs = "".join(
        f'<button role="tab" id="tab-{a}" aria-controls="panel-{a}" aria-selected="{"true" if j == 0 else "false"}"'
        f'{"" if j == 0 else " tabindex=\"-1\""}>{nm}</button>'
        for j, (a, nm, *_r) in enumerate(d["INDUSTRIES"]))
    panels = "".join(f'''
    <div class="panel{" active" if j == 0 else ""}" role="tabpanel" id="panel-{a}" aria-labelledby="tab-{a}">
      <div class="txt"><div class="name">{nm}</div>
        <div class="terms"><span class="q">{q}</span><i aria-hidden="true">→</i><span class="s">{s}</span></div>
        <p class="desc">{desc}</p><ul>{"".join(f"<li>{x}</li>" for x in pts)}</ul></div>
      <div class="shot">{shot(base, lang, "ind-" + img, nm)}</div>
    </div>''' for j, (a, nm, img, q, s, desc, pts) in enumerate(d["INDUSTRIES"]))
    ind = f'''
<section id="industries"><div class="wrap">
  {head(ui, ui["ind_eyebrow"], ui["ind_h2"], ui["ind_intro"])}
  <div class="tabs"><div class="bar" role="tablist" aria-label="{ui["nav_industries"]}">{tabs}</div></div>
  <div class="panels">{panels}</div>
</div></section>'''
    simple = f'''
<section id="simple"><div class="wrap">
  {head(ui, ui["simple_eyebrow"], ui["simple_h2"], ui["simple_intro"])}
  {tiles(d["SIMPLE"], " two")}
</div></section>'''
    looks = f'''
<section id="looks"><div class="wrap">
  {head(ui, ui["looks_eyebrow"], ui["looks_h2"], ui["looks_intro"])}
  <div class="pair">
    <figure>{shot(base, lang, "home", ui["looks_dark"])}<figcaption>{ui["looks_dark"]}</figcaption></figure>
    <figure>{shot(base, lang, "home-light", ui["looks_light"])}<figcaption>{ui["looks_light"]}</figcaption></figure>
  </div>
</div></section>'''
    privacy = f'''
<section id="privacy"><div class="wrap">
  {head(ui, ui["privacy_eyebrow"], ui["privacy_h2"], ui["privacy_intro"])}
  <div class="privacy">
    <div class="pshot">{shot(base, lang, "privacy", ui["privacy_h2"])}</div>
    <ul class="plist">{"".join(f"<li><b>{b}</b><span>{s}</span></li>" for b, s in d["PRIVACY"])}</ul>
  </div>
</div></section>'''
    more = f'''
<section id="more"><div class="wrap">
  {head(ui, ui["more_eyebrow"], ui["more_h2"])}
  {tiles(d["MORE"], " two")}
</div></section>'''
    closing = f'''
<section class="closing" id="download"><div class="wrap">
  <img class="appicon" src="{base}img/icon.png" width="96" height="96" alt="">
  <h2>{ui["closing_h2"]}</h2><p>{ui["closing_p"]}</p><div class="cta">{cta}</div>
</div></section>'''
    return hero + day + ai + ind + simple + looks + privacy + more + closing

def build_lang(lang, sub, name, short, module):
    d = runpy.run_path(str(SRC / "i18n" / module))
    ui = d["UI"]
    out = ROOT / sub
    out.mkdir(parents=True, exist_ok=True)
    base, fill = shared(lang, sub, short, ui, "index")
    (out / "index.html").write_text(fill(read("index.template.html").replace("{{MAIN}}", build_index(lang, base, d))))
    for page in PAGES:
        _, fill = shared(lang, sub, short, ui, page)
        body = (SRC / "pages" / lang / f"{page}.html").read_text()
        text = read("page.template.html").replace("{{TITLE}}", ui["page_titles"][page]).replace("{{BODY}}", body.rstrip())
        (out / f"{page}.html").write_text(fill(text))
    # 手机图都在吗
    names = {"home", "client", "log", "voice-card", "home-light", "privacy"} | {img for *_x, img in d["DAY"]} | {"ind-" + i[2] for i in d["INDUSTRIES"]}
    for n in names:
        assert (ROOT / "img" / "shots" / lang / f"{n}.jpg").exists(), (lang, n)

for row in LANGS:
    build_lang(*row)
print("built:", ", ".join(code for code, *_ in LANGS))
