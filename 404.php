<?php
declare(strict_types=1);
require_once __DIR__ . '/includes/core/layout.php';
page_start('404 · ' . SITE_NAME, SITE_DESCRIPTION, '/', '', true);
?>
<section class="hero"><p class="hero-latin">查无此页</p></section>
<p class="empty"><a href="/" style="color:var(--gold)">← 返回首页</a></p>
<?php
page_end();
