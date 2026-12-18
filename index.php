<?php
declare(strict_types=1);

require_once __DIR__ . '/includes/core/layout.php';

$stats = museum_stats();

$wing_glyph = [
    'egyptian'  => "\u{13000}",
    'cuneiform' => "\u{12000}",
    'phagspa'   => "\u{A840}",
    'uyghur'    => "\u{10F32}",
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
$wing_faces = '';
foreach ($wing_fam as $s => $fam) {
    if (is_file(__DIR__ . "/fonts/wing-$s.woff2")) {
        $wing_faces .= "@font-face{font-family:'{$fam}';src:url('/fonts/wing-$s.woff2') format('woff2');font-display:swap;}";
    }
}

$total = array_sum(array_map(fn($v) => $v['count'], array_values($stats)));
$has = array_sum(array_map(fn($v) => (int) $v['has'], array_values($stats)));

page_start(SITE_TITLE, SITE_DESCRIPTION, '/', $wing_faces);
?>
<section class="hero">
  <p class="hero-latin"><?= h(HERO_TEXT) ?></p>
  <p class="hero-slogan">文字死了，字还活着。</p>
  <p class="hero-slogan-en">The language died. The script survived.</p>
  <p class="hero-sub"><?= h(SITE_DESCRIPTION) ?></p>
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
</section>

<?php
page_end();
