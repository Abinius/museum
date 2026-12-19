<?php
declare(strict_types=1);

require_once __DIR__ . '/includes/core/layout.php';
require_once __DIR__ . '/includes/content.php';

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

if ($q !== '' && rate_limited()) {
    http_response_code(429);
    page_start('请求过于频繁 · ' . SITE_NAME, '请求过于频繁，请稍后再试。', '/' . $S . '/', '', true);
    echo '<div class="empty">请求过于频繁，请稍后再试</div>';
    page_end();
    exit;
}

if ($q !== '') {
    $list  = search_items($S, $q);
    $wlist = search_words($S, $q);
} else {
    $list  = $items;
    $wlist = script_words($S);
}
if ($tag !== '') {
    $list = array_values(array_filter($list, fn($it) => in_array($tag, $it['tags'] ?? [], true)));
}
$axes = script_axes($S);
arsort($axes);

$matched = count($list);
$wmatched = count($wlist);
[$p, , $list, $phtml]   = paginate($list, 120, 'p', 'items');
[, , $wlist, $wphtml]   = paginate($wlist, 96, 'wp', 'words');

$title = BRAND_HEAD . ' · ' . $info['zh'] . ' · ' . $info['en'] . ($p > 1 ? ' · 第' . $p . '页' : '');
$desc  = HALLS[$S]['description'];
$faq   = HALLS[$S]['faq'];

page_start($title, $desc, '/' . $S . '/', script_font_css($S), false, $q === '' && $tag === '' ? [faq_ld($faq)] : []);
?>
<section class="hall-head">
  <h1><?= h(BRAND_HEAD) ?> · <?= h($info['zh']) ?></h1>
  <div class="hall-en"><?= h($info['en']) ?></div>
</section>

<form class="search-bar" method="get" action="/<?= h($S) ?>/">
  <input id="q" name="q" type="text" value="<?= h($q) ?>" placeholder="编号｜码位｜名称｜转写｜释义" autocomplete="off" autofocus>
  <?php if ($tag !== ''): ?><input type="hidden" name="tag" value="<?= h($tag) ?>"><?php endif; ?>
  <button class="btn btn-icon" type="submit" aria-label="搜索">
    <svg viewBox="0 0 1024 1024" width="18" height="18" aria-hidden="true" focusable="false"><path d="M361.130667 658.688a256 256 0 1 1 282.794666-44.672 42.496 42.496 0 0 0-10.368 14.933333c-0.853333 0.682667-1.621333 1.450667-2.389333 2.218667a42.666667 42.666667 0 0 0 0 60.330667l170.666667 170.666666a42.666667 42.666667 0 0 0 60.330666-60.330666l-142.762666-142.762667a341.333333 341.333333 0 1 0-169.344 99.242667 42.666667 42.666667 0 0 0-20.224-82.901334 254.762667 254.762667 0 0 1-168.704-16.725333z" fill="currentColor"/></svg>
  </button>
</form>

<?php if ($axes): ?>
<?php $pill_q = $q !== '' ? '?q=' . urlencode($q) : ''; ?>
<div class="catbar" aria-label="分类筛选">
  <a class="cpill<?= $tag === '' ? ' on' : '' ?>" href="/<?= h($S) ?>/<?= $pill_q ?>">全部<span class="n"><?= count($items) ?></span></a>
  <?php foreach ($axes as $t => $n): ?>
  <a class="cpill<?= $tag === $t ? ' on' : '' ?>" href="/<?= h($S) ?>/?tag=<?= urlencode($t) ?><?= $q !== '' ? '&q=' . urlencode($q) : '' ?>"><?= h($t) ?><span class="n"><?= $n ?></span></a>
  <?php endforeach; ?>
  <?php if (count($axes) > 4): ?>
  <button class="cpill cpill-more" id="tagMore" type="button" aria-haspopup="dialog" aria-controls="tagModal">更多<span class="n"><?= count($axes) ?></span></button>
  <?php endif; ?>
</div>

