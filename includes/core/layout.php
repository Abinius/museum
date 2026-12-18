<?php
declare(strict_types=1);

require_once __DIR__ . '/data.php';

function abs_url(string $path): string
{
    if (preg_match('#^https?://#i', $path)) {
        return $path;
    }
    return SITE_URL . '/' . ltrim($path, '/');
}

/** 输出 <head> + 站点头部。$fonts=额外 @font-face 声明 */
function page_start(string $title, string $desc, string $canonical, string $fonts = '', bool $noindex = false): void
{
    $canon = abs_url($canonical);
    $ogImg = abs_url(OG_IMAGE);
    ?><!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title><?= h($title) ?></title>
<?php if ($canonical !== ''): ?>
<link rel="canonical" href="<?= h($canon) ?>">
<?php endif; ?>
<?php if ($noindex): ?>
<meta name="robots" content="noindex, nofollow">
<?php endif; ?>
<meta name="description" content="<?= h($desc) ?>">
<?php if (SITE_KEYWORDS !== ''): ?>
<meta name="keywords" content="<?= h(SITE_KEYWORDS) ?>">
<?php endif; ?>
<meta property="og:title" content="<?= h($title) ?>">
<meta property="og:description" content="<?= h($desc) ?>">
<meta property="og:image" content="<?= h($ogImg) ?>">
<?php if ($canonical !== ''): ?>
<meta property="og:url" content="<?= h($canon) ?>">
<?php endif; ?>
<meta property="og:type" content="<?= h(OG_TYPE) ?>">
<meta property="og:locale" content="zh_CN">
<meta property="og:site_name" content="<?= h(SITE_NAME) ?>">
<meta name="twitter:card" content="<?= h(TWITTER_CARD) ?>">
<meta name="twitter:title" content="<?= h($title) ?>">
<meta name="twitter:description" content="<?= h($desc) ?>">
<meta name="twitter:image" content="<?= h($ogImg) ?>">
<script type="application/ld+json"><?= json_encode([
    '@context' => 'https://schema.org',
    '@type' => 'WebSite',
    'name' => SITE_NAME,
    'alternateName' => BRAND,
    'url' => SITE_URL . '/',
    'inLanguage' => 'zh-CN',
    'description' => SITE_DESCRIPTION,
], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?></script>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="/assets/style.css?v=<?= ASSET_VER ?>">
<?php if ($fonts !== ''): ?>
<style><?= $fonts ?></style>
<?php endif; ?>
<script>window.__POSTER_BG=<?= json_encode(poster_bg_pool(), JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE) ?>;window.__POSTER_META=<?= json_encode(['name'=>SITE_NAME,'host'=>(string) (parse_url(SITE_URL, PHP_URL_HOST) ?: ''),'dv'=>data_version()], JSON_UNESCAPED_UNICODE) ?>;</script>
</head>
<body>
<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="/" aria-label="返回首页"><span class="brand-mark" aria-hidden="true"><?= h(BRAND) ?><?php if (preg_match('/^[\x20-\x7e]+$/', BRAND)): ?><em>.</em><?php endif; ?></span><span class="brand-sub"><?= h(trim(ltrim(trim(mb_substr(SITE_NAME, mb_strlen(BRAND))), ' ·')) ?: SITE_NAME) ?></span></a>
    <nav class="topnav" aria-label="馆">
      <?php foreach (SCRIPTS as $s => $info): ?>
      <a href="/<?= h($s) ?>/"<?= (($GLOBALS['CUR_SCRIPT'] ?? '') === $s) ? ' class="on" aria-current="page"' : '' ?>><?= h($info['zh']) ?></a>
      <?php endforeach; ?>
    </nav>
    <button class="nav-burger" id="navBurger" type="button" aria-label="打开菜单" aria-expanded="false" aria-controls="navOverlay"><span></span><span></span><span></span></button>
  </div>
</header>
<div class="nav-overlay" id="navOverlay" hidden>
  <button class="nav-close" type="button" data-navclose aria-label="关闭菜单">&times;</button>
  <nav class="nav-full" aria-label="站内菜单">
    <a href="/"<?= ($GLOBALS['CUR_SCRIPT'] ?? '') === '' ? ' class="on"' : '' ?>>首页</a>
    <?php foreach (SCRIPTS as $s => $info): ?>
    <a href="/<?= h($s) ?>/"<?= (($GLOBALS['CUR_SCRIPT'] ?? '') === $s) ? ' class="on"' : '' ?>><?= h($info['zh']) ?></a>
    <?php endforeach; ?>
    <a href="/about">关于本馆</a>
    <a href="/compare">对照检索</a>
  </nav>
</div>
<main class="container main">
<?php
}

function page_end(): void
{
    ?></main>
<footer class="site-footer">
  <div class="container">
    <div class="colophon">
      <?php if (SITE_COPYRIGHT !== ''): ?><p class="brand-line"><?= h(SITE_COPYRIGHT) ?></p><?php endif; ?>
      <p class="credit">字体与数据 Noto × 5 · BabelStone Khitan Small（均 OFL-1.1） · AlariXuwasun Jurchen · Gardiner · LAK/MZL · Kane 2009 · 古今文字集成 · UCD</p>
      <?php if (ICP_BEIAN !== '' || GONGAN_BEIAN !== ''): ?>
      <p class="beian">
        <?php if (ICP_BEIAN !== ''): ?><a href="<?= h(ICP_URL) ?>" target="_blank" rel="noopener noreferrer"><?= h(ICP_BEIAN) ?></a><?php endif; ?>
        <?php if (GONGAN_BEIAN !== ''): ?><a href="<?= h(GONGAN_URL) ?>" target="_blank" rel="noopener noreferrer"><?= h(GONGAN_BEIAN) ?></a><?php endif; ?>
      </p>
      <?php endif; ?>
      <?php if ($fl = friend_links()): ?>
      <p class="credit">友情链接：<?php foreach ($fl as $i => $f): ?><?= $i > 0 ? ' · ' : '' ?><a href="<?= h($f['url']) ?>" target="_blank" rel="noopener noreferrer"><?= h($f['name']) ?></a><?php endforeach; ?></p>
      <?php endif; ?>
    </div>
  </div>
</footer>
<script>
(function(){
  var b=document.getElementById('navBurger'),o=document.getElementById('navOverlay');
  if(!b||!o)return;
  function close(){o.hidden=true;document.body.classList.remove('nav-lock');b.setAttribute('aria-expanded','false');}
  b.addEventListener('click',function(){o.hidden=false;document.body.classList.add('nav-lock');b.setAttribute('aria-expanded','true');});
  o.addEventListener('click',function(e){
    if(e.target.closest('[data-navclose]')||e.target.closest('.nav-full a'))close();
  });
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!o.hidden)close();});
})();
</script>
</body>
</html>
<?php
}

