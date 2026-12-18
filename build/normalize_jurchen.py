"""
女真馆数据归一化：把 deadscripts/app/jurchen/ 的五份 JSON 合成 museum 统一 schema。

数据来源（deadscripts/app/jurchen/）：
  data.json      rows[914]: [PUA字形, 部首号, 笔画数, NC编号, 读音, 词频]
                 encodings[914]: [PUA字形, 来源, X-引用, E编码, F编码, Unicode18E]
                 radicals/origins/manchu/codes/sigla/variantSources
  gloss.json     charGloss[473]: {Unicode字符: {u, zh, rd, ref, src, zs}}
                 words[1955] · wikiYiyu[79]
  yiyu.json      words[1955] · cats[23]
  copies.json    copies[914]
  concepts.json  en[193] · zh[144] · anchors[174]

用法（在 museum/ 下）：python -I build/normalize_jurchen.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEAD = os.path.normpath(os.path.join(ROOT, "..", "deadscripts", "app", "jurchen"))
OUT = os.path.join(ROOT, "data", "jurchen.json")


def load(name):
    p = os.path.join(DEAD, name)
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    data = load("data.json")
    gloss = load("gloss.json")
    yiyu = load("yiyu.json")
    copies = load("copies.json")
    concepts = load("concepts.json")

    # PUA字形 → Unicode 18E 码位
    uni = {}
    for e in data.get("encodings", []):
        if isinstance(e, list) and len(e) >= 6 and e[5]:
            uni[e[0]] = e[5]

    char_gloss = gloss.get("charGloss", {})
    radicals = data.get("radicals", [])
    rad_name = {}
    for r in radicals:
        if isinstance(r, list) and len(r) >= 2:
            rad_name[r[0]] = r[1]

    items = []
    for row in data.get("rows", []):
        pua = row[0]
        cp = uni.get(pua, "")
        rad = row[1] if len(row) > 1 else ""
        strokes = row[2] if len(row) > 2 else ""
        nc = row[3] if len(row) > 3 else ""
        reading = row[4] if len(row) > 4 else ""
        freq = row[5] if len(row) > 5 else None

        # Unicode 字符（18E 区）用于字形渲染；多码位取第一个
        # 有 Unicode 映射用 Unicode 字形，无映射保留 PUA 字形
        glyph = pua
        if cp:
            first = cp.split()[0]
            try:
                glyph = chr(int(first, 16))
                cp = first
            except ValueError:
                glyph = pua

        g = char_gloss.get(glyph) or {}
        zh = g.get("zh", "") or ""
        rd = g.get("rd", "") or ""

        tags = []
        if rad != "":
            rn = rad_name.get(rad, "")
            tags.append(f"部首 {rad}" + (f" {rn}" if rn else ""))

        items.append({
            "glyph": glyph,
            "cp": cp,
            "id": nc,
            "name": reading,
            "reading": {
                "translit": reading,
                "ipa": "",
                "values": [rd] if rd and rd != reading else [],
            },
            "gloss": zh,
            "tags": tags,
            "ext": {
                "rad": rad,
                "strokes": strokes,
                "nc": nc,
                "freq": freq,
                "ref": g.get("ref", ""),
            },
        })

    # 附：词库（译语门类 1955 词）
    words = []
    for w in yiyu.get("words", []) if isinstance(yiyu.get("words"), list) else []:
        words.append({
            "n": w.get("n", ""),
            "zh": w.get("zh", ""),
            "rd": w.get("rd", ""),
            "cat": w.get("cat", ""),
        })

    out = {
        "meta": {
            "script": "jurchen",
            "font": "Jurchen",
            "count": len(items),
            "words": len(words),
            "gloss": len(char_gloss),
            "source": "deadscripts/app/jurchen（N5207/N5261R 编码 + 金启孮字典 + 译语）",
            "version": "2026.12.18",
        },
        "items": items,
        "words": words,
        "concepts": concepts,
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"jurchen: {len(items)} items, {len(words)} words, {len(char_gloss)} gloss -> {OUT}")


if __name__ == "__main__":
    main()
