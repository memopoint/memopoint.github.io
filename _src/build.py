#!/usr/bin/env python3
"""生成网站：在仓库根目录运行 `python3 _src/build.py`。

多语言：
- 默认语言（英文）在根目录，其他语言在各自的子目录（/zh-hans/ …）。
- 每种语言 = `_src/i18n/<模块>.py`（界面文字 UI、功能 FEATURES、行业 INDUSTRIES）
  + `_src/pages/<代码>/{privacy,terms,support}.html`（正文）
  + `img/shots/<代码>/<截图名>-light|dark.jpg`（App 截图）。
- 加一种语言：在下面 LANGS 加一行，补上以上三样即可；排版与模板所有语言共用。
"""
import html, json, re, runpy, pathlib

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent
SITE = "https://memopoint.github.io/"
EMAIL = "mymemopoint@gmail.com"   # 支持与反馈邮箱（与 App 内「反馈与建议」一致）

# (代码, 子目录, 语言菜单里的名字, 导航栏缩写, i18n 模块)；第一个是默认语言（根目录）
LANGS = [
    ("en", "", "English", "EN", "en.py"),
    ("zh-hans", "zh-hans/", "简体中文", "中文", "zh_hans.py"),
    # ("zh-hant", "zh-hant/", "繁體中文", "繁中", "zh_hant.py"),
    # ("ja", "ja/", "日本語", "日本語", "ja.py"),
    # ("ko", "ko/", "한국어", "한국어", "ko.py"),
]
DEFAULT = LANGS[0][0]
PAGES = ["privacy", "terms", "support"]

APPLE = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M16.37 12.62c-.02-2.2 1.8-3.27 1.88-3.32-1.03-1.5-2.62-1.7-3.19-1.73-1.36-.14-2.65.8-3.34.8-.69 0-1.75-.78-2.88-.76-1.48.02-2.85.86-3.61 2.19-1.54 2.67-.39 6.62 1.11 8.79.73 1.06 1.6 2.25 2.74 2.21 1.1-.04 1.52-.71 2.85-.71 1.33 0 1.71.71 2.87.69 1.19-.02 1.94-1.08 2.66-2.15.84-1.23 1.19-2.42 1.21-2.48-.03-.01-2.32-.89-2.34-3.53zM14.18 6.15c.6-.73 1.01-1.75.9-2.76-.87.04-1.92.58-2.55 1.31-.56.65-1.05 1.68-.92 2.67.97.08 1.96-.49 2.57-1.22z"/></svg>'
ICON = {
    "lock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg>',
    "user": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c1.2-3.6 4.2-5.5 7.5-5.5s6.3 1.9 7.5 5.5"/><path d="M3 3l18 18"/></svg>',
    "cloud": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 18.5h10.5a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.6 9.1 4.75 4.75 0 0 0 7 18.5z"/></svg>',
    "restore": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 12a8.5 8.5 0 1 0 2.5-6"/><path d="M3.5 4v4.5H8"/><path d="M12 8v4.5l3 2"/></svg>',
}

def read(name): return (SRC / name).read_text()

def phone(base, lang, name, alt, cls="", eager=False):
    lazy = "" if eager else ' loading="lazy"'
    c = f"phone {cls}".strip()
    alt = html.escape(alt, quote=True)
    src = f"{base}img/shots/{lang}/{name}"
    return (f'<div class="{c}"><div class="screen">'
            f'<img class="l" src="{src}-light.jpg" alt="{alt}"{lazy} decoding="async">'
            f'<img class="d" src="{src}-dark.jpg" alt="{alt}"{lazy} decoding="async">'
            f'</div></div>')

def page_url(page):
    """站内路径里这一页的文件名（首页用目录本身）"""
    return "" if page == "index" else f"{page}.html"

