# -*- coding: utf-8 -*-
"""掌中珠 PHP 版全站 E2E：门户 + 七馆 / 检索 / 标签弹窗 / 详情 / 汉堡 / FAQ / 豆腐块 / 零控制台错误

用法: python3 tests/e2e.py [BASE]   # BASE 默认 http://127.0.0.1:8091/
"""
import json
import sys
from urllib.parse import quote
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")  # 字形含 astral 码位，GBK 控制台会崩

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8091/").rstrip("/") + "/"
SCRIPTS = [
    ("egyptian", "圣书体", "NotoSansEgyptian"),
    ("cuneiform", "楔形文字", "NotoSansCuneiform"),
    ("phagspa", "八思巴", "NotoSansPhagsPa"),
    ("uyghur", "回鹘", "NotoSerifOldUyghur"),
    ("khitan", "契丹小字", "KhitanSmallLinear"),
    ("jurchen", "女真文", "Jurchen"),
    ("sogdian", "粟特文", "NotoSansSogdian"),
]
WORDS = {"phagspa": "一東", "jurchen": "天晴", "khitan": "第八", "uyghur": "福乐智慧", "sogdian": "天"}

results, errors = [], []
def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if detail and not ok else ""))

TOFU_JS = """
(args) => {
  const { fam, text } = args;
  const bits = (ch) => {
    const c = document.createElement('canvas');
    c.width = c.height = 64;
    const ctx = c.getContext('2d');
    ctx.font = "48px " + fam;
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#000';
    ctx.fillText(ch, 8, 52);
    const d = ctx.getImageData(0, 0, 64, 64).data;
    const a = []; let n = 0;
    for (let i = 3; i < d.length; i += 4) { a.push(d[i]); if (d[i] > 0) n++; }
    return { a: a.join(','), n: n };
  };
  const blank = bits('');
  const probe = bits('\\u{10FFF0}');   // 未分配码位 → .notdef 豆腐位图
  const target = bits(text);
  if (target.n <= blank.n * 1.02) return 'blank';
  if (probe.n > 0 && target.a === probe.a) return 'tofu';  // 位图与豆腐完全一致才判豆腐
  return 'ok';
}
"""

