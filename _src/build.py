#!/usr/bin/env python3
"""生成网站页面：在仓库根目录运行 `python3 _src/build.py`。
index.html 由 index.template.html 展开（手机截图标记、功能、行业）；privacy / terms / support 由 page.template.html + *.body.html 拼成。"""
import re, sys, pathlib

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent
EMAIL = "mymemopoint@gmail.com"   # 支持与反馈邮箱（与 App 内「反馈与建议」一致）

def phone(name, alt, cls="", eager=False):
    lazy = "" if eager else ' loading="lazy"'
    c = f"phone {cls}".strip()
    return (f'<div class="{c}"><div class="screen">'
            f'<img class="l" src="img/shots/{name}-light.jpg" alt="{alt}"{lazy} decoding="async">'
            f'<img class="d" src="img/shots/{name}-dark.jpg" alt="{alt}"{lazy} decoding="async">'
            f'</div></div>')

FEATURES = [
    ("uc-log", "新建跟进", "像发消息一样，记一笔",
     "打开就是输入框。见完客户、打完电话，写一句话发出去就记好了——不用填表。",
     ["顺手加待办、附件、报价，一条消息全带上", "客户的需求、在谈的、上次聊了什么，写之前就在眼前", "从 App 里拨出的电话，挂断回来提醒你记一笔"]),
    ("home-usedcar", "首页", "今天该做什么，打开就知道",
     "逾期的待办、该收的款、太久没联系的人，首页替你排好顺序；到点推送提醒。",
     ["「今天要做的」最多三件，点圆圈就完成", "「该跟进了」按你设的间隔提醒，A / B / C 客户各不相同", "生日、续期、到期续投，提前出现在提醒里"]),
    ("uc-deal", "交易详情", "每一笔交易，从报价到收齐",
     "意向、成交、未成交，一眼分清；定金、分期、全部收齐，记清楚还差多少。",
     ["印章告诉你现在的状态：洽谈中、部分收款、已结清", "填上佣金或成本，首页直接显示你到手多少", "一键生成报价单 / 成交确认单，发给客户"]),
    ("ins-client", "客户主页", "一个人的全部，在一页里",
     "需求、家人、在谈的、聊过什么，见客户前扫一眼就够。",
     ["姓名旁就是他要什么：买车、业主、重疾……", "按天排好的时间线：电话、聊天、到店、成交", "资料缺什么，一个小胶囊提醒你补"]),
    ("uc-summary", "总结", "一键总结，数据不出手机",
     "本月结果、还没收回的钱、接下来 30 天的关键日子，加上下一步该做什么。",
     ["站在销售的角度写，不报没用的数字", "支持 Apple 智能的 iPhone 在本机生成，不上传任何数据", "有值得高兴的事，它也会替你高兴一下"]),
]

