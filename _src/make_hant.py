#!/usr/bin/env python3
"""由 i18n/zh_hans.py 生成 i18n/zh_hant.py：台湾常用词 + ICU Hans→Hant（与 App 的 tools/gen_zh_hant.py 同一份用词），
再套用下面的人工修正。改了简体后重新运行：python3 _src/make_hant.py"""
import json, re, subprocess, pathlib
SRC = pathlib.Path(__file__).resolve().parent
text = (SRC / "i18n" / "zh_hans.py").read_text()
vocab = [("奔驰","賓士"),("跟进","追蹤"),("干得","做得"),("联系人","联络人"),("联系","联络"),("信息","資訊"),("设置","設定"),("默认","預設"),("文件","檔案"),("数据","資料"),
 ("用户","使用者"),("视频","影片"),("网络","網路"),("支持","支援"),("保存","儲存"),("搜索","搜尋"),("菜单","選單"),("图标","圖示"),("短信","簡訊"),("导出","匯出"),("导入","匯入"),
 ("添加","新增"),("创建","建立"),("相册","相簿"),("日历","行事曆"),("账号","帳號"),("账户","帳戶"),("屏幕","螢幕"),("软件","軟體"),("登录","登入"),("质量","品質"),("链接","連結"),
 ("新建","新增"),("清空","清除"),("提成","抽成")]
for a, b in vocab: text = text.replace(a, b)
out = json.loads(subprocess.run(["swift", str(SRC / "hans_to_hant.swift")], input=json.dumps([text]).encode(), capture_output=True, check=True).stdout)[0]
fixes = [
    ('"zh-Hans"', '"zh-Hant"'), ('"zh_CN"', '"zh_TW"'),
    ("MemoPoint：銷售助手", "MemoPoint：客戶追蹤本"),
    ("# 簡體中文（zh_hant.py 由它經 _src/make_hant.py 生成，之後人工修正用詞）", "# 繁體中文（由 zh_hans.py 經 _src/make_hant.py 生成，請改簡體後重新生成；人工修正寫在 make_hant.py 的 fixes）"),
    ("保額提到五十萬", "保額提高到五百萬"),
    ("備注", "備註"), ("重復", "重複"), ("裏", "裡"), ("傢具", "家具"),
    ("一鍵", "一鍵"), ("簡體、繁體中文、英文", "繁體、簡體中文、英文"),
    ("設備端", "裝置端"), ("字段", "欄位"), ("小組件", "小工具"), ("鎖屏", "鎖定畫面"), ("靈動島", "動態島"),
    ("對賬單", "對帳單"), ("賬期", "帳期"), ("Apple 智能", "Apple Intelligence"), ("智能", "智慧"), ("“", "「"), ("”", "」"),
]
for a, b in fixes: out = out.replace(a, b)
# 表示「裡面」的「里」→「裡」（公里 / 英里 / 千里 / 里程 不動）
out = re.sub(r"(?<![公千英海])里(?!程)", "裡", out)
out = re.sub(r"Intelligence(?=[\u4e00-\u9fff])", "Intelligence ", out)
(SRC / "i18n" / "zh_hant.py").write_text(out)
print("wrote i18n/zh_hant.py")
