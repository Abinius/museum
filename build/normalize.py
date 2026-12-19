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
def norm_uyghur():
    d = load("uyghur.json")
    if not d:
        return
    items = []
    for l in d.get("letters", []):
        name = l.get("name", "") or ""
        tag = "元音载体" if ("Aleph" in name or "元音" in (l.get("note") or "")) else "辅音字母"
        cp = (l.get("cp") or "").lstrip("U+")
        if not cp and l.get("g"):
            cp = format(ord(l["g"][0]), "X")
        items.append(item(
            glyph=l.get("g", ""), cp=cp, id=name,
            translit=l.get("t", ""), ipa=l.get("ipa", ""),
            gloss=l.get("note", ""),
            tags=[tag],
        ))
    save("uyghur", items, {"font": "NotoSerifOldUyghur", "version": "2026.12.18"})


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
    "RESH": "r", "SHIN": "š", "TAW": "t",
}
SOGDIAN_VOWEL = {"ALEPH", "HE", "WAW", "YODH", "AYIN"}


def norm_sogdian(script, fname):
    d = load(fname)
    if not d:
        return
    items = []
    for l in d.get("letters", []):
        name = (l.get("name", "") or "").strip()
        word = name.split()[-1] if name else ""
        tr = SOGDIAN_LETTERS.get(word, l.get("t", "") or "")
        tag = "元音载体" if word in SOGDIAN_VOWEL else "辅音字母"
        items.append(item(
            glyph=l.get("g", ""), cp=re.sub(r"^U\+", "", l.get("cp", "")),
            id=name, name=word or name,
            translit=tr, ipa=l.get("ipa", ""),
            gloss=l.get("note", ""),
            tags=[tag],
        ))
    save(script, items, {"font": "NotoSansSogdian", "version": "2026.12.19"})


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
