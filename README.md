# MemoPoint 官网

纯静态网站（HTML + CSS + 少量 JS，无框架），由 GitHub Pages 托管：https://memopoint.github.io

## 多语言结构
- 默认语言（英文）在根目录：`index.html`、`privacy.html`、`terms.html`、`support.html`
- 其他语言在子目录：`zh-hans/…`、`zh-hant/…`（以后 `ja/`、`ko/`）
- 这些页面都**由 `_src/build.py` 生成，不要直接改**

## 每种语言 = 三样东西
1. `_src/i18n/<模块>.py`：界面文字 `UI`、核心功能 `FEATURES`、行业 `INDUSTRIES`
2. `_src/pages/<代码>/privacy.html`、`terms.html`、`support.html`：正文（`{{EMAIL}}` 会替换成支持邮箱）
3. `img/shots/<代码>/<截图名>-light.jpg` / `-dark.jpg`：App 截图（620px 宽，浅色 / 深色各一张）

### 加一种语言
1. 复制 `_src/i18n/en.py` 改成新语言，`_src/pages/en/` 复制一份
2. 截图放进 `img/shots/<代码>/`（截图名与 FEATURES / INDUSTRIES 里的一致，生成时会检查缺不缺）
3. 在 `_src/build.py` 的 `LANGS` 加一行（取消注释即可）
4. App 里 `LegalLinks.sitePaths`（EntitlementManager.swift）加上这个语言

## 共用部分
- `_src/index.template.html`、`_src/page.template.html`：页面骨架（`{{UI:键}}` = 当前语言的文字）
- `_src/head.partial.html`：语言自动跳转（只在英文根目录，按上次选择 / 浏览器语言）、深浅色
- `_src/nav.partial.html`（含语言菜单）、`_src/footer.partial.html`
- `style.css`、`app.js`

## 修改后
```
python3 _src/build.py
python3 -m http.server 8765   # 本地预览 http://localhost:8765
```

## 行业直达链接
`/#car` `/#usedcar` `/#realestate` `/#insurance` `/#finance` `/#media` `/#services` `/#wholesale` `/#beauty` `/#other`（各语言目录下同样可用）