INDUSTRIES = [
    ("car", "新车", "报价车型，落地价一次算清", "客户想要什么车、预算多少，报价时一目了然。",
     [("报价带上牌、车险、精品", "自动算出落地价合计，报价单直接发给客户"),
      ("成交后自动安排", "首保、到车、每年续保，到时间就提醒"),
      ("按意向品牌和预算推荐", "车型库里对得上的，标出「符合需求」")],
     [("car-client", "新车客户主页"), ("car-quote", "新车报价")]),
    ("usedcar", "二手车", "每一台车，谁在谈、压了几天", "车源和客户放在一起看，不再靠脑子记。",
     [("在库天数一眼看到", "压得久的车标橙色，提醒你该降价或主推"),
      ("客户需求自动匹配车源", "预算、车型、车况对得上的，直接推荐"),
      ("一台车卖出", "其他在谈的客户自动标「已售他人」，不会再报错价")],
     [("uc-products", "二手车车源库"), ("uc-deal", "二手车交易详情")]),
    ("realestate", "房产", "房源、买家、业主，连在一起", "出售、出租都能记；谁看过哪套房、谁可能感兴趣，清清楚楚。",
     [("出售 / 出租房源", "租金按月、按年都行，佣金按你的规则自动算"),
      ("买家需求匹配房源", "每套房下面列出「可能感兴趣的客户」，点一下记为意向"),
      ("按套数看成绩", "本月成交几套、到手佣金、在谈预计佣金")],
     [("re-products", "房源库"), ("re-match", "房源详情")]),
    ("insurance", "保险", "一家人的保单，一页看清", "从计划书到出单、续期，每一张保单都在客户身上。",
     [("关联配偶、子女、父母", "一家人谁已投保、还缺什么险种，总结里写得明白"),
      ("续期、犹豫期回访、生日前投保", "按生效日期自动提醒，不错过任何一个节点"),
      ("车险续保对照", "车牌自动整理格式，录入时提示上一张同车保单")],
     [("ins-client", "保险客户主页"), ("ins-entry", "新建保单")]),
    ("finance", "金融", "贷款、理财，各问各的", "需求类型决定该问什么，不多一个字段。",
     [("贷款问资金、用途、征信", "理财问可投资金额、风险偏好、期限"),
      ("产品利率、起投、封闭期", "「复制介绍」一键整理好，直接粘贴给客户"),
      ("理财到期前提醒续投", "收益按你的佣金统计，不把贷款额和理财额混在一起")],
     [("fin-client", "金融客户主页"), ("fin-products", "金融产品库")]),
    ("media", "媒体广告", "按品牌，而不是按人", "一个品牌几位对接人、几个方案，都汇在一个品牌主页里。",
     [("品牌主页", "对接人、在谈方案、签约金额、待收款，一页看完"),
      ("方案分段投放", "每段区域、规模、日期；快结束时，总结提醒你谈续约"),
      ("收入按你的佣金", "签约额是客户的，首页显示的是你自己的收益")],
     [("media-brand", "品牌主页"), ("media-brands", "品牌库")]),
    ("services", "服务 / 项目", "每个项目，从签约到验收", "装修、设计、代运营……项目有自己的主页。",
     [("项目阶段与验收", "工期进度条，按阶段验收、按阶段收款"),
      ("同事一起对接", "加上对接人，项目动态大家都看得到"),
      ("按月 / 按年合同", "到期前提醒续约，已到期未收的款单独列出")],
     [("svc-project", "项目主页"), ("svc-products", "项目列表")]),
    ("wholesale", "批发", "老客户补货，一键再来一单", "常买什么、多久进一次货，App 替你记着。",
     [("照上次下单", "常买的商品和数量，点一下就加进这一单"),
      ("按进货周期提醒补货", "超过他平时的周期，提醒你问问库存"),
      ("账期到了提醒收款", "月结、30 天、60 天，到期自动提醒")],
     [("whs-log", "批发记一笔"), ("whs-client", "批发客户主页")]),
    ("beauty", "美业", "卡项剩几次，到店就知道", "美容、医美、美发、私教……客人一到，信息就在眼前。",
     [("到店一键核销", "疗程卡用一次、储值卡记一笔，剩多少一目了然"),
      ("禁忌过敏醒目提示", "红色标在客户名下，推荐项目时自动避开"),
      ("快用完提醒续卡", "超过护理周期没来，提醒你约回店")],
     [("bty-card", "卡项详情"), ("bty-client", "美业客户主页")]),
    ("other", "其他", "你卖什么，就叫什么", "课程、定制礼盒、设计服务……回答三个问题，App 就换上你的说法。",
     [("你的叫法", "产品叫什么、成交叫什么、客户要记哪几项"),
      ("报价、成交、分期收款", "所有行业通用的一套，统计口径完全一致"),
      ("以后换行业也不怕", "每个行业的数据分开保存，切回来都还在")],
     [("othc-client", "客户主页"), ("oth-deal", "交易详情")]),
]

