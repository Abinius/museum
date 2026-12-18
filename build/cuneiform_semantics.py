"""
楔形文字馆语义层：从 ePSD2 OntoLex 抽取词目/英文定义，注入 museum data/cuneiform.json。

数据源：
  D:\\Abin\\古文字\\楔形文字\\_fetch\\ontolex\\EPSD_in_Ontolex.olex
    （35MB RDF Turtle，ePSD2 官方导出，CC BY-SA；OSL 本体 CC0）
  museum data/cuneiform.json（2215 字符，来自 deadscripts/app/cuneiform.json，OSL 衍生）

做法（纯文本解析，不依赖 rdflib——文件规整，块以空行分隔）：
  - 抽 LexicalEntry：pos / canonicalForm / sense / translatableAs（阿卡德对应）
  - 抽 LexicalSense：skos:definition
  - 抽 Form：writtenRep（@sux-Latn 转写、@sux-Xsux 楔形 Unicode）
  - 以楔形 Unicode 字符串为键：单字符直接命中 items；多字符作为复合词挂到组成字符下
  - 每个 museum item 的 ext 新增：
      lemmas:    [{w, def, pos, akk}]  该字作为词目
      in_words:  [{g, w, def}]         该字作为成分出现的复合词（≤20）
  - ext.gloss_en: 首个英文定义（用于卡片/搜索快捷展示）

用法（在 museum/ 下）：python -I build/cuneiform_semantics.py
"""
import json
import os
import re
import sys
import collections

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLEX = os.path.normpath(os.path.join(ROOT, "..", "楔形文字", "_fetch", "ontolex", "EPSD_in_Ontolex.olex"))
DATA = os.path.join(ROOT, "data", "cuneiform.json")

STR = r'"((?:[^"\\]|\\.)*)"'


def unesc(s: str) -> str:
    return s.replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")


def parse_olex(path: str):
    """按 @prefix 段解析（id 段内唯一，跨段会重）。

    返回 lemmas 列表：每条 {w, xsux, def, pos, akk}
    """
    text = open(path, encoding="utf-8").read()
    segs = re.split(r"^@prefix : <[^>]+> \.\s*\n", text, flags=re.M)

    lemmas = []
    for body in segs[1:]:
        forms: dict[str, dict] = {}
        senses: dict[str, str] = {}
        entries: dict[str, dict] = {}

        for b in re.split(r"\n\s*\n", body):
            m_id = re.match(r"\s*:(\S+)\s+a\s+ontolex:(\w+)", b)
            if not m_id:
                continue
            eid, kind = m_id.group(1), m_id.group(2)

            if kind == "LexicalSense":
                m = re.search(r"skos:definition\s+" + STR, b)
                if m:
                    senses[eid] = unesc(m.group(1)).strip()
            elif kind == "Form":
                reps = re.findall(STR + r"@([\w-]+)", b)
                latn, xsux = "", ""
                for val, lang in reps:
                    v = unesc(val)
                    if lang == "sux-Latn" and not latn:
                        latn = v
                    elif lang == "sux-Xsux" and not xsux:
                        xsux = v
                if latn or xsux:
                    forms[eid] = {"latn": latn, "xsux": xsux}
            elif kind == "LexicalEntry":
                pos = re.search(r"lexinfo:partOfSpeech\s+e2model:(\w+)", b)
                canon = re.search(r"ontolex:canonicalForm\s+:(\S+?)\s*;", b)
                others = re.search(r"ontolex:otherForm\s+([^;\n]+)", b)
                sn = re.findall(r"ontolex:sense\s+:(\S+?)\s*[;,]", b)
                ak = re.findall(r"vartrans:translatableAs\s+:(\S+?)\s*[;.]", b)
                entries[eid] = {
                    "pos": pos.group(1) if pos else "",
                    "canon": canon.group(1) if canon else "",
                    "others": re.findall(r":(\S+)", others.group(1)) if others else [],
                    "senses": sn,
                    "akks": ak,
                }

        # 段内组装：canonical + otherForm 的 xsux 都建立映射
        for eid, e in entries.items():
            defs = [senses[s] for s in e["senses"] if s in senses]
            akks = []
            for a in e["akks"]:
                ae = entries.get(a)
                if ae:
                    af = forms.get(ae["canon"], {})
                    if af.get("latn"):
                        akks.append(af["latn"])
            form_ids = [e["canon"]] + e["others"]
            # 拉丁名以 canonical 为准（或首个有 latn 的 other）
            main_w = forms.get(e["canon"], {}).get("latn", "")
            for fid in form_ids:
                f = forms.get(fid)
                if not f or not f["xsux"]:
                    continue
                w = f["latn"] or main_w
                lemmas.append({
                    "w": w,
                    "xsux": f["xsux"],
                    "def": defs[0] if defs else "",
                    "pos": e["pos"],
                    "akk": akks[0] if akks else "",
                })

    return lemmas


def main():
    lemmas = parse_olex(OLEX)
    print(f"lemmas={len(lemmas)}")

    # 按 xsux 分组
    by_xsux: dict[str, list] = collections.defaultdict(list)
    for l in lemmas:
        rec = {k: l[k] for k in ("w", "def", "pos", "akk")}
        if rec not in by_xsux[l["xsux"]]:
            by_xsux[l["xsux"]].append(rec)

    data = json.load(open(DATA, encoding="utf-8"))
    items = data["items"]

    glyphs = {it["glyph"]: it for it in items if it.get("glyph")}
    for it in glyphs.values():
        for k in ("lemmas", "in_words", "gloss_en"):
            it["ext"].pop(k, None)
    # 命中统计
    hit_single = 0
    compounds_attached = 0
    for xsux, lemmas in by_xsux.items():
        if xsux in glyphs:
            it = glyphs[xsux]
            it["ext"]["lemmas"] = lemmas
            it["ext"]["gloss_en"] = next((l["def"] for l in lemmas if l["def"]), "")
            hit_single += 1
        elif len(xsux) > 1:
            # 复合词：挂到每个组成单字
            rec = {"g": xsux, "w": lemmas[0]["w"], "def": lemmas[0]["def"]}
            attached = False
            for ch in xsux:
                tgt = glyphs.get(ch)
                if tgt is None:
                    continue
                iw = tgt["ext"].setdefault("in_words", [])
                if len(iw) < 20:
                    iw.append(rec)
                    attached = True
            if attached:
                compounds_attached += 1

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    sz = os.path.getsize(DATA)
    n_lemmas = sum(1 for it in items if it["ext"].get("lemmas"))
    n_words = sum(1 for it in items if it["ext"].get("in_words"))
    print(f"single xsux entries with museum glyph: {hit_single}")
    print(f"multi-char compounds attached to chars: {compounds_attached}")
    print(f"items with lemmas: {n_lemmas}/{len(items)}")
    print(f"items with in_words: {n_words}")
    print(f"new size: {sz} bytes")

    # 抽样
    for probe in ["a", "diš", "ki", "lugal", "mušen"]:
        tgt = next((it for it in items if probe in it["reading"]["values"]), None)
        if tgt:
            lm = tgt["ext"].get("lemmas", [])
            iw = tgt["ext"].get("in_words", [])
            sample = lm[0]["def"] if lm else ""
            print(f"  {probe} {tgt['glyph']}: lemmas={len(lm)} in_words={len(iw)} def={sample!r}")


if __name__ == "__main__":
    main()
