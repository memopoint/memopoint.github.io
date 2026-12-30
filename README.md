# MemoPoint 官网

纯静态网站（HTML + CSS + 少量 JS，无框架），由 GitHub Pages 托管：https://memopoint.app
深色为主的产品页（参考 Apple 官网深色页面），五种语言。

## 多语言结构
- 默认语言（英文）在根目录：`index.html`、`privacy.html`、`terms.html`、`support.html`
- 其他语言在子目录：`zh-hans/`、`zh-hant/`、`ja/`、`ko/`
- 这些页面都**由 `_src/build.py` 生成，不要直接改**

## 每种语言 = 三样东西
1. `_src/i18n/<模块>.py`：`UI` 文案、`DAY`（销售的一天）、`AI_TILES`、`INDUSTRIES`（叫法与 App 一致）、`SIMPLE`、`PRIVACY`、`MORE`
   - 繁体中文由简体生成：改 `zh_hans.py` 后运行 `python3 _src/make_hant.py`（台湾用词 + ICU；人工修正写在脚本的 fixes 里）
2. `_src/pages/<代码>/privacy.html`、`terms.html`、`support.html`：正文（`{{EMAIL}}` 会替换成支持邮箱）
3. `img/shots/<代码>/*.jpg`：手机图 = 真实 App 截图装进 Apple 官方 iPhone 17 Pro Max 外框（深色截图配宇宙橙、浅色配深海蓝），
   由 App 仓库生成：`tools/marketing_shots.sh`（截图）→ `tools/site_images.sh`（装框并导出到这里）。生成时会检查缺不缺。

### Apple 外框使用规则（营销指南）
手机完整显示、摆正，不裁切、不遮挡、不加阴影或滤镜；文字放在手机旁边。原始外框文件不放进这个公开仓库，只放装好截图的成品图。

### 加一种语言
1. 复制 `_src/i18n/en.py` 改成新语言，`_src/pages/en/` 复制一份并翻译
2. 在 App 仓库生成这一语言的手机图
3. 在 `_src/build.py` 的 `LANGS` 加一行
4. App 里 `LegalLinks.sitePaths`（EntitlementManager.swift）加上这个语言

## 共用部分
- `_src/index.template.html`（首页骨架）、`_src/page.template.html`（条款页）
- `_src/head.partial.html`：语言自动跳转（只在英文根目录，按上次选择 / 浏览器语言）
- `_src/nav.partial.html`（含语言菜单）、`_src/footer.partial.html`
- `style.css`、`app.js`（销售的一天滚动换图、行业切换）

## 修改后
```
python3 _src/build.py
python3 -m http.server 8765   # 本地预览 http://localhost:8765
```
预览截图时可加 `?static`（关闭过渡、图片立即加载）。

## 行业直达链接
`/#insurance` `/#car` `/#usedcar` `/#realestate` `/#finance` `/#media` `/#services` `/#wholesale` `/#beauty` `/#other`（各语言目录下同样可用）