ICON = {
    "lock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg>',
    "user": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c1.2-3.6 4.2-5.5 7.5-5.5s6.3 1.9 7.5 5.5"/><path d="M3 3l18 18"/></svg>',
    "cloud": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 18.5h10.5a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.6 9.1 4.75 4.75 0 0 0 7 18.5z"/></svg>',
    "restore": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 12a8.5 8.5 0 1 0 2.5-6"/><path d="M3.5 4v4.5H8"/><path d="M12 8v4.5l3 2"/></svg>',
}

APPLE = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M16.37 12.62c-.02-2.2 1.8-3.27 1.88-3.32-1.03-1.5-2.62-1.7-3.19-1.73-1.36-.14-2.65.8-3.34.8-.69 0-1.75-.78-2.88-.76-1.48.02-2.85.86-3.61 2.19-1.54 2.67-.39 6.62 1.11 8.79.73 1.06 1.6 2.25 2.74 2.21 1.1-.04 1.52-.71 2.85-.71 1.33 0 1.71.71 2.87.69 1.19-.02 1.94-1.08 2.66-2.15.84-1.23 1.19-2.42 1.21-2.48-.03-.01-2.32-.89-2.34-3.53zM14.18 6.15c.6-.73 1.01-1.75.9-2.76-.87.04-1.92.58-2.55 1.31-.56.65-1.05 1.68-.92 2.67.97.08 1.96-.49 2.57-1.22z"/></svg>'

feature_html = "\n".join(f'''
      <div class="feature reveal">
        <div class="feature-text">
          <div class="kicker">{k}</div>
          <h3>{h}</h3>
          <p>{p}</p>
          <ul>{"".join(f"<li>{x}</li>" for x in lis)}</ul>
        </div>
        {phone(n, k)}
      </div>''' for n, k, h, p, lis in FEATURES)

tabs_html = "\n".join(
    f'<button class="tab" role="tab" id="tab-{i}" aria-controls="panel-{i}" aria-selected="{"true" if j == 0 else "false"}">{name}</button>'
    for j, (i, name, *_rest) in enumerate(INDUSTRIES))

panels_html = "\n".join(f'''
      <div class="panel{" active" if j == 0 else ""}" role="tabpanel" id="panel-{i}" aria-labelledby="tab-{i}">
        <div class="panel-text">
          <div class="kicker">{name}</div>
          <h3>{h}</h3>
          <p class="sub">{sub}</p>
          <ul>{"".join(f"<li><i>{n+1:02d}</i><div><b>{b}</b><span>{s}</span></div></li>" for n, (b, s) in enumerate(pts))}</ul>
        </div>
        <div class="panel-phones">{"".join(phone(sn, f"{name} · {alt}") for sn, alt in shots)}</div>
      </div>''' for j, (i, name, h, sub, pts, shots) in enumerate(INDUSTRIES))

tpl = (SRC / "index.template.html").read_text()
html = (tpl.replace("{{FEATURES}}", feature_html)
           .replace("{{TABS}}", tabs_html)
           .replace("{{PANELS}}", panels_html)
           .replace("{{HERO1}}", phone("re-home", "MemoPoint 首页", "p1", eager=True))
           .replace("{{HERO2}}", phone("ins-client", "客户主页", "p2", eager=True))
           .replace("{{APPLE}}", APPLE))
for k, v in ICON.items():
    html = html.replace("{{ICON_%s}}" % k, v)
assert "{{" not in html, re.findall(r"\{\{\w+\}\}", html)
(ROOT / "index.html").write_text(html)

PAGES = {"privacy": "隐私政策", "terms": "使用条款", "support": "支持与反馈"}
page_tpl = (SRC / "page.template.html").read_text()
for name, title in PAGES.items():
    body = (SRC / f"{name}.body.html").read_text().replace("{{EMAIL}}", EMAIL)
    (ROOT / f"{name}.html").write_text(page_tpl.replace("{{TITLE}}", title).replace("{{BODY}}", body.rstrip()))
print("built index + " + ", ".join(PAGES))