def tofu_on_page(pg, selector, fam_attr="data-script", limit=24):
    fams = dict((s, f) for s, _, f in SCRIPTS)
    fams.update({"tangut": "TangutMVP", "nyushu": "NyushuSerif"})
    els = pg.eval_on_selector_all(selector, "els=>els.slice(0,%d).map(e=>({t:e.textContent.trim(),f:e.getAttribute('%s')}))" % (limit, fam_attr))
    bad = []
    for e in els:
        fam = fams.get(e["f"], [e["f"]])
        if isinstance(fam, str):
            fam = [fam]
        r = pg.evaluate(TOFU_JS, {"fam": ",".join("'" + f + "'" for f in fam), "text": e["t"]})
        if r != "ok":
            bad.append((e["t"], r))
    return bad

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    pg.on("response", lambda r: errors.append("404res: " + r.url) if r.status >= 400 else None)

    # ===== 门户 =====
    pg.on("console", lambda m: errors.append("portal: " + m.text) if m.type == "error" else None)
    pg.goto(BASE, wait_until="networkidle"); pg.wait_for_timeout(800)
    check("门户-HTTP200标题", "掌中珠" in pg.title())
    wings = pg.locator(".wing")
    check("门户-七馆+两姊妹馆", wings.count() == 9, wings.count())
    order = [pg.locator(".wing h2").nth(i).text_content() for i in range(7)]
    check("门户-馆序", order == [zh for _, zh, _ in SCRIPTS], order)
    check("门户-姊妹馆外链", pg.locator(".wing .ext-mark").count() == 2)
    check("门户-统计胶囊", pg.locator(".hero-stats b").count() == 1)
    # FAQ 手风琴互斥
    check("门户-FAQ10条", pg.locator(".faq details").count() == 10)
    check("门户-FAQ首条默认展开", pg.locator(".faq details").first.get_attribute("open") is not None)
    pg.locator(".faq details").nth(3).locator("summary").click(); pg.wait_for_timeout(120)
    opened = pg.evaluate("()=>[...document.querySelectorAll('.faq details[open]')].length")
    check("门户-FAQ互斥(点开一个其余折叠)", opened == 1, opened)
    pg.locator(".faq details[open] summary").click(); pg.wait_for_timeout(120)
    check("门户-FAQ可折叠", pg.evaluate("()=>document.querySelectorAll('.faq details[open]').length") == 0)
    # 桌面：topnav 可见，汉堡隐藏
    check("门户-桌面topnav", pg.eval_on_selector(".topnav", "el=>getComputedStyle(el).display") != "none")
    check("门户-桌面汉堡隐藏", pg.eval_on_selector("#navBurger", "el=>getComputedStyle(el).display") == "none")
    # 豆腐块：七馆真字形
    pg.evaluate("()=>document.fonts.ready"); pg.wait_for_timeout(800)
    bad = tofu_on_page(pg, ".wing-glyph")
    check("门户-七馆字形无豆腐", not bad, bad)
    check("门户-无控制台错误", not errors, errors[:3])

    # ===== 汉堡全屏菜单（窄屏） =====
    pg.set_viewport_size({"width": 460, "height": 820})
    check("门户-窄屏topnav隐藏", pg.eval_on_selector(".topnav", "el=>getComputedStyle(el).display") == "none")
    check("门户-窄屏汉堡显示", pg.eval_on_selector("#navBurger", "el=>getComputedStyle(el).display") != "none")
    pg.click("#navBurger")
    check("汉堡-全屏弹层打开", pg.eval_on_selector("#navOverlay", "el=>!el.hidden && getComputedStyle(el).position") == "fixed")
    links = pg.eval_on_selector_all(".nav-full a", "els=>els.map(e=>e.textContent.trim())")
    check("汉堡-菜单10项居中布局", len(links) == 10 and pg.eval_on_selector(".nav-full", "el=>getComputedStyle(el).alignItems") == "center", links)
    pg.click(".nav-full a >> nth=2"); pg.wait_for_load_state("networkidle")
    check("汉堡-点击菜单跳馆页", pg.url.rstrip("/").endswith("/cuneiform/") or "cuneiform" in pg.url)
    pg.click("#navBurger"); pg.keyboard.press("Escape"); pg.wait_for_timeout(100)
    check("汉堡-Esc关闭", pg.eval_on_selector("#navOverlay", "el=>el.hidden"))
    pg.set_viewport_size({"width": 1280, "height": 900})

    # ===== 七馆逐馆 =====
    for i, (s, zh, fam) in enumerate(SCRIPTS):
        tag = "馆-" + s
        pg.on("console", lambda m, s=s: errors.append(s + ": " + m.text) if m.type == "error" else None)
        r = pg.goto(BASE + s + "/", wait_until="networkidle")
        check(tag + "-HTTP200", r.status == 200, r.status)
        check(tag + "-H1", zh in (pg.text_content(".hall-head h1") or ""))
        # 搜索框 + SVG 图标按钮
        check(tag + "-搜索图标按钮", pg.eval_on_selector(".btn-icon", "el=>!!el.querySelector('svg')&&el.getAttribute('aria-label')==='搜索'"))
        # 标签单行 + 更多弹窗
        has_bar = pg.locator(".catbar").count() == 1
        if has_bar:
            check(tag + "-标签单行nowrap", pg.eval_on_selector(".catbar", "el=>getComputedStyle(el).flexWrap") == "nowrap")
            if pg.locator("#tagMore").count():
                hidden = pg.eval_on_selector("#tagMore", "el=>el.hidden")
                if hidden:
                    check(tag + "-标签全放下时更多自动隐藏", True)
                else:
                    check(tag + "-更多在行内", pg.eval_on_selector("#tagMore", "el=>{const r=el.getBoundingClientRect(),p=el.parentElement.getBoundingClientRect();return !el.hidden&&r.right<=p.right+1&&r.left>=p.left-1}"))
                    pg.click("#tagMore")
                    check(tag + "-更多弹窗居中", pg.eval_on_selector(".tag-modal-box", "el=>{const b=el.getBoundingClientRect();return Math.abs((b.left+b.right)/2-innerWidth/2)<3&&Math.abs((b.top+b.bottom)/2-innerHeight/2)<3}"))
                    check(tag + "-弹窗可滑动", pg.eval_on_selector(".tag-modal-list", "el=>{el.scrollTop=99999;return el.scrollTop>0}"))
                    pg.keyboard.press("Escape"); pg.wait_for_timeout(80)
                    check(tag + "-弹窗Esc关闭", pg.eval_on_selector("#tagModal", "el=>el.hidden"))
        # 字体就绪 + 卡片豆腐块
        pg.evaluate("()=>document.fonts.ready"); pg.wait_for_timeout(600)
        fl = [fam] if isinstance(fam, str) else fam
        check(tag + "-字体已加载", pg.evaluate("fl=>fl.some(f=>document.fonts.check(\"48px '\"+f+\"'\"))", fl))
        total = pg.locator(".card").count()
        check(tag + "-卡片有数据", total > 0, total)
        bad = tofu_on_page(pg, ".card .g")
        check(tag + "-卡片无豆腐", not bad, bad[:4])
        # 计数行
        cnt = pg.text_content(".count") or ""
        check(tag + "-计数行", ("/" in cnt) and cnt.strip().split("/")[0].strip().isdigit(), cnt)
        # 词条区（蒙古字韵 / 女真译语）
        if s in WORDS:
            wc = pg.locator(".words .word-card")
            wlabel = pg.text_content(".words .seclabel", timeout=15000) or ""
            check(tag + "-词条区", wc.count() > 0, wc.count())
            check(tag + "-词条有字头", pg.eval_on_selector(".words .word-card .g", "el=>el.textContent.trim().length>0"))
            wp_total = int("".join(c for c in wlabel if c.isdigit()) or 0)
            check(tag + "-词条数在标题", wp_total > 30, wlabel)
            if wp_total > 96:
                check(tag + "-词条分页器", pg.locator("#words .pager").count() == 1)
                check(tag + "-词条每页条数", wc.count() == 96, wc.count())
                href = pg.eval_on_selector("#words .pager a[rel=next]", "el=>el.getAttribute('href')")
                pg.goto(BASE + s + "/" + href.split("#")[0] + "#words", wait_until="networkidle")
                check(tag + "-词条翻页", "wp=2" in pg.url and "#words" in pg.url
                      and pg.locator("#words .pager .pg.on").text_content().strip() == "2")
                pg.goto(BASE + s + "/", wait_until="networkidle")
            pg.fill("#q", WORDS[s]); pg.press("#q", "Enter"); pg.wait_for_load_state("networkidle")
            check(tag + "-词条检索", pg.locator(".words .word-card").count() > 0)
            pg.fill("#q", ""); pg.press("#q", "Enter"); pg.wait_for_load_state("networkidle")
        # 长列表分页
        total = int((pg.text_content(".count") or "0 /").split("/")[0].strip() or 0)
        if total > 120:
            check(tag + "-分页器", pg.locator("#items .pager").count() == 1)
            check(tag + "-分页当前页", pg.locator("#items .pager .pg.on").text_content().strip() == "1")
            check(tag + "-首页每页条数", pg.locator("#items .card").count() == 120)
            pg.click("#items .pager a[rel=next]"); pg.wait_for_load_state("networkidle")
            check(tag + "-翻页", "p=2" in pg.url and pg.locator("#items .pager .pg.on").text_content().strip() == "2")
            check(tag + "-翻页标题带页码", "第2页" in pg.title(), pg.title())
            check(tag + "-翻页锚点回到列表", "#items" in pg.url)
            pg.goto(BASE + s + "/?p=999", wait_until="networkidle")
            n_pg = pg.locator("#items .pager .pg").count()
            check(tag + "-越界页钳到末页", n_pg > 0 and pg.locator("#items .pager .pg.on").count() == 1 and not pg.locator("#items .pager a[rel=next]").count())
            pg.goto(BASE + s + "/", wait_until="networkidle")
        # 检索
        if total > 3:
            pg.goto(BASE + s + "/?q=%23%23%23", wait_until="networkidle")
            check(tag + "-乱码检索为空", pg.locator(".empty").count() == 1)
            pg.goto(BASE + s + "/", wait_until="networkidle")
        # 标签筛选 URL 直达
        if pg.locator(".catbar .cpill").count() > 2:
            href = pg.eval_on_selector(".catbar .cpill >> nth=2", "el=>el.getAttribute('href')")
            pg.goto(BASE.lstrip("/") and href if href.startswith("http") else BASE[:-1] + href, wait_until="networkidle")
            check(tag + "-标签筛选生效", pg.eval_on_selector(".catbar .cpill.on", "el=>el!==null") and (pg.locator(".card").count() > 0))
            pg.goto(BASE + s + "/", wait_until="networkidle")
        # 详情页
        if total:
            pg.click(".card >> nth=0"); pg.wait_for_load_state("networkidle")
            check(tag + "-详情大字形", pg.eval_on_selector(".detail .big", "el=>el&&el.textContent.trim().length>0"))
            check(tag + "-详情字段表", pg.locator(".detail .dl dd").count() >= 1)
            check(tag + "-详情上下字导航", pg.locator(".stepper a").count() >= 1)
        # 楔形语义层：英文检索 / 英文释义 / 合体词
        if s == "cuneiform":
            pg.goto(BASE + s + "/", wait_until="networkidle")
            pg.fill("#q", "king"); pg.press("#q", "Enter"); pg.wait_for_load_state("networkidle")
            check(tag + "-英文检索", pg.locator(".card").count() > 0)
            pg.goto(BASE + s + "/c/12217/", wait_until="networkidle")
            check(tag + "-详情英文释义", "king" in (pg.text_content(".detail .dl") or ""))
            pg.goto(BASE + s + "/c/12000/", wait_until="networkidle")
            check(tag + "-详情合体词", "所在词" in (pg.text_content(".detail .dl") or ""))
        # 契丹：词组成分 ↔ 单字「所在词」双向回链（235 = 18C23，只属「第八」一词）
        if s == "khitan":
            pg.goto(BASE + s + "/?q=" + quote("第八"), wait_until="networkidle")
            check(tag + "-词组成分链接", pg.locator("#words .word-card .desc a").count() == 3)
            link = pg.eval_on_selector("#words .word-card .desc a >> nth=1", "el=>el.getAttribute('href')")
            pg.goto(BASE + s + "/c/18C23/", wait_until="networkidle")
            back = pg.eval_on_selector(".detail .dl a", "el=>el.getAttribute('href')")
            check(tag + "-字详情所在词", back and "q=" in back and "#w1" in back, back)
            pg.goto(BASE[:-1] + back, wait_until="networkidle")
            check(tag + "-回链落词条卡", pg.locator("#words .word-card#w1").count() == 1
                  and pg.locator("#words .word-card").count() == 1)
            pg.goto(BASE[:-1] + link, wait_until="networkidle")
            check(tag + "-词组跳字", pg.url.endswith(link) and pg.locator(".detail .big").count() == 1)

    # ===== 附带页面 =====
    for path, key in [("about", "关于"), ("compare", "对照"), ("sitemap.xml", "sitemap")]:
        r = pg.goto(BASE + path, wait_until="domcontentloaded")
        check("页面-" + key, r.status == 200 and len(pg.content()) > 500, r.status)
    n_err_before = len(errors)
    r = pg.goto(BASE + "nonexist/", wait_until="domcontentloaded")
    check("页面-404", r.status == 404, r.status)
    del errors[n_err_before:]   # 404 测试页自身的资源错误不算全站错误
    r = pg.goto(BASE, wait_until="networkidle")

    check("全站-零控制台错误", not errors, errors[:5])

fails = [x for x in results if not x[1]]
print("\n== %d/%d passed ==" % (len(results) - len(fails), len(results)))
if errors:
    print("console errors:", json.dumps(errors[:10], ensure_ascii=False))
sys.exit(1 if fails else 0)
