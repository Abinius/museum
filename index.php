<?php
declare(strict_types=1);

require_once __DIR__ . '/includes/core/layout.php';
require_once __DIR__ . '/includes/content.php';

$stats = museum_stats();

$wing_glyph = [
    'egyptian'  => "\u{13000}",
    'cuneiform' => "\u{12000}",
    'phagspa'   => "\u{A840}",
    'uyghur'    => "\u{10F70}",
    'khitan'    => "\u{18B9D}",
    'jurchen'   => "\u{18E02}",
    'sogdian'   => "\u{10F30}",
];

// 首页只加载 7 个 1KB 级单字形子集，避免拖整包 TTF
$wing_fam = [
    'egyptian'  => 'NotoSansEgyptian',
    'cuneiform' => 'NotoSansCuneiform',
    'phagspa'   => 'NotoSansPhagsPa',
    'uyghur'    => 'NotoSerifOldUyghur',
    'khitan'    => 'KhitanSmallLinear',
    'jurchen'   => 'Jurchen',
    'sogdian'   => 'NotoSansSogdian',
];
// 姊妹馆（外链）使用独立字形子集，字体族名与 wing-*.woff2 对应
$sister = [
    'tangut' => ['fam' => 'TangutMVP',   'glyph' => "\u{17000}", 'zh' => '西夏文', 'en' => 'Tangut',  'url' => 'https://voue.cn'],
    'nyushu' => ['fam' => 'NyushuSerif', 'glyph' => "\u{1B170}", 'zh' => '女书',   'en' => 'Nüshu',  'url' => 'https://nyushu.voue.cn'],
];
$wing_faces = '';
foreach ($wing_fam as $s => $fam) {
    if (is_file(__DIR__ . "/fonts/wing-$s.woff2")) {
        $wing_faces .= "@font-face{font-family:'{$fam}';src:url('/fonts/wing-$s.woff2') format('woff2');font-display:swap;}";
    }
}
foreach ($sister as $s => $info) {
    if (is_file(__DIR__ . "/fonts/wing-$s.woff2")) {
        $wing_faces .= "@font-face{font-family:'{$info['fam']}';src:url('/fonts/wing-$s.woff2') format('woff2');font-display:swap;}";
    }
}

$total = array_sum(array_map(fn($v) => $v['count'], array_values($stats)));
$has = array_sum(array_map(fn($v) => (int) $v['has'], array_values($stats)));

page_start(SITE_TITLE, SITE_DESCRIPTION, '/', $wing_faces, false, [faq_ld(HOME_FAQ)]);
?>
<section class="hero">
  <div class="glass-orb orb-a"></div>
  <div class="glass-orb orb-b"></div>
  <p class="hero-latin"><?= h(HERO_TEXT) ?></p>
  <p class="hero-slogan">Museum of Lost Scripts</p>
  <p class="hero-stats"><?= $has ?> 种文字 · <b><?= number_format($total) ?></b> 个字形 · 读音与释义全量可检索</p>
</section>

<section class="wings" aria-label="各馆">
<?php foreach (SCRIPTS as $s => $info): $n = $stats[$s]['count']; ?>
  <a class="wing<?= $stats[$s]['has'] ? '' : ' wing-empty' ?>" href="/<?= h($s) ?>/">
    <div class="wing-glyph" data-script="<?= h($s) ?>"><?= $wing_glyph[$s] ?? '' ?></div>
    <h2><?= h($info['zh']) ?></h2>
    <div class="wing-en"><?= h($info['en']) ?></div>
    <div class="wing-stats"><?= $stats[$s]['has'] ? '<span>' . $n . ' 字形</span>' : '<span class="soon">待补</span>' ?></div>
  </a>
<?php endforeach; ?>
<?php foreach ($sister as $s => $info): ?>
  <a class="wing wing-ext" href="<?= h($info['url']) ?>" target="_blank" rel="noopener noreferrer">
    <span class="ext-mark" aria-hidden="true">↗</span>
    <div class="wing-glyph" data-script="<?= h($s) ?>"><?= $info['glyph'] ?></div>
    <h2><?= h($info['zh']) ?></h2>
    <div class="wing-en"><?= h($info['en']) ?></div>
    <div class="wing-stats"><span class="soon">姊妹馆</span></div>
  </a>
<?php endforeach; ?>
</section>

<section class="faq" aria-label="常见问题">
  <h2>常见问题</h2>
  <?= faq_html(HOME_FAQ) ?>
</section>

<?php
page_end();