/** 某馆 @font-face 声明块；回鹘馆数据为粟特码位，附 Sogdian 字体兜底 */
function script_font_css(string $script): string
{
    $families = [
        'egyptian'  => ['NotoSansEgyptian', 'fonts/NotoSansEgyptianHieroglyphs-Regular.ttf', 'truetype'],
        'cuneiform' => ['NotoSansCuneiform', 'fonts/NotoSansCuneiform-Regular.ttf', 'truetype'],
        'phagspa'   => ['NotoSansPhagsPa', 'fonts/NotoSansPhagsPa-Regular.ttf', 'truetype'],
        'uyghur'    => ['NotoSerifOldUyghur', 'fonts/NotoSerifOldUyghur-Regular.ttf', 'truetype'],
        'khitan'    => ['KhitanSmallLinear', 'fonts/KhitanSmallLinear.ttf', 'truetype'],
        'jurchen'   => ['Jurchen', 'fonts/AlariXuwasunJurchen-Regular.otf', 'opentype'],
        'sogdian'   => ['NotoSansSogdian', 'fonts/NotoSansSogdian-Regular.ttf', 'truetype'],
    ];
    if (!isset($families[$script])) {
        return '';
    }
    $out = [];
    [$fam, $file, $fmt] = $families[$script];
    $out[] = "@font-face{font-family:'{$fam}';src:url('/{$file}') format('{$fmt}');font-display:swap;}";
    if ($script === 'uyghur') {
        [, $sf, $sfmt] = $families['sogdian'];
        $out[] = "@font-face{font-family:'NotoSansSogdian';src:url('/{$sf}') format('{$sfmt}');font-display:swap;}";
    }
    return implode('', $out);
}
