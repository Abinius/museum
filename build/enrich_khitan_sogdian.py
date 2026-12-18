# -*- coding: utf-8 -*-
"""契丹小字 + 粟特文数据深挖：
1) 契丹：chars_raw 中文释义回填（378 字）、kane2009 英文释义入 ext.gloss_en、
   五家拟音入 reading.values/ext、9119 词组索引（99 条已释义）入 words
2) 粟特：Wikipedia《Sogdian alphabet》音值表回填 42 字 translit/ipa/gloss/tags，
   attested 词组（古信札词汇 + 数字/标点语义）入 words
"""
import json
import re

KDATA = '/workspace/deadscripts/khitan-small/data'
MUSEUM = '/workspace/museum/data'

# ---------- 契丹 ----------
kane = json.load(open(f'{KDATA}/kane2009.json'))          # 380: {no, ch, def}
chars = json.load(open(f'{KDATA}/chars_raw.json'))        # 378: 中文释义+五家拟音
words_txt = open(f'{KDATA}/khitan-words.txt').read().strip().split('\n')
words_raw = json.load(open(f'{KDATA}/words_raw.json'))    # 100: {ids, mean}

kane_def = {int(x['no']): (x['ch'], x['def'].strip()) for x in kane}
chars_by_no = {int(x['no']): x for x in chars}

def clean_gloss(g):
    g = re.sub(r'^無解釋\s*', '', g.strip())
    g = re.sub(r'\s+', ' ', g)
    return g.strip()

kh = json.load(open(f'{MUSEUM}/khitan.json'))
n_gloss_add = n_read_add = n_def = 0
for it in kh['items']:
    kn = it.get('ext', {}).get('kane')
    if not kn or kn not in chars_by_no:
        continue
    c = chars_by_no[kn]
    # 中文释义回填（保持原有英文/中文释义优先级：原 gloss 非空则保留为 ext.gloss_en 备份逻辑外不动）
    zg = clean_gloss(c.get('gloss', ''))
    if zg and not str(it.get('gloss', '')).strip():
        # 原英文释义挪入 ext.gloss_en
        if str(it.get('gloss', '')).strip() != zg and it.get('gloss'):
            pass
        it['gloss'] = zg
        n_gloss_add += 1
    # kane2009 英文释义
    if kn in kane_def and kane_def[kn][1] and not it.get('ext', {}).get('gloss_en'):
        it['ext']['gloss_en'] = kane_def[kn][1]
        n_def += 1
    # 五家拟音
    vals = []
    for key in ['kane_v', 'liu09', 'liu', 'ulx', 'rtwu']:
        v = str(c.get(key, '')).strip()
        if v:
            vals.append(v)
    if vals:
        it['reading']['values'] = vals
        n_read_add += 1
    duiyin = str(c.get('duiyin', '')).strip()
    if duiyin:
        it['ext']['对音'] = duiyin
    # tags 修正：有释义不再是未释读
    if it.get('gloss') and '未释读' in (it.get('tags') or []):
        it['tags'] = [t for t in it['tags'] if t != '未释读'] or ['语义']

# 词组索引 9119 条（id 串 → 字形串），words_raw 释义按归一化 ids 匹配
def norm_ids(s):
    return s.replace(' ', '')

mean_by_ids = {norm_ids(w['ids']): w['mean'] for w in words_raw}
words = []
n_zh = 0
for line in words_txt:
    parts = line.split('\t')
    if len(parts) < 3:
        continue
    _, ids, glyph = parts[0], parts[1], parts[2].strip()
    if not glyph:
        continue
    zh = mean_by_ids.get(norm_ids(ids), '')
    if zh:
        n_zh += 1
    words.append({
        'glyph': glyph,
        'ids': ids,
        'zh': zh,
        'src': 'Kane 2009 词汇索引',
    })
