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


def save(script, items, meta_extra=None):
    meta = {"script": script, "count": len(items)}
    if meta_extra:
        meta.update(meta_extra)
    out = {"meta": meta, "items": items}
    p = os.path.join(OUT, script + ".json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"  {script}: {len(items)} items -> {p}")


def item(glyph="", cp="", id="", name="", translit="", ipa="", values=None,
         gloss="", tags=None, ext=None):
    return {
        "glyph": glyph, "cp": cp, "id": id, "name": name,
        "reading": {"translit": translit, "ipa": ipa, "values": values or []},
        "gloss": gloss, "tags": tags or [], "ext": ext or {},
    }


# ---------- 埃及圣书体 ----------
def norm_egyptian():
    d = load("egyptian.json")
    if not d:
        return
    items = []
    for s in d.get("signs", []):
        cat = s.get("cat") or ""
        catzh = re.sub(r"^[A-Za-z]+\.\s*", "", cat).strip()
        tags = [catzh] if catzh else []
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
            ext={"cp": l.get("cp", "")},
        ))
    save("phagspa", items, {"font": "NotoSansPhagsPa", "version": "2026.12.18"})


# ---------- 回鹘 ----------
def norm_uyghur():
    d = load("uyghur.json")
    if not d:
        return
    items = []
    for l in d.get("letters", []):
        items.append(item(
            glyph=l.get("g", ""), cp=l.get("cp", ""), id=l.get("name", ""),
            translit=l.get("t", ""), ipa=l.get("ipa", ""),
            gloss=l.get("note", ""),
            ext={"name": l.get("name", "")},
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
            glyph=c.get("g", ""), cp=c.get("cp", ""),
            id=("Kane " + str(c["kane"])) if c.get("kane") else "",
            name=c.get("def", ""),
            values=vals,
            translit=duiyin,
            gloss=c.get("def", ""),
            tags=[{"sem": "语义", "phon": "语音", "un": "未释读"}.get(c.get("type", ""), c.get("type", ""))],
            ext={"kane": c.get("kane", ""), "type": c.get("type", ""), "mean": c.get("mean", [])},
        ))
    save("khitan", items, {"font": "KhitanSmallLinear", "version": "2026.12.18"})


# ---------- 粟特 / 旧粟特 ----------
def norm_sogdian(script, fname):
    d = load(fname)
    if not d:
        return
    items = []
    for l in d.get("letters", []):
        items.append(item(
            glyph=l.get("g", ""), cp=l.get("cp", ""),
            id=l.get("name", ""), name=l.get("name", ""),
            translit=l.get("t", ""), ipa=l.get("ipa", ""),
            gloss=l.get("note", ""),
        ))
    save(script, items, {"font": "NotoSansSogdian", "version": "2026.12.18"})


def main():
    os.makedirs(OUT, exist_ok=True)
    norm_egyptian()
    norm_cuneiform()
    norm_phagspa()
    norm_uyghur()
    norm_khitan()
    norm_sogdian("sogdian", "sogdian.json")
    norm_sogdian("oldsogdian", "oldsogdian.json")
    print("done")


if __name__ == "__main__":
    main()
