<?php
declare(strict_types=1);
require_once __DIR__ . '/includes/core/layout.php';
page_start('关于 · ' . SITE_NAME, SITE_DESCRIPTION, '/about');
?>
<section class="hall-head"><h1>关于</h1></section>
<p style="max-width:760px;margin:0 auto;font-size:13.5px;color:var(--muted);line-height:2.05;">
<?= h(SITE_DESCRIPTION) ?>
</p>
<?php
page_end();