<div class="tag-modal" id="tagModal" hidden>
  <div class="tag-modal-mask" data-tagclose></div>
  <div class="tag-modal-box" role="dialog" aria-modal="true" aria-label="全部分类">
    <div class="tag-modal-head"><span>全部分类</span><button class="tag-modal-close" type="button" data-tagclose aria-label="关闭">&times;</button></div>
    <div class="tag-modal-list">
      <a class="cpill<?= $tag === '' ? ' on' : '' ?>" href="/<?= h($S) ?>/<?= $pill_q ?>">全部<span class="n"><?= count($items) ?></span></a>
      <?php foreach ($axes as $t => $n): ?>
      <a class="cpill<?= $tag === $t ? ' on' : '' ?>" href="/<?= h($S) ?>/?tag=<?= urlencode($t) ?><?= $q !== '' ? '&q=' . urlencode($q) : '' ?>"><?= h($t) ?><span class="n"><?= $n ?></span></a>
      <?php endforeach; ?>
    </div>
  </div>
</div>
<?php endif; ?>

<div class="count" aria-live="polite"><?= $matched ?> / <?= count($items) ?><a class="rand-link" href="<?= h(item_url($S, $items[array_rand($items)])) ?>">随机一字 →</a></div>

<?php if ($q === '' && $tag === ''): ?>
<section class="faq" aria-label="常见问题">
  <?= faq_html($faq, false) ?>
</section>
<?php endif; ?>

<?php if (!$matched && !$wmatched): ?>
<div class="empty">查无此符</div>
<?php endif; ?>
<?php if ($list): ?>
<div id="items">
<div class="grid">
<?php foreach ($list as $it):
    $glyph = (string) ($it['glyph'] ?? '');
    $id    = (string) ($it['id'] ?? '');
    $gloss = (string) ($it['gloss'] ?? '');
?>
  <a class="card" href="<?= h(item_url($S, $it)) ?>">
    <div class="g" data-script="<?= h($S) ?>"><?= h($glyph !== '' ? $glyph : '○') ?></div>
    <?php if ($id !== ''): ?><div class="id"><?= h($id) ?></div><?php endif; ?>
    <?php if ($gloss !== ''): ?><div class="desc"><?= h($gloss) ?></div><?php endif; ?>
  </a>
<?php endforeach; ?>
</div>
<?= $phtml ?>
</div>
<?php endif; ?>

<?php
// 词条区：蒙古字韵（spelling/rhyme/tone/chars）、契丹/栗特（seq/ids/tr/zh）、女真译语（zh/rd/cat）
// 超过 300 条只渲染前 300，避免超长页面；全量仍可检索
if ($wlist):
    $wshow = count($wlist) > 300 ? array_slice($wlist, 0, 300) : $wlist;
?>
<section class="words" id="words">
  <div class="seclabel"><span>詞條 · <?= $wmatched ?></span></div>
  <?php if (count($wlist) > 300): ?><div class="count">篇幅所限，仅展示前 300 条，其余请用上方搜索框检索</div><?php endif; ?>
  <div class="grid">
  <?php foreach ($wshow as $w):
      if (isset($w['spelling'])) {                       // 蒙古字韵：拼写/韵/调
          $head = (string) $w['spelling'];
          $sub  = $w['rhyme'] . ' ' . $w['tone'];
          $body = implode('', array_column($w['chars'] ?? [], 'char'));
          $isg  = true;
      } elseif (isset($w['seq'])) {                     // 契丹/栗特：字形串/转写
          $head = (string) $w['seq'];
          $sub  = (string) ($w['tr'] ?? '');
          $body = (string) ($w['zh'] ?? '');
          $isg  = true;
      } else {                                          // 女真译语：释义/门类
          $head = (string) ($w['zh'] ?? '');
          $sub  = (string) ($w['cat'] ?? '');
          $body = (string) ($w['rd'] ?? '');
          $isg  = false;
      }
  ?>
    <div class="card word-card" id="<?= word_key($w) ?>" data-script="<?= $isg ? h($S) : '' ?>">
      <div class="g"><?= h($head) ?></div>
      <div class="id"><?= h($sub) ?></div>
      <div class="desc"><?= isset($w['seq'])
          // 契丹词组：成分单字逐个回链（单字详情页 → 所在词）
          ? implode('', array_map(fn($kid, $g) => $kid === '' ? h($g)
                : '<a href="/' . h($S) . '/c/' . h((string) $kid) . '/">' . h($g) . '</a>',
                $w['ids'] ?? [], mb_str_split($w['seq'])))
          : h($body) ?></div>
    </div>
  <?php endforeach; ?>
  </div>
  <?= $wphtml ?>
</section>
<?php endif; ?>

<script src="/assets/hall.js?v=<?= ASSET_VER ?>"></script>
<?php
page_end();
