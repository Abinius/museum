<?php
declare(strict_types=1);

require_once __DIR__ . '/includes/core/layout.php';

preg_match('#^/([a-z]+)/c/((?:[0-9A-F]+)|(?:G[0-9A-F]+))/?$#', parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH), $m);
$S  = $m[1] ?? '';
$cp = strtoupper($m[2] ?? '');
if (!isset(SCRIPTS[$S])) {
    http_response_code(404);
    require __DIR__ . '/404.php';
    exit;
}
$GLOBALS['CUR_SCRIPT'] = $S;

$items = script_items($S);
$idx = null;
foreach ($items as $i => $it) {
    if (item_key($it) === $cp) {
        $idx = $i;
        break;
    }
}
if ($idx === null) {
    http_response_code(404);
    require __DIR__ . '/404.php';
    exit;
}
$it   = $items[$idx];
$prev = $idx > 0 ? $items[$idx - 1] : null;
$next = $idx < count($items) - 1 ? $items[$idx + 1] : null;
$info = SCRIPTS[$S];
$cps  = glyph_cps($it);
$ucp  = str_starts_with($cp, 'G') ? $cps : 'U+' . $cp;

$title = ($it['gloss'] ?: ($it['name'] ?: $ucp)) . ' · ' . $info['zh'] . ' · ' . SITE_NAME;
$desc  = mb_substr(trim(($it['gloss'] ?? '') . ' ' . ($it['name'] ?? '') . ' ' . $ucp), 0, 150, 'UTF-8');

page_start($title, $desc, item_url($S, $it), script_font_css($S));
?>
<section class="detail">
  <nav class="crumb" aria-label="面包屑"><a href="/<?= h($S) ?>/">← <?= h($info['zh']) ?></a></nav>
  <div class="big" data-script="<?= h($S) ?>"><?= h($it['glyph'] ?: '○') ?></div>
  <button class="btn btn-copy" id="copyGlyph" type="button" data-glyph="<?= h($it['glyph'] ?: '') ?>" data-cp="<?= h($ucp) ?>">复制字形</button>
  <?php if ($it['id']): ?><div class="mid"><?= h($it['id']) ?></div><?php endif; ?>
  <div class="uname"><?= h($ucp) ?><?= $it['name'] ? ' · ' . h($it['name']) : '' ?></div>
  <dl class="dl">
    <?php if ($it['gloss']): ?><dt>释义</dt><dd><?= h($it['gloss']) ?></dd><?php endif; ?>
    <?php if (($it['reading']['translit'] ?? '')): ?><dt>转写</dt><dd><?= h($it['reading']['translit']) ?></dd><?php endif; ?>
    <?php if (($it['reading']['ipa'] ?? '')): ?><dt>IPA</dt><dd><?= h($it['reading']['ipa']) ?></dd><?php endif; ?>
    <?php if (!empty($it['reading']['values'])): ?><dt>读音</dt><dd><?= h(implode(' · ', $it['reading']['values'])) ?></dd><?php endif; ?>
    <?php $ext_label = ['gloss_en' => '英译', 'lemmas' => '词目', 'in_words' => '所在词', 'rad' => '部首', 'strokes' => '笔画', 'nc' => '词条号', 'freq' => '词频', 'ref' => '出处', 'sem' => '语义类', 'cat' => '类别', 'kane' => 'Kane 编号', 'type' => '类型', 'mean' => '义', 'in_spellings' => '所在拼写', 'compound' => '合体']; ?>
    <?php if (!empty($it['ext']['in_words'])): // 所在词：契丹 {no,seq,zh} 回链词条卡；楔形 {g,w,def} 纯文本 ?>
    <dt>所在词</dt><dd><?= implode("\n", array_map(fn($w) => isset($w['no'])
        ? '<a href="/' . h($S) . '/?q=' . rawurlencode($w['seq']) . '#w' . (int) $w['no'] . '">' . h($w['seq'] . ' ' . $w['zh']) . '</a>'
        : h($w['g'] . ' ' . $w['w'] . ' — ' . $w['def']), $it['ext']['in_words'])) ?></dd>
    <?php unset($it['ext']['in_words']); endif; ?>
    <?php foreach (($it['ext'] ?? []) as $k => $v): if ($v === '' || $v === null || is_bool($v) || $k === 'src') continue;
      if (is_array($v)):
        $rows = array_values(array_filter(array_map(fn($r) => is_array($r) ? implode(' — ', array_filter(array_map('strval', $r))) : (string) $r, $v)));
        if (!$rows) continue; ?>
    <dt><?= h($ext_label[$k] ?? $k) ?></dt><dd><?= h(implode("\n", array_unique($rows))) ?></dd>
    <?php else: ?>
    <dt><?= h($ext_label[$k] ?? $k) ?></dt><dd><?= h((string) $v) ?></dd>
    <?php endif; endforeach; ?>
    <?php if ($it['tags']): ?><dt>分类</dt><dd><?= h(implode(' · ', $it['tags'])) ?></dd><?php endif; ?>
  </dl>
  <div class="stepper">
    <?php if ($prev): ?><a class="prev" href="<?= h(item_url($S, $prev)) ?>" rel="prev">← <?= h($prev['gloss'] ?: ($prev['name'] ?: glyph_cps($prev))) ?></a><?php endif; ?>
    <?php if ($next): ?><a class="next" href="<?= h(item_url($S, $next)) ?>" rel="next"><?= h($next['gloss'] ?: ($next['name'] ?: glyph_cps($next))) ?> →</a><?php endif; ?>
  </div>
</section>

<script>
(function () {
  var b = document.getElementById('copyGlyph');
  if (!b) return;
  b.addEventListener('click', function () {
    var t = (b.dataset.glyph || '') + ' ' + (b.dataset.cp || '');
    function done() { b.textContent = '已复制 ✓'; setTimeout(function () { b.textContent = '复制字形'; }, 1500); }
    function fallback() {
      var ta = document.createElement('textarea');
      ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta); done();
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(t).then(done, fallback);
    } else {
      fallback();
    }
  });
})();
</script>

<?php
page_end();
