<?php
declare(strict_types=1);

require_once __DIR__ . '/config.php';

/**
 * 古文字馆 — 统一数据层。
 * 每馆一个 data/{script}.json，统一 schema：
 *   {meta:{script,font,count,axes[]}, items:[{glyph,cp,id,name,reading,gloss,tags,ext}], index:{by_id,by_cp,by_tag}}
 */

const SCRIPTS = [
    'egyptian'   => ['zh' => '圣书体', 'en' => 'Egyptian Hieroglyphs'],
    'cuneiform'  => ['zh' => '楔形文字', 'en' => 'Cuneiform'],
    'phagspa'    => ['zh' => '八思巴', 'en' => 'Phags-pa'],
    'uyghur'     => ['zh' => '回鹘', 'en' => 'Old Uyghur'],
    'khitan'     => ['zh' => '契丹小字', 'en' => 'Khitan Small Script'],
    'jurchen'    => ['zh' => '女真文', 'en' => 'Jurchen'],
    'sogdian'    => ['zh' => '粟特文', 'en' => 'Sogdian'],
];

/** 各馆字体栈（CSS font-family 用） */
const SCRIPT_FONTS = [
    'egyptian'   => 'NotoSansEgyptian',
    'cuneiform'  => 'NotoSansCuneiform',
    'phagspa'    => 'NotoSansPhagsPa',
    'uyghur'     => 'NotoSerifOldUyghur',
    'khitan'     => 'KhitanSmallLinear',
    'jurchen'    => 'Jurchen',
    'sogdian'    => 'NotoSansSogdian',
];

function data_path(string $script): string
{
    $f = cfg('DATA_DIR', 'data');
    return dirname(__DIR__, 2) . '/' . ltrim($f, '/') . '/' . $script . '.json';
}

/** 读取某馆数据包；缺失/解析失败返回空数组 */
function script_data(string $script): array
{
    static $cache = [];
    if (isset($cache[$script])) {
        return $cache[$script];
    }
    $p = data_path($script);
    if (!is_file($p)) {
        return $cache[$script] = [];
    }
    $j = json_decode((string) file_get_contents($p), true);
    return $cache[$script] = is_array($j) ? $j : [];
}

function script_items(string $script): array
{
    return script_data($script)['items'] ?? [];
}

function script_meta(string $script): array
{
    return script_data($script)['meta'] ?? [];
}

function data_version(): string
{
    $v = '';
    foreach (array_keys(SCRIPTS) as $s) {
        $m = script_meta($s);
        if (($m['version'] ?? '') !== '') {
            $v = (string) $m['version'];
            break;
        }
    }
    return $v !== '' ? $v : ENV_DATA_VERSION;
}

/** 某馆各轴可选值计数：axis => [value => count] */
function script_axes(string $script): array
{
    $out = [];
    foreach (script_items($script) as $it) {
        foreach (($it['tags'] ?? []) as $t) {
            $out[$t] = ($out[$t] ?? 0) + 1;
        }
    }
    return $out;
}

/**
 * 长列表分页：按 ?$param=N 切片；页码只显示当前页前后各两页及首末页。
 * $anchor：链接附 #id，避免跳页后停在页面中部。
 * 返回 [当前页, 页数, 切片, 页码 HTML]。
 */
function paginate(array $list, int $per = 120, string $param = 'p', string $anchor = ''): array
{
    $pages = max(1, (int) ceil(count($list) / $per));
    $p = min($pages, max(1, (int) ($_GET[$param] ?? 1)));
    $html = '';
    if ($pages > 1) {
        $qs = array_diff_key($_GET, [$param => 1]);
        $base = '?' . http_build_query($qs) . ($qs ? '&' : '');
        $url = fn(int $n) => h($base . $param . '=' . $n . ($anchor !== '' ? '#' . $anchor : ''));
        $win = [1, $p - 2, $p - 1, $p, $p + 1, $p + 2, $pages];
        $html = '<nav class="pager" aria-label="分页">';
        $html .= $p > 1
            ? '<a class="pg" href="' . $url($p - 1) . '" rel="prev" aria-label="上一页">←</a>'
            : '<span class="pg off" aria-hidden="true">←</span>';
        $prev = 0;
        foreach (array_unique(array_filter($win, fn($n) => $n >= 1 && $n <= $pages)) as $n) {
            if ($prev && $n > $prev + 1) {
                $html .= '<span class="pg gap">…</span>';
            }
            $html .= $n === $p
                ? '<span class="pg on" aria-current="page">' . $n . '</span>'
                : '<a class="pg" href="' . $url($n) . '">' . $n . '</a>';
            $prev = $n;
        }
        $html .= $p < $pages
            ? '<a class="pg" href="' . $url($p + 1) . '" rel="next" aria-label="下一页">→</a>'
            : '<span class="pg off" aria-hidden="true">→</span>';
        $html .= '</nav>';
    }
    return [$p, $pages, array_slice($list, ($p - 1) * $per, $per), $html];
}

