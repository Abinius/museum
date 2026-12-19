"""
把 deadscripts/app/*.json 的异构 schema 归一为 museum 统一 schema。

用法（在 museum/ 下）：
    python -I build/normalize.py

输出：data/{script}.json，结构：
    {meta:{script,font,count,axes[],version}, items:[{glyph,cp,id,name,reading,gloss,tags,ext}], index:{...}}
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEAD = os.path.normpath(os.path.join(ROOT, "..", "deadscripts", "app"))
OUT = os.path.join(ROOT, "data")


def load(name):
    p = os.path.join(DEAD, name)
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(script, items, meta_extra=None, words=None):
    meta = {"script": script, "count": len(items)}
    if meta_extra:
        meta.update(meta_extra)
    out = {"meta": meta, "items": items}
    if words is not None:
        out["words"] = words
    p = os.path.join(OUT, script + ".json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"  {script}: {len(items)} items" + (f", {len(words)} words" if words else "") + f" -> {p}")


def item(glyph="", cp="", id="", name="", translit="", ipa="", values=None,
         gloss="", tags=None, ext=None):
    return {
        "glyph": glyph, "cp": cp, "id": id, "name": name,
        "reading": {"translit": translit, "ipa": ipa, "values": values or []},
        "gloss": gloss, "tags": tags or [], "ext": ext or {},
    }


# ---------- 埃及圣书体 ----------
CATZH = {
    "Parts Of The Human Body": "身体部位", "Man And His Occupations": "男人与职业",
    "Birds": "鸟类", "Parts Of Mammals": "哺乳动物部位", "Buildings, Parts Of Buildings, Etc": "建筑部件",
    "Crowns, Dress, Staves, Etc": "王冠服饰权杖", "Trees And Plants": "树木植物", "Sky, Earth, Water": "天地水",
    "Agriculture, Crafts, And Professions": "农工百业", "Rope, Fiber, Baskets, Bags, Etc": "绳索筐袋",
    "Warfare, Hunting, Butchery": "战争狩猎", "Mammals": "哺乳动物", "Vessels Of Stone And Earthenware": "石陶器皿",
    "Unclassified": "未分类", "Temple Furniture And Sacred Emblems": "神庙圣徽", "Anthropomorphic Deities": "人形神祇",
    "Amphibious Animals, Reptiles, Etc": "两栖爬行", "Strokes": "笔画", "Ships And Parts Of Ships": "船只部件",
    "Writings, Games, Music": "书写游艺", "Parts Of Birds": "鸟类部位", "Fish And Parts Of Fish": "鱼类部位",
    "Tall Narrow Signs": "高窄符号", "Woman And Her Occupations": "女人与职业",
    "Invertebrates And Lesser Animals": "无脊椎小动物", "Domestic And Funerary Furniture": "家居丧葬",
    "Low Narrow Signs": "低窄符号", "Low Broad Signs": "低阔符号",
}


def norm_egyptian():
    d = load("egyptian.json")
    if not d:
        return
    items = []
    for s in d.get("signs", []):
        cat = s.get("cat") or ""
        en = re.sub(r"^[A-Za-z]+\.\s*", "", cat).strip().rstrip(".")
        tags = [CATZH.get(en, en)] if en else []
        items.append(item(
            glyph=s.get("g", ""), cp=s.get("cp", ""), id=s.get("gd", ""),
            name=s.get("name", ""), gloss=s.get("desc", ""),
            tags=tags,
            ext={"sem": s.get("sem", ""), "cat": cat},
        ))
    save("egyptian", items, {"font": "NotoSansEgyptian", "version": "2026.12.18"})


# ---------- 楔形文字 ----------
def norm_cuneiform():
    d = load("cuneiform.json")
    if not d:
        return
    items = []
    for s in d.get("signs", []):
        vals = s.get("vals", [])
        items.append(item(
            glyph=s.get("g", ""), cp=s.get("cp", ""), id="",
            name=s.get("name", ""),
            values=vals[:8],
            gloss=vals[0] if vals else "",
            tags=["合体" if s.get("compound") else "单符"],
            ext={"compound": bool(s.get("compound"))},
        ))
    save("cuneiform", items, {"font": "NotoSansCuneiform", "version": "2026.12.18"})


# ---------- 八思巴 ----------
def phagspa_class(t: str) -> str:
    if not t:
        return "符号"
    c = t[0]
    if c in "aeiou":
        return "元音"
    if t.startswith("h") or c == "h":
        return "喉音"
    if c in "kgŋ":
        return "舌根音"
    if c in "cjy":
        return "舌面音"
    if c in "tdn":
        return "舌尖音"
    if c in "pbm":
        return "双唇音"
    if c in "sz":
        return "齿音"
    if c in "rl":
        return "流音"
    if c in "wv":
        return "半元音"
    return "其他"


def norm_phagspa():
    d = load("phagspa.json")
    if not d:
        return
    items = []
    for l in d.get("letters", []):
        items.append(item(
            glyph=l.get("g", ""), cp=l.get("cp", ""), id=l.get("cp", ""),
            translit=l.get("t", ""), ipa=l.get("ipa", ""),
            gloss=l.get("note", ""),
            tags=[phagspa_class(l.get("t", ""))],
        ))
    save("phagspa", items, {"font": "NotoSansPhagsPa", "version": "2026.12.18"})


# ---------- 回鹘 ----------
# 上游字母落在 U+10F30–10F43（粟特区块），字与码位不一致；NotoSerifOldUyghur 的规范码位是
# U+10F70–10F81（GIMEL-HETH 同形、无独立 Dotted Heth/Ž），按字母名映射。
UYGHUR_CANON = {
    "Aleph": 0x10F70, "Beth": 0x10F71, "Gimel": 0x10F72, "Heth": 0x10F72,
    "Waw": 0x10F73, "Zayin": 0x10F74, "Dotted Zayin": 0x10F75, "Dotted Heth": 0x10F75,
    "Yodh": 0x10F76, "Kaph": 0x10F77, "Lamedh": 0x10F78, "Lesh (hooked resh)": 0x10F81,
    "Mem": 0x10F79, "Nun": 0x10F7A, "Samekh": 0x10F7B, "Pe": 0x10F7C, "Sadhe": 0x10F7D,
    "Resh": 0x10F7E, "Shin": 0x10F7F, "Double-dotted Shin": 0x10F7F, "Taw": 0x10F80,
}
# 回鹘文数字以词书写（üč=三），无数字码位；区块余下是附标与标点
UYGHUR_MARKS = [
    (0x10F82, "Combining Dot Above", "·上加点", "辅音加点", "词首中 n 等加单点"),
    (0x10F83, "Combining Dot Below", "·下加点", "辅音加点", ""),
    (0x10F84, "Combining Two Dots Above", "·上双点", "辅音加点", "ng 写作 nun+双点上"),
    (0x10F85, "Combining Two Dots Below", "·下双点", "辅音加点", ""),
    (0x10F86, "Punctuation Bar", "竖线", "标点", "词/句分隔"),
    (0x10F87, "Punctuation Two Bars", "双竖线", "标点", "句/段分隔"),
    (0x10F88, "Punctuation Two Dots", "双点", "标点", "分句"),
    (0x10F89, "Punctuation Four Dots", "四点", "标点", "句末/段末"),
]


def norm_uyghur():
    d = load("uyghur.json")
    if not d:
        return
    items = []
    for l in d.get("letters", []):
        name = l.get("name", "") or ""
        cp = UYGHUR_CANON.get(name) or ord(l["g"][0])
        items.append(item(
            glyph=chr(cp), cp=format(cp, "X"), id=name,
            translit=l.get("t", ""), ipa=l.get("ipa", ""),
            gloss=l.get("note", "").replace("—", ""),
            tags=["元音载体" if "Aleph" in name or "Waw" in name else "辅音字母"],
        ))
    for cp, name, zh, tag, gloss in UYGHUR_MARKS:
        items.append(item(glyph=chr(cp), cp=format(cp, "X"), id=name, name=zh, gloss=gloss, tags=[tag]))
    words = [{"no": n, "seq": w["seq"], "zh": w.get("zh", ""), "tr": w.get("tr", ""),
              "cat": w.get("lang", ""), "ref": w.get("src", "")}
             for n, w in enumerate(d.get("words", []), 1) if w.get("seq")]
    save("uyghur", items, {"font": "NotoSerifOldUyghur", "version": "2026.12.19"}, words)


# ---------- 契丹小字 ----------
def norm_khitan():
    d = load("khitan.json")
    if not d:
        return
    items = []
    for c in d.get("chars", []):
        read = c.get("read", {}) or {}
        duiyin = c.get("duiyin", "") or ""
        vals = [v for v in read.values() if isinstance(v, str) and v]
        items.append(item(
            glyph=c.get("g", ""), cp=re.sub(r"^U\+", "", c.get("cp", "")),
            id=("Kane " + str(c["kane"])) if c.get("kane") else "",
            name=c.get("def", ""),
            values=vals,
            translit=duiyin,
            gloss=c.get("def", ""),
            tags=[{"sem": "语义", "phon": "语音", "un": "未释读"}.get(c.get("type", ""), c.get("type", ""))],
            ext={"kane": c.get("kane", ""), "type": c.get("type", ""), "mean": c.get("mean", [])},
        ))
    # 词组：上游 ids 是 Kane 号；291/356 个成分能按 kane 直接命中，余下按字形反查
    chars = d.get("chars", [])
    by_g = {}
    for c in chars:
        by_g.setdefault(c.get("g", ""), []).append(c)
    by_kane = {c.get("kane"): c for c in chars if c.get("kane")}
    words, seqs = [], {}
    for n, w in enumerate(d.get("words", []), 1):
        if not w.get("seq"):
            continue
        word = {"no": n, "seq": w["seq"], "zh": w.get("zh", ""), "tr": w.get("tr", ""),
                "cat": w.get("lang", ""), "ref": w.get("ref", ""), "ids": []}
        seq = list(w["seq"])
        kane_ids = list(w.get("ids") or []) + [None] * len(seq)   # 碑文整行无 ids，按字形反查
        for kid, g in zip(kane_ids, seq):
            c = by_kane.get(kid) or (by_g[g][0] if g in by_g else None)
            if c is None:
                word["ids"].append("")   # 占位保持与 seq 对齐
                continue
            word["ids"].append(re.sub(r"^U\+", "", c.get("cp", "")))   # 详情页键 = 码位
            rec = {"seq": w["seq"], "zh": w.get("zh", ""), "no": n}
            seqs.setdefault(id(c), []).append(rec)
        words.append(word)
    for c in chars:
        iw = seqs.get(id(c))
        if iw:
            ext = next(i["ext"] for i in items if i["ext"].get("kane") == c.get("kane") and i["glyph"] == c.get("g", ""))
            ext["in_words"] = iw
    save("khitan", items, {"font": "KhitanSmallLinear", "version": "2026.12.19"}, words)


# ---------- 粟特 / 旧粟特 ----------
# U+10F00–10F26 / U+10F30–10F59 字母名 → 转写/IPA（Unicode 官方名 + 通用转写）
SOGDIAN_LETTERS = {
    "ALEPH": "ʾ", "BETH": "b", "GIMEL": "g", "HE": "h", "WAW": "w", "ZAYIN": "z",
    "HETH": "ḥ", "TETH": "ṭ", "YODH": "y", "KAPH": "k", "LAMEDH": "l", "MEM": "m",
    "NUN": "n", "SAMEKH": "s", "AYIN": "ʿ", "PE": "p", "TSADE": "ṣ", "QOPH": "q",
    "RESH": "r", "RESH-AYIN": "r", "SHIN": "š", "TAW": "t",
}
SOGDIAN_VOWEL = {"ALEPH", "HE", "WAW", "YODH", "AYIN"}

# 高频粟特词（转写 / 中文义 / 词类），字形按字母拼合
SOGDIAN_WORDS = [
    # 天地自然
    ("ʾsmʾn", "天、天空", "名"),
    ("zm", "地、土地", "名"),
    ("ʾp", "水", "名"),
    ("xwr", "日、太阳", "名"),
    ("mʾx", "月", "名"),
    ("xšwn", "夜", "名"),
    ("rwc", "日、白昼", "名"),
    ("sʾl", "年", "名"),
    ("wʾt", "风", "名"),
    ("ʾwr", "火", "名"),
    ("kwp", "山", "名"),
    ("nʾf", "河", "名"),
    # 人
    ("mrt", "人、男子", "名"),
    ("zyn", "女", "名"),
    ("pwcr", "子", "名"),
    ("dwxt", "女儿", "名"),
    ("pδ", "父", "名"),
    ("mʾt", "母", "名"),
    ("brʾt", "兄弟", "名"),
    ("xwʾhr", "姐妹", "名"),
    ("npδ", "儿子", "名"),
    ("xšwʾn", "王、君", "名"),
    ("xwʾr", "奴隶", "名"),
    ("ʾzʾt", "自由人", "名"),
    ("wʾδ", "风、气", "名"),
    # 身体
    ("sʾr", "头", "名"),
    ("cšm", "眼", "名"),
    ("gwš", "耳", "名"),
    ("wzn", "鼻", "名"),
    ("ʾzwh", "舌", "名"),
    ("dndʾn", "齿", "名"),
    ("dst", "手", "名"),
    ("pʾδ", "足", "名"),
    ("dyl", "心", "名"),
    # 动物
    ("ʾsp", "马", "名"),
    ("gʾw", "牛", "名"),
    ("pwš", "羊", "名"),
    ("sʾg", "犬", "名"),
    ("wyr", "野猪", "名"),
    ("xwr", "驴", "名"),
    # 食物
    ("nʾm", "面包", "名"),
    ("pw", "水、饮料", "名"),
    ("šyr", "乳", "名"),
    ("mδw", "蜜", "名"),
    ("ʾngwr", "葡萄", "名"),
    # 服饰
    ("prw", "衣", "名"),
    ("kmwr", "冠、帽", "名"),
    # 数量
    ("ʾyw", "一", "数"),
    ("δw", "二", "数"),
    ("šwy", "三", "数"),
    ("čtwʾr", "四", "数"),
    ("pnč", "五", "数"),
    ("wš", "六", "数"),
    ("ʾft", "七", "数"),
    ("ʾšt", "八", "数"),
    ("nw", "九", "数"),
    ("dʾs", "十", "数"),
    ("wyst", "二十", "数"),
    ("sʾt", "百", "数"),
    # 色彩
    ("spyd", "白", "形"),
    ("syʾw", "黑", "形"),
    ("swxwr", "赤", "形"),
    ("zrδ", "黄", "形"),
    ("ʾxšyn", "青、蓝", "形"),
    # 动词
    ("xwʾr", "吃", "动"),
    ("xwʾšt", "饮", "动"),
    ("pys", "写", "动"),
    ("xwʾn", "读", "动"),
    ("δʾr", "持、有", "动"),
    ("kyn", "做", "动"),
    ("rʾz", "统治", "动"),
    ("mrd", "死", "动"),
    ("zyw", "活", "动"),
    # 形容词
    ("wʾx", "好", "形"),
    ("γʾn", "恶", "形"),
    ("wrz", "大", "形"),
    ("kʾt", "小", "形"),
    ("nwy", "新", "形"),
    ("kwšn", "古", "形"),
    # 代词/介词
    ("ʾzw", "我", "代"),
    ("tw", "汝", "代"),
    ("xw", "彼", "代"),
    ("mʾ", "我等", "代"),
    ("pr", "于", "介"),
    ("ʾw", "向", "介"),
    ("ʾz", "从", "介"),
    # 宗教
    ("δyw", "神", "名"),
    ("βγ", "神、主", "名"),
    ("ʾhwr", "神（阿胡拉）", "名"),
    ("nʾm", "名", "名"),
    # 商业
    ("ʾs", "是", "动"),
    ("xwr", "买", "动"),
    ("prx", "卖", "动"),
    ("γrβ", "取", "动"),
    ("δʾδ", "给", "动"),
    ("ʾrg", "价", "名"),
    # 方位
    ("šyʾw", "左", "名"),
    ("dšn", "右", "名"),
    ("ʾpr", "上", "名"),
    ("ʾδr", "下", "名"),
    # 文书
    ("nʾm", "字、词", "名"),
    ("pys", "书信", "名"),
    ("mwr", "印", "名"),
    # 其他
    ("kʾl", "全、皆", "形"),
    ("kw", "何", "代"),
    ("čy", "何、什么", "代"),
]


def norm_sogdian(script, fname):
    d = load(fname)
    if not d:
        return
    items = []
    by_tr = {}   # 转写 → 字形
    for l in d.get("letters", []):
        name = (l.get("name", "") or "").strip()
        word = name.split()[-1] if name else ""
        tr = SOGDIAN_LETTERS.get(word, l.get("t", "") or "")
        tag = "元音载体" if word in SOGDIAN_VOWEL else "辅音字母"
        g = l.get("g", "")
        if tr:
            by_tr[tr] = g
        items.append(item(
            glyph=g, cp=re.sub(r"^U\+", "", l.get("cp", "")),
            id=name, name=word or name,
            translit=tr, ipa=l.get("ipa", ""),
            gloss=l.get("note", ""),
            tags=[tag],
        ))
    # 词组转写标准化：非标准字符 → 字母表标准转写
    TR_MAP = {
        'x': 'ḥ',  # HETH
        'c': 'k',  # KAPH
        'd': 't',  # TAW
        'f': 'p',  # PE
        'č': 'k',  # KAPH
        'β': 'b',  # BETH
        'γ': 'g',  # GIMEL
        'δ': 't',  # TAW
        'ʾ': 'ʾ',  # ALEPH
    }
    # 词组：转写逐字母映射为字形串
    words = []
    for n, (tr, zh, cat) in enumerate(SOGDIAN_WORDS, 1):
        seq = "".join(by_tr.get(TR_MAP.get(c, c), c) for c in tr)
        words.append({"no": n, "seq": seq, "zh": zh, "tr": tr, "cat": cat, "ref": ""})
    save(script, items, {"font": "NotoSansSogdian", "version": "2026.12.19"}, words)


def main():
    os.makedirs(OUT, exist_ok=True)
    norm_egyptian()
    norm_cuneiform()
    norm_phagspa()
    norm_uyghur()
    norm_khitan()
    norm_sogdian("sogdian", "sogdian.json")
    print("done")


if __name__ == "__main__":
    main()
