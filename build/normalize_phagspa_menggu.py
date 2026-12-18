"""
把蒙古字韵（沈鍾偉《蒙古字韻》集校 2015 + unt 擬音）归并入 museum 的 phagspa.json。

数据源：D:\\Abin\\古文字\\八思巴文\\data.tsv
  列：小韻號 韻部 八思巴字 聲調 字頭 備選異體 釋義 需作調整 注釋 unt擬音 unt轉寫 對應切韻音系音韻地位
来源仓：nk2028/menggu-ziyun-data

用法（在 museum/ 下）：python -I build/normalize_phagspa_menggu.py
"""
import json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.normpath(os.path.join(ROOT, "..", "八思巴文", "data.tsv"))
OUT = os.path.join(ROOT, "data", "phagspa.json")


def main():
    # 按 (拼写, 韻部, 聲調) 分组——同拼写不同声调是不同的 word
    groups = collections.OrderedDict()
    total = 0
    with open(SRC, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) != 12:
                continue
            total += 1
            xiao, rhyme, spelling, tone, char, alt, gloss, adj, note, ipa, tr, qy = p
            key = (spelling, rhyme, tone)
            if key not in groups:
                groups[key] = {
                    "spelling": spelling,
                    "rhyme": rhyme,
                    "tone": tone,
                    "chars": [],
                }
            entry = {"char": char}
            if gloss:
                entry["gloss"] = gloss
            if ipa:
                entry["ipa"] = ipa
            if qy:
                entry["qy"] = qy
            if alt:
                entry["alt"] = alt
            if note:
                entry["note"] = note
            groups[key]["chars"].append(entry)

    words = list(groups.values())

    # 读现有 phagspa.json，更新 items 与 meta
    with open(OUT, encoding="utf-8") as f:
        d = json.load(f)

    # 统计每个字母参与的拼写数
    letter_count = collections.Counter()
    for w in words:
        for ch in w["spelling"]:
            letter_count[ch] += 1

    for it in d["items"]:
        g = it["glyph"]
        n = letter_count.get(g, 0)
        if n:
            it.setdefault("ext", {})["in_spellings"] = n

    d["words"] = words
    d["meta"]["words"] = len(words)
    d["meta"]["source"] = "蒙古字韻（沈鍾偉集校 2015 + unt 擬音，nk2028/menggu-ziyun-data）"
    d["meta"]["version"] = "2026.12.18"

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))

    print(f"total rows: {total}")
    print(f"words (unique spelling+rhyme+tone): {len(words)}")
    rhymes = {w["rhyme"] for w in words}
    print(f"rhymes covered: {len(rhymes)}")
    import io
    with io.open(os.path.join(ROOT, "_qa", "phagspa_sample.txt"), "w", encoding="utf-8") as o:
        for w in words:
            if w["rhyme"] == "一東" and any(c["char"] == "公" for c in w["chars"]):
                o.write("sample: " + json.dumps(w, ensure_ascii=False) + "\n")
                break
        # 字频 top
        o.write("letters coverage: " + str({k: v for k, v in letter_count.most_common()}) + "\n")


if __name__ == "__main__":
    main()
