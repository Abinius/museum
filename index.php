<?php
declare(strict_types=1);

require_once __DIR__ . '/includes/core/layout.php';

$stats = museum_stats();

page_start(SITE_TITLE, SITE_DESCRIPTION, '/');
?>
<section class="hero">
  <p class="hero-latin"><?= h(HERO_TEXT) ?></p>
  <p class="hero-sub"><?= h(SITE_DESCRIPTION) ?></p>
</section>

<section class="wings" aria-label="各馆">
<?php foreach (SCRIPTS as $s => $info): $n = $stats[$s]['count']; ?>
  <a class="wing<?= $stats[$s]['has'] ? '' : ' wing-empty' ?>" href="/<?= h($s) ?>/">
    <div class="wing-glyph" data-script="<?= h($s) ?>"></div>
    <h2><?= h($info['zh']) ?></h2>
    <div class="wing-en"><?= h($info['en']) ?></div>
    <div class="wing-stats"><?= $stats[$s]['has'] ? '<span>' . $n . '</span>' : '<span class="soon">待补</span>' ?></div>
  </a>
<?php endforeach; ?>
</section>

<?php
page_end();
