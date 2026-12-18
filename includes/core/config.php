<?php
declare(strict_types=1);

/**
 * museum.voue.cn — 统一配置：读取站点根 .env（KEY=VALUE，# 注释，支持引号）。
 */
function museum_load_env(string $file): array
{
    $out = [];
    if (!is_file($file)) {
        return $out;
    }
    foreach (file($file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [] as $line) {
        $line = trim($line);
        if ($line === '' || $line[0] === '#' || !str_contains($line, '=')) {
            continue;
        }
        [$k, $v] = explode('=', $line, 2);
        $v = trim($v);
        if (strlen($v) >= 2 && (($v[0] === '"' && $v[-1] === '"') || ($v[0] === "'" && $v[-1] === "'"))) {
            $v = substr($v, 1, -1);
        }
        $out[trim($k)] = $v;
    }
    return $out;
}

$ENV = museum_load_env(dirname(__DIR__, 2) . '/.env');

function cfg(string $key, string $default = ''): string
{
    global $ENV;
    return $ENV[$key] ?? $default;
}

/** HTML 转义 */
function h(string|int|float|null $s): string
{
    return htmlspecialchars((string) $s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

/** 基础限流：按 IP 窗口计数（APCu 优先，回退文件计数）。超限返回 true。 */
function rate_limited(): bool
{
    $limit = (int) cfg('RATE_LIMIT_PER_MIN', '600');
    if ($limit <= 0) {
        return false;
    }
    $ip = (string) ($_SERVER['REMOTE_ADDR'] ?? 'unknown');
    $window = 60;
    $now = time();

    if (function_exists('apcu_fetch')) {
        $key = 'museum_rl:' . $ip;
        $start = (int) apcu_fetch($key . ':t', $ok);
        if (!$ok || $now - $start >= $window) {
            apcu_store($key . ':t', $now, $window);
            apcu_store($key, 1, $window);
            return false;
        }
        $n = (int) apcu_inc($key);
        if ($n === false) {
            apcu_store($key, 1, $window);
            $n = 1;
        }
        return $n > $limit;
    }

    $dir = rtrim(sys_get_temp_dir(), '/\\') . '/museum-ratelimit';
    if (!is_dir($dir) && !@mkdir($dir, 0700, true) && !is_dir($dir)) {
        return false;
    }
    $f = $dir . '/' . md5($ip);
    $fh = @fopen($f, 'c+');
    if ($fh === false) {
        return false;
    }
    flock($fh, LOCK_EX);
    $d = json_decode((string) stream_get_contents($fh), true);
    $n = is_array($d) ? (int) ($d['n'] ?? 0) : 0;
    $ts = is_array($d) ? (int) ($d['t'] ?? 0) : 0;
    if ($now - $ts >= $window) {
        $n = 0;
        $ts = $now;
    }
    $n++;
    rewind($fh);
    ftruncate($fh, 0);
    fwrite($fh, json_encode(['n' => $n, 't' => $ts]));
    flock($fh, LOCK_UN);
    fclose($fh);
    return $n > $limit;
}

/** 友链：「站名|URL, 站名2|URL2」 */
function friend_links(): array
{
    $out = [];
    foreach (explode(',', cfg('FRIEND_LINKS', '')) as $pair) {
        $parts = explode('|', $pair, 2);
        if (count($parts) === 2 && trim($parts[0]) !== '' && preg_match('#^https?://#i', trim($parts[1]))) {
            $out[] = ['name' => trim($parts[0]), 'url' => trim($parts[1])];
        }
    }
    return $out;
}

define('SITE_URL', rtrim(cfg('SITE_URL', 'http://127.0.0.1:8091'), '/'));
define('BRAND', cfg('BRAND', 'museum'));
define('HERO_TEXT', cfg('HERO_TEXT', '掌中珠 · 古文字'));
define('BRAND_HEAD', explode(' · ', HERO_TEXT)[0]);
define('SITE_NAME', cfg('SITE_NAME', '掌中珠 · 古文字馆'));
define('SITE_TITLE', cfg('SITE_TITLE', '掌中珠 · 古文字馆 — 七种死文字查询'));
define('SITE_COPYRIGHT', cfg('SITE_COPYRIGHT', ''));
define('SITE_DESCRIPTION', cfg('SITE_DESCRIPTION', '圣书体、楔形文字、八思巴、回鹘、契丹小字、女真文、粟特文的字形、读音与释义。'));
define('SITE_KEYWORDS', cfg('SITE_KEYWORDS', ''));
define('OG_IMAGE', cfg('OG_IMAGE', '/og-image.png'));
define('OG_TYPE', cfg('OG_TYPE', 'website'));
define('TWITTER_CARD', cfg('TWITTER_CARD', 'summary_large_image'));
define('ICP_BEIAN', cfg('ICP_BEIAN', ''));
define('ICP_URL', cfg('ICP_URL', 'https://beian.miit.gov.cn/'));
define('GONGAN_BEIAN', cfg('GONGAN_BEIAN', ''));
define('GONGAN_URL', cfg('GONGAN_URL', 'https://beian.mps.gov.cn/'));
define('ENV_DATA_VERSION', cfg('DATA_VERSION', ''));
define('OG_TITLE', cfg('OG_TITLE', SITE_TITLE));
define('OG_DESCRIPTION', cfg('OG_DESCRIPTION', SITE_DESCRIPTION));
define('ASSET_VER', cfg('ASSET_VER', '1'));

function poster_bg_pool(): array
{
    static $c = null;
    if ($c !== null) {
        return $c;
    }
    return $c = ['default' => array_values(array_filter(array_map('trim', explode('|', cfg('POSTER_BG', '')))))];
}
