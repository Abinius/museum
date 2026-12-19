"""
女真馆数据归一化：把 deadscripts/app/jurchen/ 的五份 JSON 合成 museum 统一 schema。

数据来源（deadscripts/app/jurchen/）：
  data.json      rows[914]: [PUA字形, 部首号, 笔画数, NC编号, 读音, 词频]
                 encodings[914]: [PUA字形, 来源, X-引用, E编码, F编码, n5207草案码位]
                 radicals/origins/manchu/codes/sigla/variantSources
  gloss.json     charGloss[473]: {PUA字形: {u, zh, rd, ref, src, zs}}
                 words[1955] · wikiYiyu[79]
  yiyu.json      words[1955] · cats[23]
  copies.json    copies[914]
  concepts.json  en[193] · zh[144] · anchors[174]

坑：上游 rows/gloss 的“字符”是 chr(0x18E00+行号) 伪造的连续码位，与 Unicode 18.0
   真实码位无关（914 个里 901 个对不上）。真实码位只存在于 characters.tsv，按
   NC 词条号关联。encodings 的第 6 列是 N5207 草案码位，同样不是定稿码位，勿用。

用法（在 museum/ 下）：python -I build/normalize_jurchen.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEAD = os.path.normpath(os.path.join(ROOT, "..", "deadscripts", "app", "jurchen"))
TSV = os.path.normpath(os.path.join(ROOT, "..", "女真文", "_fetch", "jurchen",
                                    "data", "encodings", "characters.tsv"))
OUT = os.path.join(ROOT, "data", "jurchen.json")


def load(name):
    p = os.path.join(DEAD, name)
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def real_cps():
    """NC 词条号 → 真实 Unicode 码位；再补 X-引用 → 码位（兜底）。"""
    by_nc, by_x = {}, {}
    with open(TSV, encoding="utf-8") as f:
        next(f)
        for line in f:
            c = line.split("\t")
            for n in c[1].split():
                by_nc.setdefault(n, c[0])
            for x in c[2].split():
                by_x.setdefault(x, c[0])
    return by_nc, by_x


def main():
    data = load("data.json")
    gloss = load("gloss.json")
    yiyu = load("yiyu.json")
    concepts = load("concepts.json")
    by_nc, by_x = real_cps()

    char_gloss = gloss.get("charGloss", {})
    radicals = data.get("radicals", [])
    rad_name = {}
    for r in radicals:
        if isinstance(r, list) and len(r) >= 2:
            rad_name[r[0]] = r[1]

    items = []
    for row in data.get("rows", []):
        pua = row[0]
        rad = row[1] if len(row) > 1 else ""
        strokes = row[2] if len(row) > 2 else ""
        nc = row[3] if len(row) > 3 else ""
        reading = row[4] if len(row) > 4 else ""
        freq = row[5] if len(row) > 5 else None

        # NC 编号形如 "NC:002.02" / "NC:043.09,044.01" / "N5131:X-1378"
        cp = ""
        for part in nc.split(","):
            key = part.replace("NC:", "").replace(".", "-").strip()
            cp = by_nc.get(key) or by_x.get(part.split(":")[-1]) or ""
            if cp:
                break

        # 无 Unicode 的异体字（字形出处编号非 NC）保留 PUA 字形，cp 留空
        glyph = chr(int(cp, 16)) if cp else pua

        g = char_gloss.get(pua) or {}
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
                "src": g.get("src", ""),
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
            "source": "deadscripts/app/jurchen（Unicode 18.0 characters.tsv + 金启孮字典 + 译语）",
            "version": "2026.12.19",
        },
        "items": items,
        "words": words,
        "concepts": concepts,
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    mapped = sum(1 for it in items if it["cp"])
    print(f"jurchen: {len(items)} items ({mapped} unicode, {len(items) - mapped} pua), "
          f"{len(words)} words, {len(char_gloss)} gloss -> {OUT}")


if __name__ == "__main__":
    main()