/** 全站统计（首页卡片用） */
function museum_stats(): array
{
    $out = [];
    foreach (array_keys(SCRIPTS) as $s) {
        $items = script_items($s);
        $out[$s] = [
            'count' => count($items),
            'has'   => $items !== [],
        ];
    }
    return $out;
}

function script_words(string $script): array
{
    return script_data($script)['words'] ?? [];
}

/** 词条检索文本：蒙古字韵（拼写/韵/调/字）、契丹（字形串/转写/释义）、女真译语（释义/读音/门类） */
function word_hay(array $w): string
{
    if (isset($w['chars'])) {
        return $w['spelling'] . ' ' . $w['rhyme'] . ' ' . $w['tone'] . ' '
            . implode(' ', array_map(fn($c) => implode(' ', array_filter($c, 'is_string')), $w['chars']));
    }
    if (isset($w['seq'])) {
        return $w['seq'] . ' ' . ($w['tr'] ?? '') . ' ' . ($w['zh'] ?? '');
    }
    return ($w['zh'] ?? '') . ' ' . ($w['rd'] ?? '') . ' ' . ($w['cat'] ?? '');
}

/** 词条定位锚点：契丹用序号（稳定），其余用内容 hash */
function word_key(array $w): string
{
    return isset($w['no']) ? 'w' . $w['no'] : 'w' . substr(md5(word_hay($w)), 0, 6);
}

/** 字形码点，空格分隔（无字形返回空） */
function glyph_cps(array $it): string
{
    $out = [];
    foreach (mb_str_split((string) ($it['glyph'] ?? ''), 1, 'UTF-8') as $ch) {
        $out[] = 'U+' . strtoupper(dechex(mb_ord($ch, 'UTF-8')));
    }
    return implode(' ', $out);
}

/** 详情页键：有码位用码位，否则（合体/变体字形）用字形码点序列 G<hex> */
function item_key(array $it): string
{
    $cp = strtoupper(trim((string) ($it['cp'] ?? '')));
    if ($cp !== '') {
        return $cp;
    }
    $hex = str_replace(' ', '', str_replace('U+', '', glyph_cps($it)));
    return $hex !== '' ? 'G' . $hex : '';
}

function item_url(string $script, array $it): string
{
    return '/' . $script . '/c/' . item_key($it) . '/';
}

/** 检索：编号 / 码位 / 名称 / 转写 / 释义 / 标签 全字段模糊匹配 */
function search_items(string $script, string $q): array
{
    $items = script_items($script);
    if ($q === '') {
        return $items;
    }
    $ql = mb_strtolower($q, 'UTF-8');
    $out = [];
    foreach ($items as $it) {
        $r = $it['reading'] ?? [];
        $ext = $it['ext'] ?? [];
        $hay = mb_strtolower(
            ($it['id'] ?? '') . ' ' . ($it['cp'] ?? '') . ' ' . ($it['name'] ?? '') . ' '
            . ($it['gloss'] ?? '') . ' ' . implode(' ', ($it['tags'] ?? [])) . ' '
            . ($r['translit'] ?? '') . ' ' . ($r['ipa'] ?? '') . ' ' . implode(' ', ($r['values'] ?? [])) . ' '
            . ($ext['gloss_en'] ?? ''),
            'UTF-8'
        );
        if (str_contains($hay, $ql)) {
            $out[] = $it;
        }
    }
    return $out;
}

/** 词条检索：蒙古字韵（拼写/韵部/声调/汉字/音值）、契丹（字形/转写/释义）、女真译语（释义/读音/门类） */
function search_words(string $script, string $q): array
{
    if ($q === '') {
        return script_words($script);
    }
    $ql = mb_strtolower($q, 'UTF-8');
    $out = [];
    foreach (script_words($script) as $w) {
        if (str_contains(mb_strtolower(word_hay($w), 'UTF-8'), $ql)) {
            $out[] = $w;
        }
    }
    return $out;
}
