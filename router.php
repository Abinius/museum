<?php
// 本地测试路由（php -S 127.0.0.1:8091 router.php）
require_once __DIR__ . '/includes/core/data.php';

$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);

if (str_contains($path, '.env')) {
    http_response_code(403);
    exit('forbidden');
}

// 路由表（先于静态文件检查，避免 /about 等被同名目录误吞）
$routes = [
    '/sitemap.xml' => 'sitemap.php',
    '/about'       => 'about.php',
    '/compare'     => 'compare.php',
];
foreach ($routes as $prefix => $file) {
    if ($path === $prefix || $path === $prefix . '/') {
        require __DIR__ . '/' . $file;
        return true;
    }
}

if (preg_match('#^/([a-z]+)/c/(?:[0-9A-F]+|G[0-9A-F]+)/?$#', $path) && preg_match('#^/([a-z]+)/#', $path, $sm) && in_array($sm[1], array_keys(SCRIPTS), true)) {
    require __DIR__ . '/detail.php';
    return true;
}

if (preg_match('#^/([a-z]+)/?$#', $path, $m) && in_array($m[1], array_keys(SCRIPTS), true)) {
    require __DIR__ . '/hall.php';
    return true;
}

// 静态文件直接返回
if ($path !== '/' && is_file(__DIR__ . $path)) {
    return false;
}

if ($path === '/') {
    require __DIR__ . '/index.php';
    return true;
}

http_response_code(404);
require __DIR__ . '/404.php';
return true;