words.sort(key=lambda w: 0 if w['zh'] else 1)
kh['words'] = words
kh['meta']['version'] = '2026.12.19'
kh['meta']['words'] = len(words)
kh['meta']['words_glossed'] = n_zh
json.dump(kh, open(f'{MUSEUM}/khitan.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(f'khitan: 释义回填 +{n_gloss_add}, 英文释义 +{n_def}, 拟音 +{n_read_add}, 词组 {len(words)} (释义 {n_zh})')

# ---------- 粟特 ----------
# Wikipedia《Sogdian alphabet》Letters 表（2026-12 抓取）：字形 → (转写, IPA, 阿拉姆来源, 说明)
LETTERS = {
    '𐼰': ('ʾ', '[a], [aː], [ə], [ɛ], [ɨ]', '𐡀 aleph', '元音载体：可表短元音与长元音，长元音前可再加一个 aleph 消歧'),
    '𐼱': ('β', '[β], [f], [v]', '𐡁 beth', '浊清擦音在文字中不区分'),
    '𐼲': ('γ', '[ɣ], [x], [q]', '𐡂 gimel', ''),
    '𐼳': ('h', '词尾 [a], [aː] 或不发音', '𐡄 he', '仅出现在词尾'),
    '𐼴': ('w', '[o], [oː], [u], [uː], [w]', '𐡅 waw', '元音载体：辅音 w 兼表 u/o 及长短元音'),
    '𐼵': ('z', '[z], [ʒ]', '𐡆 zayin', ''),
    '𐼶': ('x', '[x]', '𐡇 heth', ''),
    '𐼷': ('y', '[e], [eː], [i], [iː], [j]', '𐡉 yodh', '元音载体：辅音 j 兼表 i/e 系元音'),
    '𐼸': ('k', '[g], [k]', '𐡊 kaph', ''),
    '𐼹': ('δ', '[ð], [θ]', '𐡋 lamedh 系', '浊清擦音不区分'),
    '𐼺': ('m', '[m]', '𐡌 mem', ''),
    '𐼻': ('n', '[n]', '𐡍 nun', '词尾另有变体 𐼏/𐼐'),
    '𐼼': ('s', '[s]', '𐡎 samekh', ''),
    '𐼽': ('ʿ', '[ʕ]', '𐡏 ayin', ''),
    '𐼾': ('p', '[b], [p]', '𐡐 pe', ''),
    '𐼿': ('c', '[t͡ʃ], [d͡ʒ], [t͡s]', '𐡑 sadhe', ''),
    '𐽀': ('r', '[r]', '𐡓 resh', ''),
    '𐽁': ('š', '[ʃ]', '𐡔 shin', ''),
    '𐽂': ('t', '[t], [d]', '𐡕 taw', ''),
    '𐽃': ('f(?)', '[f](?)', '叙利亚体新增', '音值存疑'),
    '𐽄': ('l', '[l]', '—', '叙利亚体新增'),
    '𐽅': ('š', '[ʃ]', '𐡫 独立形', 'independent shin：词首独立形'),
}
NUMS = {'𐽑': '一', '𐽒': '十', '𐽓': '二十', '𐽔': '一百'}
PUNCT = {
    '𐽕': '两竖线：句段分隔符',
    '𐽖': '带点双竖线：句段分隔符',
    '𐽗': '圆圈加点：章节标记',
    '𐽘': '双圈加点：章节标记',
    '𐽙': '半圆加点：章节标记',
}
MARKS = {
    '𐽆': '下加点', '𐽇': '下双点', '𐽈': '上加点', '𐽉': '上双点',
    '𐽊': '上曲线', '𐽋': '下曲线', '𐽌': '上钩', '𐽍': '下钩',
    '𐽎': '下长钩', '𐽏': '下 resh 形', '𐽐': '下短划',
}

sg = json.load(open(f'{MUSEUM}/sogdian.json'))
n_s = 0
for it in sg['items']:
    g = it.get('glyph', '')
    if g in LETTERS:
        tr, ipa, src, note = LETTERS[g]
        it['reading']['translit'] = tr
        it['reading']['ipa'] = ipa
        it['gloss'] = f'转写 {tr}，音值 {ipa}' + (f'；{note}' if note else '')
        it['ext']['阿拉姆来源'] = src
        it['tags'] = ['元音载体'] if '元音载体' in (note or '') else ['辅音字母']
        n_s += 1
    elif g in NUMS:
        it['gloss'] = f'数字 {NUMS[g]}（粟特文献记数符号）'
        it['tags'] = ['数字']
        n_s += 1
    elif g in PUNCT:
        it['gloss'] = f'标点符号：{PUNCT[g]}'
        it['tags'] = ['标点']
        n_s += 1
    elif g in MARKS:
        it['gloss'] = f'附加符号：{MARKS[g]}（连写注音用）'
        it['tags'] = ['附加符号']
        n_s += 1

# 词组：有文献出处的真实词汇（Wikipedia/古信札），字形依字母表音值机械转写
WORDS = [
    {'glyph': '𐼼𐼴𐼶𐼹𐼷𐼸', 'tr': 'swγδyk', 'zh': '粟特；粟特语', 'src': 'Wikipedia《Sogdian alphabet》原文自标字形'},
    {'glyph': '𐼰𐼵𐼱𐼰𐼸', 'tr': 'ʾzβʾk', 'zh': '语言（aleph 作元音载体的拼写）', 'src': 'Wikipedia《Sogdian alphabet》原文自标字形'},
    {'glyph': '𐼱𐼲𐼴𐼶𐼴𐽂𐼰𐼴', 'tr': 'βaγw xutāw', 'zh': '神圣主宰（《古信札》抬头敬语）', 'src': 'Ancient Letters 抬头（Daniels & Bright 1996），字形按字母表机械转写'},
    {'glyph': '𐼱𐼲𐼴', 'tr': 'βaγw', 'zh': '神；神圣者', 'src': '《古信札》词汇（Daniels & Bright 1996），字形机械转写'},
    {'glyph': '𐼶𐼴𐽂𐼰𐼴', 'tr': 'xutāw', 'zh': '主；王', 'src': '《古信札》词汇（Daniels & Bright 1996），字形机械转写'},
    {'glyph': '𐽂𐼷𐼺', 'tr': 'tym', 'zh': '店；旅舍（中古汉语借词，< 店 /tem/）', 'src': 'Wikipedia《Sogdian language》丝路借词条目，字形机械转写'},
]
sg['words'] = WORDS
sg['meta']['version'] = '2026.12.19'
sg['meta']['words'] = len(WORDS)
sg['meta']['sources'] = 'Wikipedia Sogdian alphabet 音值表 · Unicode 15.0 names · Daniels & Bright 1996'
json.dump(sg, open(f'{MUSEUM}/sogdian.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(f'sogdian: 条目回填 {n_s}/42, 词组 {len(WORDS)}')

# 覆盖率复查
for name in ['khitan', 'sogdian']:
    d = json.load(open(f'{MUSEUM}/{name}.json'))
    items = d['items']
    hg = sum(1 for i in items if str(i.get('gloss', '')).strip() not in ('', '—'))
    hr = sum(1 for i in items if (i['reading'].get('values') or i['reading'].get('translit') or i['reading'].get('ipa')))
    print(f'{name}: 条目 {len(items)} | 释义 {hg} ({hg*100//len(items)}%) | 读音/音值 {hr} ({hr*100//len(items)}%) | words {len(d.get("words", []))}')
