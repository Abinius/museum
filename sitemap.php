<?php
declare(strict_types=1);
require_once __DIR__ . '/includes/core/layout.php';
header('Content-Type: application/xml; charset=utf-8');
$urls = [SITE_URL . '/'];
foreach (array_keys(SCRIPTS) as $s) {
    $items = script_items($s);
    if (!$items) {
        continue;
    }
    $urls[] = SITE_URL . '/' . $s . '/';
    foreach ($items as $it) {
        if (($it['cp'] ?? '') !== '') {
            $urls[] = SITE_URL . '/' . $s . '/c/' . strtoupper((string) $it['cp']) . '/';
        }
    }
}
$urls[] = SITE_URL . '/about';
$urls[] = SITE_URL . '/compare';
echo '<?xml version="1.0" encoding="UTF-8"?>' . "\n";
echo '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' . "\n";
foreach ($urls as $u) {
    echo '<url><loc>' . h($u) . '</loc></url>' . "\n";
}
echo '</urlset>' . "\n";
