# MemoPoint 官网

纯静态网站（HTML + CSS + 少量 JS，无框架、无构建依赖），由 GitHub Pages 托管。

## 结构
- `index.html` / `privacy.html` / `terms.html` / `support.html` —— **由 `_src/` 生成，不要直接改**
- `_src/build.py` —— 生成脚本；功能与行业文案在脚本顶部的 `FEATURES` / `INDUSTRIES`，支持邮箱在 `EMAIL`
- `_src/index.template.html`、`_src/page.template.html`、`_src/*.body.html` —— 页面模板与正文
- `style.css`、`app.js` —— 样式（深浅色变量）与交互（深浅色切换、行业 Tab、滚动出现）
- `img/shots/<名称>-light.jpg` / `-dark.jpg` —— App 截图（620px 宽），网页按当前深浅色显示对应一张

## 修改后
```
python3 _src/build.py
python3 -m http.server 8765   # 本地预览 http://localhost:8765
```

## 行业直达链接
`/#car` `/#usedcar` `/#realestate` `/#insurance` `/#finance` `/#media` `/#services` `/#wholesale` `/#beauty` `/#other`
