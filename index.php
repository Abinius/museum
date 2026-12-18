<?php
declare(strict_types=1);

require_once __DIR__ . '/includes/core/layout.php';

$stats = museum_stats();

$wing_glyph = [
    'egyptian'  => "\u{13000}",
    'cuneiform' => "\u{12000}",
    'phagspa'   => "\u{A840}",
    'uyghur'    => "\u{10F70}",
    'khitan'    => "\u{18B9D}",
    'jurchen'   => "\u{18E02}",
    'sogdian'   => "\u{10F30}",
];

// 首页只加载 7 个 1KB 级单字形子集，避免拖整包 TTF
$wing_fam = [
    'egyptian'  => 'NotoSansEgyptian',
    'cuneiform' => 'NotoSansCuneiform',
    'phagspa'   => 'NotoSansPhagsPa',
    'uyghur'    => 'NotoSerifOldUyghur',
    'khitan'    => 'KhitanSmallLinear',
    'jurchen'   => 'Jurchen',
    'sogdian'   => 'NotoSansSogdian',
];
// 姊妹馆（外链）使用独立字形子集，字体族名与 wing-*.woff2 对应
$sister = [
    'tangut' => ['fam' => 'TangutMVP',   'glyph' => "\u{17000}", 'zh' => '西夏文', 'en' => 'Tangut',  'url' => 'https://voue.cn'],
    'nyushu' => ['fam' => 'NyushuSerif', 'glyph' => "\u{1B170}", 'zh' => '女书',   'en' => 'Nüshu',  'url' => 'https://nyushu.voue.cn'],
];
$wing_faces = '';
foreach ($wing_fam as $s => $fam) {
    if (is_file(__DIR__ . "/fonts/wing-$s.woff2")) {
        $wing_faces .= "@font-face{font-family:'{$fam}';src:url('/fonts/wing-$s.woff2') format('woff2');font-display:swap;}";
    }
}
foreach ($sister as $s => $info) {
    if (is_file(__DIR__ . "/fonts/wing-$s.woff2")) {
        $wing_faces .= "@font-face{font-family:'{$info['fam']}';src:url('/fonts/wing-$s.woff2') format('woff2');font-display:swap;}";
    }
}

$total = array_sum(array_map(fn($v) => $v['count'], array_values($stats)));
$has = array_sum(array_map(fn($v) => (int) $v['has'], array_values($stats)));

page_start(SITE_TITLE, SITE_DESCRIPTION, '/', $wing_faces);
?>
<section class="hero">
  <p class="hero-latin"><?= h(HERO_TEXT) ?></p>
  <p class="hero-slogan">Museum of Lost Scripts</p>
  <p class="hero-stats"><?= $has ?> 种文字 · <b><?= number_format($total) ?></b> 个字形 · 读音与释义全量可检索</p>
</section>

<section class="wings" aria-label="各馆">
<?php foreach (SCRIPTS as $s => $info): $n = $stats[$s]['count']; ?>
  <a class="wing<?= $stats[$s]['has'] ? '' : ' wing-empty' ?>" href="/<?= h($s) ?>/">
    <div class="wing-glyph" data-script="<?= h($s) ?>"><?= $wing_glyph[$s] ?? '' ?></div>
    <h2><?= h($info['zh']) ?></h2>
    <div class="wing-en"><?= h($info['en']) ?></div>
    <div class="wing-stats"><?= $stats[$s]['has'] ? '<span>' . $n . ' 字形</span>' : '<span class="soon">待补</span>' ?></div>
  </a>
<?php endforeach; ?>
<?php foreach ($sister as $s => $info): ?>
  <a class="wing wing-ext" href="<?= h($info['url']) ?>" target="_blank" rel="noopener noreferrer">
    <span class="ext-mark" aria-hidden="true">↗</span>
    <div class="wing-glyph" data-script="<?= h($s) ?>"><?= $info['glyph'] ?></div>
    <h2><?= h($info['zh']) ?></h2>
    <div class="wing-en"><?= h($info['en']) ?></div>
    <div class="wing-stats"><span class="soon">姊妹馆</span></div>
  </a>
<?php endforeach; ?>
</section>