def shared(lang, sub, short, ui, page):
    base = "../" * sub.count("/")
    url = page_url(page)
    lang_map = {code: s for code, s, *_ in LANGS}
    current = ' aria-current="true"'
    links = "\n".join(
        f'          <a role="menuitem" href="{base}{s}{url or "./"}" data-lang="{code}"'
        f'{current if code == lang else ""} lang="{code}">{name}</a>'
        for code, s, name, *_ in LANGS)
    hreflang = "\n".join(f'  <link rel="alternate" hreflang="{code}" href="{SITE}{s}{url}">' for code, s, *_ in LANGS)
    hreflang += f'\n  <link rel="alternate" hreflang="x-default" href="{SITE}{url}">'
    rep = {
        "{{HEAD}}": read("head.partial.html"),
        "{{NAV}}": read("nav.partial.html"),
        "{{FOOTER}}": read("footer.partial.html"),
    }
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

def build_lang(lang, sub, name, short, module):
    data = runpy.run_path(str(SRC / "i18n" / module))
    ui, features, industries = data["UI"], data["FEATURES"], data["INDUSTRIES"]
    out = ROOT / sub
    out.mkdir(parents=True, exist_ok=True)

    # 首页
    base, fill = shared(lang, sub, short, ui, "index")
    feature_html = "\n".join(f'''
      <div class="feature reveal">
        <div class="feature-text">
          <div class="kicker">{k}</div>
          <h3>{h}</h3>
          <p>{p}</p>
          <ul>{"".join(f"<li>{x}</li>" for x in lis)}</ul>
        </div>
        {phone(base, lang, n, k)}
      </div>''' for n, k, h, p, lis in features)
    tabs_html = "\n".join(
        f'<button class="tab" role="tab" id="tab-{i}" aria-controls="panel-{i}" aria-selected="{"true" if j == 0 else "false"}">{nm}</button>'
        for j, (i, nm, *_r) in enumerate(industries))
    panels_html = "\n".join(f'''
      <div class="panel{" active" if j == 0 else ""}" role="tabpanel" id="panel-{i}" aria-labelledby="tab-{i}">
        <div class="panel-text">
          <div class="kicker">{nm}</div>
          <h3>{h}</h3>
          <p class="sub">{sb}</p>
          <ul>{"".join(f"<li><i>{n+1:02d}</i><div><b>{b}</b><span>{s}</span></div></li>" for n, (b, s) in enumerate(pts))}</ul>
        </div>
        <div class="panel-phones">{"".join(phone(base, lang, sn, f"{nm} · {alt}") for sn, alt in shots)}</div>
      </div>''' for j, (i, nm, h, sb, pts, shots) in enumerate(industries))
    cards = "\n          ".join(
        f'<div class="card"><div class="ico">{ICON[ic]}</div><h4>{t}</h4><p>{d}</p></div>' for ic, t, d in ui["privacy_cards"])
    index = (read("index.template.html")
             .replace("{{FEATURES}}", feature_html).replace("{{TABS}}", tabs_html)
             .replace("{{PANELS}}", panels_html).replace("{{PRIVACY_CARDS}}", cards)
             .replace("{{HERO1}}", phone(base, lang, "re-home", ui["hero1_alt"], "p1", eager=True))
             .replace("{{HERO2}}", phone(base, lang, "ins-client", ui["hero2_alt"], "p2", eager=True)))
    (out / "index.html").write_text(fill(index))

    # 隐私政策 / 使用条款 / 支持
    for page in PAGES:
        _, fill = shared(lang, sub, short, ui, page)
        body = (SRC / "pages" / lang / f"{page}.html").read_text()
        text = (read("page.template.html").replace("{{TITLE}}", ui["page_titles"][page])
                .replace("{{BODY}}", body.rstrip()))
        (out / f"{page}.html").write_text(fill(text))

    # 截图都在吗
    names = {s for s, *_ in features} | {sn for *_x, shots in industries for sn, _a in shots} | {"re-home", "ins-client"}
    for n in names:
        for mode in ("light", "dark"):
            assert (ROOT / "img" / "shots" / lang / f"{n}-{mode}.jpg").exists(), (lang, n, mode)

for row in LANGS:
    build_lang(*row)
print("built:", ", ".join(code for code, *_ in LANGS))
