<?php
declare(strict_types=1);
require_once __DIR__ . '/includes/core/layout.php';

// 跨文字概念对照：同一 gloss 词根在哪些馆出现
$keyword = trim((string) ($_GET['k'] ?? ''));
if ($keyword !== '' && rate_limited()) {
    http_response_code(429);
    page_start('请求过于频繁 · ' . SITE_NAME, '请求过于频繁，请稍后再试。', '/compare', '', true);
    echo '<div class="empty">请求过于频繁，请稍后再试</div>';
    page_end();
    exit;
}
$rows = [];
if ($keyword !== '') {
    foreach (SCRIPTS as $s => $info) {
        foreach (script_items($s) as $it) {
            $g = (string) ($it['gloss'] ?? '');
            if ($g !== '' && str_contains(mb_strtolower($g, 'UTF-8'), mb_strtolower($keyword, 'UTF-8'))) {
                $rows[$s][] = $it;
            }
        }
    }
}

page_start('概念对照 · ' . SITE_NAME, '同一概念在多种古文字中的字形对照。', '/compare');
?>
<section class="hall-head"><h1>概念对照</h1><div class="hall-en">Cross-Script Concept</div></section>

<form class="search-bar" method="get" action="/compare/">
  <input id="q" name="k" type="text" value="<?= h($keyword) ?>" placeholder="释义关键词（如 king / 水）" autocomplete="off">
  <button class="btn" type="submit">对照</button>
</form>

<?php if ($keyword !== '' && !$rows): ?>
<div class="empty">各馆均无「<?= h($keyword) ?>」相关条目</div>
<?php elseif ($rows): ?>
<div class="count"><?= count($rows) ?> 馆命中</div>
<?php foreach ($rows as $s => $list): ?>
<section class="results">
  <div class="seclabel"><span><?= h(SCRIPTS[$s]['zh']) ?> · <?= count($list) ?></span></div>
  <div class="grid">
    <?php foreach ($list as $it): ?>
    <a class="card" href="/<?= h($s) ?>/c/<?= h((string) ($it['cp'] ?? '')) ?>/">
      <div class="g" data-script="<?= h($s) ?>"><?= h($it['glyph'] ?: '○') ?></div>
      <div class="desc"><?= h($it['gloss'] ?? '') ?></div>
    </a>
    <?php endforeach; ?>
  </div>
</section>
<?php endforeach; ?>
<?php endif; ?>

<?php
page_end();