<section class="faq" aria-label="常见问题">
  <h2>常见问题</h2>
  <details name="faq" open><summary><span class="qno">Q1</span>什么是「死文字」？</summary><p>不再被任何母语社区日常使用的文字系统。它们曾经是活的语言：被书写、被朗读、被用来立契约与写情书——后来随政权更迭、信仰更替或社区消亡而停止使用。掌中珠只陈列「读得回来」的：已被破译、有辞书依据的文字系统。</p></details>
  <details name="faq"><summary><span class="qno">Q2</span>为什么叫「掌中珠」？</summary><p>名字借自 1190 年的《番汉合时掌中珠》——现存最早的死文字双语对照辞书，为复活一种正在死去的文字而写。我们把七套死文字做成同样「握在掌心」的对照馆。「死」在这里不是晦气，是事实陈述：最后一块泥板、最后一段铭文、最后一位译者。把死亡写清楚，是复活的第一步。</p></details>
  <details name="faq"><summary><span class="qno">Q3</span>这些文字是怎么选的？</summary><p>三个标准：一，已被破译（有可靠释读体系）；二，有完整数据（符号表、读音、辞书可查）；三，死因各不相同——神言死于信仰更迭，楔形死于替代，八思巴死于亡国，回鹘死于断层，契丹死于官学废止，女真死于无人可译，粟特死于丝路改道。七种死法，七个侧面。</p></details>
  <details name="faq"><summary><span class="qno">Q4</span>西夏文和女书在哪里？</summary><p>它们是煮梦纪的两座姊妹馆，各自有独立站：西夏文馆见 voue.cn，女书馆见 nyushu.voue.cn。掌中珠收录的是七套「非自研」古文字；姊妹馆是深耕的家园。</p></details>
  <details name="faq"><summary><span class="qno">Q5</span>这些字我能用吗？</summary><p>可以。所有收录字符均为 Unicode 标准字符（女真文为 2025 年 Unicode 18.0 新入版），可自由复制、检索、用于设计。字体许可以各字体条款为准（Noto 系列为 OFL 开源）。商用前请核对具体字体授权。</p></details>
  <details name="faq"><summary><span class="qno">Q6</span>死文字还能被「救活」吗？</summary><p>严格地说，不能——没有母语社区，语言就无法复活日常使用。但可以被「重新使用」：学术释读、艺术创作、游戏世界观、数字排版。女真文入版 Unicode 18.0 就是最好的例子：它不会重新被说，但会一直被看见。</p></details>
  <details name="faq"><summary><span class="qno">Q7</span>未破译的文字（如线性文字 A、哈拉帕符号）收录吗？</summary><p>不收。掌中珠的门槛是「读得回来」——没有可靠释读体系的文字属于另一座馆：未解之谜馆。我们只陈列已经醒来的。</p></details>
  <details name="faq"><summary><span class="qno">Q8</span>字体与数据来源是什么？</summary><p>字体：Noto 系列（SIL OFL 1.1）、AlariXuwasun Jurchen、BabelStone Khitan Small。数据：Gardiner 符号表（圣书体）、LAK/MZL 读音对照（楔形）、Kane 2009（契丹）、金启孮《女真文辞典》（1984）、Wikipedia 音值表（八思巴/回鹘）。馆内每一项数据均可回溯至公开学术来源。</p></details>
  <details name="faq"><summary><span class="qno">Q9</span>掌中珠和煮梦纪是什么关系？</summary><p>掌中珠是煮梦纪旗下的「消失的王朝文字馆」。煮梦纪致力于把冷门的文字做成热的文化——西夏文、女书、以及这座馆，都是同一场实验。</p></details>
  <details name="faq"><summary><span class="qno">Q10</span>以后会新增文字馆吗？</summary><p>会。候选名单里有佉卢文、玛雅圣文等已破译的古代文字系统。但有一条馆规不变：汉字不收——它没死，它的馆叫中国文字史。</p></details>
</section>

<script>
/* 手风琴：点开一个，其余自动折叠 */
document.addEventListener('toggle', function (e) {
  var d = e.target;
  if (d.tagName !== 'DETAILS' || !d.open || !d.name) return;
  document.querySelectorAll('details[name="' + d.name + '"][open]').forEach(function (o) {
    if (o !== d) o.open = false;
  });
}, true);
</script>

<?php
page_end();
