<?php
declare(strict_types=1);

require_once __DIR__ . '/includes/core/layout.php';

$script = $_SERVER['SCRIPT_NAME'] ?? '';
preg_match('#^/([a-z]+)/?$#', parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH), $m);
$S = $m[1] ?? '';
if (!isset(SCRIPTS[$S])) {
    http_response_code(404);
    require __DIR__ . '/404.php';
    exit;
}
$GLOBALS['CUR_SCRIPT'] = $S;

$info  = SCRIPTS[$S];
$meta  = script_meta($S);
$items = script_items($S);
$q     = mb_substr(trim((string) ($_GET['q'] ?? '')), 0, 100, 'UTF-8');
$tag   = trim((string) ($_GET['tag'] ?? ''));

$list = $q !== '' ? search_items($S, $q) : $items;
if ($tag !== '') {
    $list = array_values(array_filter($list, fn($it) => in_array($tag, $it['tags'] ?? [], true)));
}
$axes = script_axes($S);
arsort($axes);

$title = $info['zh'] . ' · ' . SITE_NAME;
$desc  = ($meta['description'] ?? '') !== '' ? (string) $meta['description'] : $info['zh'] . '字形、读音与释义。';

page_start($title, $desc, '/' . $S . '/', script_font_css($S));
?>
<section class="hall-head">
  <h1><?= h($info['zh']) ?></h1>
  <div class="hall-en"><?= h($info['en']) ?></div>
</section>

<form class="search-bar" method="get" action="/<?= h($S) ?>/">
  <input id="q" name="q" type="text" value="<?= h($q) ?>" placeholder="编号｜码位｜名称｜转写｜释义" autocomplete="off" autofocus>
  <?php if ($tag !== ''): ?><input type="hidden" name="tag" value="<?= h($tag) ?>"><?php endif; ?>
  <button class="btn" type="submit">查询</button>
</form>

<?php if ($axes): ?>
<div class="catbar" aria-label="分类筛选">
  <a class="cpill<?= $tag === '' ? ' on' : '' ?>" href="/<?= h($S) ?>/<?= $q !== '' ? '?q=' . urlencode($q) : '' ?>">全部<span class="n"><?= count($items) ?></span></a>
  <?php foreach ($axes as $t => $n): ?>
  <a class="cpill<?= $tag === $t ? ' on' : '' ?>" href="/<?= h($S) ?>/?tag=<?= urlencode($t) ?><?= $q !== '' ? '&q=' . urlencode($q) : '' ?>"><?= h($t) ?><span class="n"><?= $n ?></span></a>
  <?php endforeach; ?>
</div>
<?php endif; ?>

<div class="count" aria-live="polite"><?= count($list) ?> / <?= count($items) ?></div>

<?php if (!$list): ?>
<div class="empty">查无此符</div>
<?php else: ?>
<div class="grid">
<?php foreach ($list as $it):
    $glyph = (string) ($it['glyph'] ?? '');
    $id    = (string) ($it['id'] ?? '');
    $gloss = (string) ($it['gloss'] ?? '');
?>
  <div class="card" role="button" tabindex="0" data-cp="<?= h((string) ($it['cp'] ?? '')) ?>">
    <div class="g" data-script="<?= h($S) ?>"><?= h($glyph !== '' ? $glyph : '○') ?></div>
    <?php if ($id !== ''): ?><div class="id"><?= h($id) ?></div><?php endif; ?>
    <?php if ($gloss !== ''): ?><div class="desc"><?= h($gloss) ?></div><?php endif; ?>
  </div>
<?php endforeach; ?>
</div>
<?php endif; ?>

<?php if ($items): ?>
<script type="application/json" id="hall-data"><?= json_encode(array_map(fn($it) => [
    'cp' => $it['cp'] ?? '', 'id' => $it['id'] ?? '', 'name' => $it['name'] ?? '',
    'glyph' => $it['glyph'] ?? '', 'gloss' => $it['gloss'] ?? '',
    'reading' => $it['reading'] ?? [], 'ext' => $it['ext'] ?? [],
], $items), JSON_UNESCAPED_UNICODE) ?></script>
<div id="modal" role="dialog" aria-modal="true" aria-label="符号详情">
  <div class="sheet">
    <button class="close" type="button" aria-label="关闭">×</button>
    <div class="mnav">
      <button type="button" class="prev" aria-label="上一个">←</button>
      <button type="button" class="next" aria-label="下一个">→</button>
    </div>
    <div class="big" id="m-g" data-script="<?= h($S) ?>"></div>
    <div class="mid" id="m-id"></div>
    <div class="uname" id="m-un"></div>
    <dl class="dl" id="m-dl"></dl>
  </div>
</div>
<script src="/assets/hall.js?v=<?= ASSET_VER ?>"></script>
<?php endif; ?>

<?php
page_end();
