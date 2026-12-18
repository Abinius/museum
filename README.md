# museum.voue.cn · 掌中珠 · 古文字馆

七种古文字的字体 + 统一数据层 + 可浏览 PHP 站。基于女书掌中珠的 PHP 骨架。

## 数据

| 馆 | 字形数 | 数据源 |
|---|---|---|
| 圣书体 | 786 | deadscripts Gardiner |
| 楔形文字 | 2215（981 合体 · 880 有英译 · 500 有合体词） | deadscripts Unicode 签名 + ePSD2 OntoLex |
| 八思巴 | 48（2140 蒙古字韵词条） | deadscripts 字母音值 + nk2028/menggu-ziyun-data |
| 回鹘 | 21 | deadscripts 字母音值 |
| 契丹小字 | 471 | deadscripts Kane 2009 |
| 女真文 | 914（482 有释义 · 806 有读音 · 1955 词） | deadscripts 五 JSON 归一化 |
| 粟特文 | 42 | deadscripts UCD |

统一 schema：`{meta:{script,font,count}, items:[{glyph,cp,id,name,reading,gloss,tags,ext}], words?, concepts?}`

## 本地运行

```bash
cd museum
cp .env.example .env
php -S 127.0.0.1:8091 router.php
```

## 数据重建

```bash
python -I build/normalize.py          # 七馆（圣书/楔形/八思巴/回鹘/契丹/粟特/旧粟特）
python -I build/normalize_jurchen.py  # 女真馆
python -I build/cuneiform_semantics.py    # 楔形语义层（ePSD2 英译+合体词）
python -I build/normalize_phagspa_menggu.py  # 八思巴蒙古字韵词条
```

## 测试

```bash
python tests/e2e.py  # Playwright 全站 E2E，134 项
```

## 结构

```
includes/core/  config.php · data.php · layout.php
hall.php        每馆共用（按 URL /{script}/ 取数据）
index.php       七馆门户
compare.php     跨文字概念对照
build/          normalize.py · normalize_jurchen.py
fonts/          七套字体（Noto + BabelStone + Alari Xuwasun）
```
