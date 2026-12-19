<?php
declare(strict_types=1);
require_once __DIR__ . '/includes/core/layout.php';
require_once __DIR__ . '/includes/content.php';
page_start('关于 · ' . SITE_NAME, SITE_DESCRIPTION, '/about');
$stats = museum_stats();
?>
<section class="hall-head"><h1>关于</h1></section>
<p style="max-width:760px;margin:0 auto 48px;font-size:14px;color:var(--muted);line-height:2;">
<?= h(SITE_DESCRIPTION) ?>
</p>

<section style="max-width:960px;margin:0 auto;">
  <h2 style="font-size:15px;margin:0 0 24px;color:var(--ink);font-weight:600;">七馆概览</h2>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px;">
    <?php foreach (SCRIPTS as $s => $info): ?>
    <div style="border:1px solid var(--line);border-radius:8px;padding:20px;">
      <div style="display:flex;justify-content:space-between;align-items:baseline;margin:0 0 12px;">
        <div>
          <div style="font-size:14px;font-weight:600;color:var(--ink);"><?= h($info['zh']) ?></div>
          <div style="font-size:12px;color:var(--muted);"><?= h($info['en']) ?></div>
        </div>
        <div style="font-size:12px;color:var(--muted);"><?= $stats[$s]['count'] ?> 字形</div>
      </div>
      <p style="font-size:13px;color:var(--muted);line-height:1.8;margin:0;"><?= h(HALLS[$s]['description']) ?></p>
    </div>
    <?php endforeach; ?>
  </div>
</section>

<section style="max-width:960px;margin:48px auto 0;">
  <h2 style="font-size:15px;margin:0 0 24px;color:var(--ink);font-weight:600;">数据来源</h2>
  <div style="font-size:13px;color:var(--muted);line-height:1.9;">
    <p style="margin:0 0 12px;">字体：Noto 系列（SIL OFL 1.1）、AlariXuwasun Jurchen、BabelStone Khitan Small。</p>
    <p style="margin:0 0 12px;">数据：Gardiner 符号表（圣书体）、LAK/MZL 与 ePSD2（楔形）、Kane 2009（契丹）、金启孮《女真文辞典》1984（女真）、《蒙古字韵》（八思巴）、Unicode 15.0 names 与 Daniels &amp; Bright 1996（粟特）、Wikipedia 音值表（回鹘）。</p>
    <p style="margin:0;">所有收录字符均为 Unicode 标准字符，可自由复制、检索、用于设计。字体许可以各字体条款为准。</p>
  </div>
</section>

<?php
page_end();
