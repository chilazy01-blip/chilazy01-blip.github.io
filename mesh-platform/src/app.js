'use strict';
(function () {
  var DB = window.MESH_DATA;
  var D = DB;
  var MB = window.MeshBriefing;
  var reportBase = '#report/' + D.site.reportId + '/';
  var current = { area: 'report', page: 'overview', report: D.site.reportId };
  var filters = { family: 'all', matrix: 'all', layer: 'L4', query: '', source: 'all' };
  var presenting = false;
  var toastTimer;
  var main = document.getElementById('main-view');
  var dialog = document.getElementById('evidence-dialog');
  var projectKeys = D.projects.map(function (p) { return p.id; });
  var pageKeys = ['overview'].concat(projectKeys, ['matrix', 'next']);
  var pageNames = { overview: '调研结论', matrix: '九层对照', next: '结论与下一步' };
  D.projects.forEach(function (p) { pageNames[p.id] = p.name; });
  function h(value) { return String(value == null ? '' : value).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'); }
  function project(id) { return D.projects.find(function (p) { return p.id === id; }); }
  function permalink(key, file, line) { var r = D.sources.projects.find(function (p) { return p.key === key; }); return 'https://github.com/' + r.repo + '/blob/' + r.sha + '/' + file + (line ? '#L' + line : ''); }
  function external(url, text, cls) { return '<a class="' + (cls || '') + '" href="' + h(url) + '" target="_blank" rel="noopener noreferrer">' + h(text) + '</a>'; }
  function tag(text, cls) { return '<span class="tag ' + (cls || '') + '">' + h(text) + '</span>'; }
  function firstPage(r) { return r && r.kind === 'briefing' ? r.slides[0].id : 'overview'; }
  function reportURL(id) { return '#report/' + id + '/' + firstPage(DB.reportMap[id]); }
  function reportSwitch(id) {
    return '<nav class="report-switch" aria-label="切换汇报版本"><span>汇报版本</span>' + DB.reportIndex.map(function (r,i) { return '<a href="' + reportURL(r.id) + '"' + (r.id === id ? ' aria-current="page"' : '') + '>' + h(r.date.slice(5).replace('-','.')) + ' ' + h(r.shortTitle || (r.id === '2026-12-04' ? '基础层接口' : r.id === '2026-12-01' ? '架构参照' : '首次调研')) + (i === 0 ? '（本期）' : '') + '</a>'; }).join('') + '</nav>';
  }
  function breadcrumb(page) { return '<div class="breadcrumb"><span>首次汇报</span><span>2026.11.28</span><span>' + h(page) + '</span></div>'; }
  function heading(eyebrow, title, text) { return '<div class="page-intro"><span class="eyebrow">' + h(eyebrow) + '</span><h1>' + h(title) + '</h1><p>' + h(text) + '</p></div>'; }
  function sectionHeading(title, text, extra) { return '<div class="section-heading"><div><h2>' + h(title) + '</h2>' + (text ? '<p>' + h(text) + '</p>' : '') + '</div>' + (extra || '') + '</div>'; }
  function graphSVG(p, prefix) {
    var g = p.graph;
    var gid = (prefix || 'view') + '-' + p.id;
    var nodes = {};
    g.nodes.forEach(function (n) { nodes[n[0]] = { id: n[0], x: n[1], y: n[2], w: 200, height: 68, labels: n[3], kind: n[4] }; });
    var edgeMarkup = g.edges.map(function (edge) {
      var a = nodes[edge[0]], b = nodes[edge[1]], feedback = edge[2] === 'feedback', path;
      var ax = a.x + a.w / 2, ay = a.y + a.height / 2, bx = b.x + b.w / 2, by = b.y + b.height / 2;
      if (p.id === 'mada' && a.id === 'core' && b.id === 'session') {
        path = 'M360 88 L475 88 L475 244 L360 244 L360 265';
      } else if (!feedback && Math.abs(ay - by) < 12) {
        var sx = ax < bx ? a.x + a.w : a.x, ex = ax < bx ? b.x : b.x + b.w;
        path = 'M' + sx + ' ' + ay + ' L' + ex + ' ' + by;
      } else if (!feedback && Math.abs(ax - bx) < 12) {
        var sy = ay < by ? a.y + a.height : a.y, ey = ay < by ? b.y : b.y + b.height;
        path = 'M' + ax + ' ' + sy + ' L' + bx + ' ' + ey;
      } else if (!feedback && by > ay) {
        var start = a.y + a.height, end = b.y, mid = (start + end) / 2;
        path = 'M' + ax + ' ' + start + ' L' + ax + ' ' + mid + ' L' + bx + ' ' + mid + ' L' + bx + ' ' + end;
      } else {
        var sx2 = a.x, sy2 = ay, ex2 = b.x + b.w, ey2 = by;
        var lift = Math.min(sy2, ey2) - 30;
        path = 'M' + sx2 + ' ' + sy2 + ' C' + (sx2 - 25) + ' ' + lift + ' ' + (ex2 + 25) + ' ' + lift + ' ' + ex2 + ' ' + ey2;
      }
      return '<path class="diagram-edge' + (feedback ? ' feedback' : '') + '" d="' + path + '" marker-end="url(#' + gid + (feedback ? '-feedback' : '-arrow') + ')"/>';
    }).join('');
    var nodeMarkup = Object.keys(nodes).map(function (id) {
      var n = nodes[id];
      return '<g class="graph-node ' + n.kind + '" transform="translate(' + n.x + ' ' + n.y + ')"><rect class="node-box" width="' + n.w + '" height="' + n.height + '" rx="9"/><text x="100" y="28" text-anchor="middle" class="node-primary">' + h(n.labels[0]) + '</text><text x="100" y="49" text-anchor="middle" class="node-secondary">' + h(n.labels[1]) + '</text></g>';
    }).join('');
    return '<svg class="architecture-svg" viewBox="0 0 720 ' + g.height + '" role="img" aria-labelledby="' + gid + '-title ' + gid + '-desc"><title id="' + gid + '-title">' + h(p.name) + ' 架构示意图</title><desc id="' + gid + '-desc">' + h(p.description) + ' 虚线表示诊断或修复反馈。</desc><defs><marker id="' + gid + '-arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#a5bcc9"/></marker><marker id="' + gid + '-feedback" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#398a82"/></marker></defs>' + edgeMarkup + nodeMarkup + '</svg>';
  }
  function meshArt() {
    return '<svg class="hero-mesh" viewBox="0 0 400 300" aria-hidden="true"><g fill="none" stroke="#6ac6d0" stroke-width="1"><path d="m55 180 53-76 84-22 91 16 56 85-47 74-121 15-95-38Z M55 180l116 92 21-190 100 175L108 104l231 79L76 234 283 98 171 272 55 180l137-98 147 101-168 89 112-174-207 136 32-130 184 153 47-74M108 104l63 168M55 180l228-82M76 234l116-152M55 180l237 77"/></g><g fill="#9ce3e6"><circle cx="55" cy="180" r="3"/><circle cx="108" cy="104" r="3"/><circle cx="192" cy="82" r="3"/><circle cx="283" cy="98" r="3"/><circle cx="339" cy="183" r="3"/><circle cx="292" cy="257" r="3"/><circle cx="171" cy="272" r="3"/><circle cx="76" cy="234" r="3"/></g></svg>';
  }
  function pills(items, selected, name) {
    return '<div class="filter-pills" role="group" aria-label="' + h(name === 'family' ? '项目分类' : '架构层筛选') + '">' + items.map(function (item) { return '<button class="filter-pill" data-filter="' + name + '" data-value="' + item[0] + '" aria-pressed="' + (selected === item[0]) + '" type="button">' + item[1] + '</button>'; }).join('') + '</div>';
  }
  function workRows(family) {
    return D.projects.filter(function (p) { return family === 'all' || p.family === family; }).map(function (p) {
      return '<a class="work-card" href="' + reportBase + p.id + '"><div><div class="work-title">' + h(p.name) + '</div><div class="work-family">' + h(p.familyLabel) + ' · ' + h(p.short) + '</div></div><p class="work-desc">' + h(p.tagline) + '</p><span class="work-open">查看架构</span></a>';
    }).join('');
  }
  function overview(print) {
    var body = breadcrumb('调研结论') + '<section class="hero">' + meshArt() + '<div class="eyebrow">首次汇报 · 架构调研 ' + tag('源码与文档对照') + '</div><h1>' + h(D.summary.headline) + '</h1><p>' + h(D.summary.intro) + '</p><div class="hero-bottom"><div class="hero-meta">调研日期 2026.11.28 · 五个主要项目</div><a class="button" href="' + reportBase + 'meshkit">进入架构拆解</a></div></section>';
    body += '<section class="stats-strip" aria-label="本次调研范围">' + D.summary.stats.map(function (s) { return '<div class="stat"><strong>' + s[0] + '</strong><span>' + s[1] + '</span></div>'; }).join('') + '</section>';
    body += '<section class="section-block">' + sectionHeading('这次调研说明了什么', '先区分软件围绕什么组织，再比较相同名称下的不同机制。') + '<p class="conclusion-line">' + h(D.summary.conclusion) + '</p><div class="finding-grid">' + D.summary.findings.map(function (f) { return '<article class="finding"><span class="label">' + h(f.label) + '</span><h3>' + h(f.title) + '</h3><p>' + h(f.text) + '</p></article>'; }).join('') + '</div></section>';
    body += '<section class="section-block">' + sectionHeading('五个项目，两类架构参照', '网格基础设施与 AI 编排，分别对照平台的不同职责。', pills([['all', '全部项目'], ['kernel', '网格基础设施'], ['agent', 'AI 编排']], print ? 'all' : filters.family, 'family')) + '<div class="work-list" id="' + (print ? 'print-' : '') + 'work-list">' + workRows(print ? 'all' : filters.family) + '</div></section>';
    body += '<div class="scope-note"><strong>本轮证据范围</strong><span>固定提交源码、论文与官方文档。未进行构建、运行或性能测量；平台架构为设计目标。</span></div>';
    return body;
  }
  function projectTabs(id) {
    return '<nav class="project-tabs" aria-label="选择调研项目">' + D.projects.map(function (p) { return '<a class="project-tab" href="' + reportBase + p.id + '"' + (id === p.id ? ' aria-current="page"' : '') + '><span class="tab-indicator"></span>' + h(p.name) + '</a>'; }).join('') + '</nav>';
  }
  function renderProject(p, print) {
    var body = breadcrumb('架构拆解') + projectTabs(p.id);
    body += '<div class="project-title-row"><div><span class="eyebrow">' + h(p.role) + '</span><h2>' + h(p.name) + '</h2><p>' + h(p.tagline) + '</p></div><button class="button" type="button" data-evidence="' + p.id + '">本页源码依据</button></div><p class="project-description">' + h(p.description) + '</p>';
    body += '<div class="diagram-panel"><div class="diagram-heading"><strong>模块与数据流</strong><div class="diagram-legend"><span>控制与规划</span><span>几何与网格数据</span><span>检查与反馈</span></div></div><div class="diagram-scroll" tabindex="0" role="region" aria-label="' + h(p.name) + ' 架构图，可横向滚动">' + graphSVG(p, print ? 'print' : 'view') + '</div><p class="diagram-hint">可横向查看架构图；下方列出模块职责。</p></div>';
    body += '<div class="module-grid">' + p.modules.map(function (m) { return '<div class="module"><strong>' + h(m[0]) + '</strong><p>' + h(m[1]) + '</p></div>'; }).join('') + '</div>';
    body += '<section class="section-block">' + sectionHeading('与我们的构想怎样对应', '比较的是机制与契约，不以分层数量评价优劣。') + '<div class="comparison-wrap"><table class="comparison-table"><thead><tr><th scope="col">比较维度</th><th scope="col">' + h(p.name) + '</th><th scope="col">我们的设计目标</th></tr></thead><tbody>' + p.comparisons.map(function (c) { return '<tr><td>' + h(c[0]) + '</td><td>' + h(c[1]) + '</td><td>' + h(c[2]) + '</td></tr>'; }).join('') + '</tbody></table></div></section>';
    body += '<div class="interpretation"><div><span class="label">对本计划的启发</span><p>' + h(p.takeaway) + '</p></div><div class="boundary"><span class="label">需要区分的边界</span><p>' + h(p.caveat) + '</p></div></div>';
    body += '<div class="source-inline"><span>' + h(p.repo) + ' · <code>' + p.commit.slice(0, 12) + '</code> · ' + h(p.date) + '</span>' + external('https://github.com/' + p.repo + '/tree/' + p.commit, '查看固定版本', 'text-link') + '</div>';
    return body;
  }
  function matrixRows(group, selected) {
    return D.layers.filter(function (l) { return group === 'all' || l.group === group; }).map(function (l) {
      return '<tr data-matrix-row="' + l.id + '" class="' + (l.id === selected ? 'selected' : '') + '"><th scope="row"><button data-layer="' + l.id + '" type="button" aria-pressed="' + (l.id === selected) + '"><strong>' + l.id + '</strong>' + h(l.name) + '</button></th><td class="our-cell">' + h(l.ours) + '</td>' + l.values.map(function (v) { return '<td>' + h(v) + '</td>'; }).join('') + '</tr>';
    }).join('');
  }
  function layerDetail(id) { var l = D.layers.find(function (x) { return x.id === id; }); return '<strong>' + l.id + ' · ' + h(l.name) + '</strong><p>' + h(l.purpose) + ' 我们的目标：' + h(l.ours) + '。</p>'; }
  function matrix(print) {
    var group = print ? 'all' : filters.matrix;
    var selected = print ? 'L4' : filters.layer;
    return breadcrumb('九层对照') + heading('职责映射', '九层架构，分别由哪里承担', '相同职责可能散布在不同模块。下面比较责任位置与接口含义，不表示成熟度或性能相同。') +
      '<div class="matrix-toolbar">' + pills([['all', '全部九层'], ['数据面', '数据面 L1–L6'], ['控制面', '控制面 L7–L8'], ['接入面', '接入面 L9']], group, 'matrix') + '<p>点击层名查看职责 · 表格可横向滚动</p></div>' +
      '<div class="matrix-wrap" tabindex="0" role="region" aria-label="九层架构对照表，可横向滚动"><table class="layer-matrix"><thead><tr><th scope="col">平台职责</th><th class="our-cell" scope="col">我们的设计目标</th>' + D.projects.map(function (p) { return '<th scope="col">' + h(p.name) + '</th>'; }).join('') + '</tr></thead><tbody id="' + (print ? 'print-' : '') + 'matrix-body">' + matrixRows(group, selected) + '</tbody></table></div>' +
      '<div class="layer-detail" id="' + (print ? 'print-' : '') + 'layer-detail" aria-live="polite">' + layerDetail(selected) + '</div><p class="matrix-caution">L2 只比较职责位置，未逐个审计谓词精度、退化处理或线程确定性；分层不同不能直接推出数值正确性或性能高低。</p>' +
      '<section class="section-block">' + sectionHeading('比较时先统一这些含义', '') + '<div class="glossary-grid">' + D.glossary.map(function (g) { return '<article><h3>' + h(g[0]) + '</h3><p>' + h(g[1]) + '</p></article>'; }).join('') + '</div></section>';
  }
  function nextView() {
    return breadcrumb('结论与下一步') + heading('从调研进入架构讨论', '下一步需要明确的实现边界', '这些是本次调研带来的讨论对象。具体调整仍需结合执行计划和后续工程证据确定。') +
      '<div class="key-questions">' + D.next.map(function (n) { return '<article class="question">' + tag(n.tag, 'tag-teal') + '<h2>' + h(n.title) + '</h2><p>' + h(n.detail) + '</p></article>'; }).join('') + '</div>' +
      '<div class="status-grid"><section class="status-box"><h3>本轮已形成</h3><ul>' + D.status.done.map(function (x) { return '<li>' + h(x) + '</li>'; }).join('') + '</ul></section><section class="status-box pending"><h3>后续工作状态</h3><ul>' + D.status.pending.map(function (x) { return '<li>' + h(x) + '</li>'; }).join('') + '</ul></section></div>' +
      '<div class="scope-note"><strong>进度记录口径</strong><span>本轮完成的是架构调研材料，不代表第 0 阶段或其他研发阶段已完成验收。</span></div>';
  }
  function pager(page) {
    var i = pageKeys.indexOf(page);
    return '<nav class="pager" aria-label="汇报翻页"><button class="button" type="button" data-page-step="-1"' + (i <= 0 ? ' disabled' : '') + '>上一页</button><div class="pager-caption"><strong>' + h(pageNames[page]) + '</strong>' + (i + 1) + ' / ' + pageKeys.length + '</div><button class="button" type="button" data-page-step="1"' + (i >= pageKeys.length - 1 ? ' disabled' : '') + '>下一页</button></nav>';
  }
  function legacyPlan() {
    var l = D.layers.find(function (x) { return x.id === filters.layer; });
    return '<section class="plan-header"><div><span class="eyebrow">项目路线 · 设计目标</span><h1>从 CAD 几何到可交付网格</h1><p>确定性数据面负责计算与检查，控制面负责规划与编排。以统一规格、算子接口、质量报告和运行记录连接整个过程。</p></div><div class="plan-badge"><span class="label">当前工作</span><strong>前期架构调研</strong><p>已整理已有工作的架构。研发阶段的实际进度，将以之后的验收与汇报更新。</p></div></section>' +
      '<section class="section-block">' + sectionHeading('九层平台构想', '点击一层，查看它要承担的职责。') + '<div class="blueprint"><div class="layer-stack">' + D.layers.map(function (item) { return '<button type="button" class="layer-card' + (item.id === filters.layer ? ' selected' : '') + '" data-plan-layer="' + item.id + '" aria-pressed="' + (item.id === filters.layer) + '"><span class="layer-id">' + item.id + '</span><span class="layer-name">' + h(item.name) + '</span><span class="layer-group">' + h(item.group) + '</span></button>'; }).join('') + '</div><aside class="blueprint-detail" id="blueprint-detail"><span class="eyebrow">' + l.id + ' · ' + h(l.group) + '</span><h3>' + h(l.name) + '</h3><p>' + h(l.purpose) + '</p><div class="detail-role"><span class="label">目标能力</span><p>' + h(l.ours) + '</p></div></aside></div></section>' +
      '<section class="section-block">' + sectionHeading('四个贯穿全程的契约', '架构中的职责通过明确的数据和接口约定连接。') + '<div class="contracts">' + D.contracts.map(function (c) { return '<article class="contract"><code>' + h(c[0]) + '</code><strong>' + h(c[1]) + '</strong><p>' + h(c[2]) + '</p></article>'; }).join('') + '</div></section>' +
      '<section class="section-block">' + sectionHeading('阶段计划与实际进度分开记录', '工期沿用执行计划中的估计，并非已经排定的实际起止日期。') + '<div class="roadmap"><article class="phase current"><div class="phase-header"><h3>前期架构调研</h3>' + tag('本轮已形成材料', 'tag-teal') + '</div><p>五个项目的架构拆解、九层映射与语义区别。尚未进行运行与性能验证。</p><a class="text-link" href="' + reportBase + 'overview">阅读首次汇报</a></article>' + D.phases.map(function (p) { return '<article class="phase"><div class="phase-id">第 ' + p.id + ' 阶段</div><div class="phase-header"><h3>' + h(p.name) + '</h3>' + tag(p.state, 'tag-muted') + '</div><p>' + h(p.text) + '</p><span class="duration">估计工期 ' + h(p.duration) + '</span></article>'; }).join('') + '</div><div class="scope-note"><strong>阶段依赖</strong><span>主线为 0、1、2、3、5、6；第 4 阶段在第 1 阶段后开始，与部分研发工作重叠。阶段进度不按卡片数量换算百分比。</span></div></section>';
  }
  function plan() { return MB.plan(legacyPlan()); }
  function reports() {
    return heading('按日期归档', '汇报记录', '每次汇报保留当时的结论、证据与工作状态。后续更新在这里追加。') + '<div class="report-archive">' + DB.reportIndex.map(function (r, index) { return '<article class="archive-card"><div class="archive-date">' + h(r.date.replace(/-/g, '.')) + '<small>' + (r.kind === 'architecture' ? '首次汇报' : index === 0 ? '本期汇报' : '历史汇报') + '</small></div><div>' + tag(r.kind === 'architecture' ? '架构调研' : r.kind === 'briefing' ? '架构与接口' : '项目进度', 'tag-teal') + '<h2>' + h(r.title) + '</h2><p>' + h(r.summary) + '</p></div><a class="button button-dark" href="' + reportURL(r.id) + '">阅读汇报</a></article>'; }).join('') + '</div><p class="archive-note">当前已归档 ' + DB.reportIndex.length + ' 份汇报。后续可继续记录实现、验证、问题与阶段验收。</p>';
  }
  function sourceFiles() {
    var q = filters.query.trim().toLowerCase();
    return D.sources.files.filter(function (f) { return (filters.source === 'all' || f.key === filters.source) && (!q || (f.repo + ' ' + f.path).toLowerCase().includes(q)); });
  }
  function sourceRows() {
    var rows = sourceFiles();
    if (!rows.length) return '<div class="empty-state">没有匹配的文件，请尝试其他项目或关键词。</div>';
    return rows.map(function (f) { return '<a class="source-card" href="' + h(permalink(f.key, f.path)) + '" target="_blank" rel="noopener noreferrer"><strong>' + h(f.repo) + '</strong><div class="source-file"><div class="file-name">' + h(f.path) + '</div><div class="file-meta">固定提交源码 · ' + Math.max(1, Math.round(f.bytes / 1024)) + ' KB</div></div><code>' + h(f.sha.slice(0, 12)) + '</code></a>'; }).join('');
  }
  function sources() {
    return '<div class="sources-headline"><div>' + heading('11.28 历史首次调研', '首次调研的固定源码', '历史阅读覆盖 6 个公开仓库的 53 个关键源码文件。以下链接固定到具体提交，便于复核。') + '</div><a class="button" href="downloads/source-index.json" download>下载历史来源索引</a></div>' +
      '<div class="source-toolbar"><label class="search-wrap"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg><span class="sr-only" style="position:absolute;clip:rect(0,0,0,0)">搜索仓库或源码路径</span><input class="search-input" id="source-search" type="search" placeholder="搜索仓库、模块或源码路径" value="' + h(filters.query) + '" autocomplete="off"></label><select class="source-select" id="source-project" aria-label="按仓库筛选"><option value="all">全部仓库</option>' + D.sources.projects.map(function (p) { return '<option value="' + p.key + '"' + (filters.source === p.key ? ' selected' : '') + '>' + h(p.repo) + '</option>'; }).join('') + '</select></div><p class="source-results-meta" id="source-count" aria-live="polite">显示 ' + sourceFiles().length + ' / 53 个文件</p><div class="source-list" id="source-list">' + sourceRows() + '</div><div class="scope-note"><strong>使用范围</strong><span>源码静态阅读与官方材料核对，不包含软件构建、运行或性能复现。MeshKit 为历史架构参照；MADA 的公共工具范围与论文能力分开说明。</span></div>';
  }
  function genericReport(r) {
    return heading(r.date.replace(/-/g, '.') + ' · 进度汇报', r.title, r.summary) + '<div class="generic-updates">' + (r.updates || []).map(function (u) { return '<article class="generic-update">' + tag(u.status || '进展记录', 'tag-teal') + '<h2>' + h(u.title) + '</h2><p>' + h(u.detail) + '</p></article>'; }).join('') + '</div>' +
      ((r.next || []).length ? '<section class="section-block">' + sectionHeading('下一步', '') + '<div class="key-questions">' + r.next.map(function (n) { return '<article class="question"><h2>' + h(n.title) + '</h2><p>' + h(n.detail) + '</p></article>'; }).join('') + '</div></section>' : '') +
      ((r.evidence || []).length ? '<section class="section-block">' + sectionHeading('相关证据', '') + '<div class="evidence-links">' + r.evidence.map(function (e) { return external(e.url, e.title, 'evidence-item'); }).join('') + '</div></section>' : '');
  }
  function currentSources() {
    if (MB.data.edition === 'interface-review') return window.InterfaceReview.sources(MB.data);
    var b = MB.data;
    var sourceIndexURL = b.edition === 'two-figures-one-table-v5' ? 'downloads/research-20261206/source-index.json' : b.edition === 'data-organization-v2' ? 'downloads/foundation-source-index-v2-20261204.json' : 'downloads/foundation-source-index-20261204.json';
    var featured = b.featuredSources || b.sources.map(function (s) { return s.id; });
    var selected = b.sources.filter(function (s) { return featured.includes(s.id); });
    return '<section class="brief-official-sources"><h1>' + h(b.date.slice(5).replace('-','.')) + ' 本期资料与固定源码</h1><p>资料核查、接口草案与实现验证分开记录；各项目以本期注明的固定版本为准。</p><div class="evidence-links">' + selected.map(function (s) { return external(s.url, s.title, 'evidence-item'); }).join('') + '</div>' + (b.template === 'foundation' ? '<details class="foundation-all-sources"><summary>全部 ' + b.sources.length + ' 项资料与接口依据</summary><div class="evidence-links">' + b.sources.map(function (s) { return external(s.url, s.title, 'evidence-item'); }).join('') + '</div></details><a class="text-link" href="' + sourceIndexURL + '" download>下载本期来源清单</a>' : '<a class="text-link" href="downloads/briefing-sources-20261201.json" download>下载本期来源清单</a>') + '</section>';
  }
  function parseRoute() {
    var hash = decodeURIComponent(location.hash.slice(1) || '');
    var routeParts = hash.split('?'), routeOptions = new URLSearchParams(routeParts[1] || '');
    hash = routeParts[0];
    var match = hash.match(/^report\/([^/]+)\/(.+)$/);
    if (match && DB.reportMap[match[1]]) {
      var report = DB.reportMap[match[1]];
      if (report.edition==='two-figures-one-table-v5' && match[2]==='interfaces') {
        var legacyLayer=(routeOptions.get('section')||'').match(/^read-group-(L[1-4])$/);
        return {area:'catalog',report:match[1],page:firstPage(report),catalogType:'interfaces',catalogLayer:legacyLayer?legacyLayer[1]:null};
      }
      if (report.pageAliases && report.pageAliases[match[2]]) match[2] = report.pageAliases[match[2]];
      var allowed = report.kind === 'briefing' ? report.slides.map(function (s) { return s.id; }) : pageKeys;
      var section=routeOptions.get('section');
      var isLayer=report.edition==='two-figures-one-table-v5',row=routeOptions.get('row'),point=routeOptions.get('point');
      var validRow=isLayer && report.slides.some(function(s){return s.deliveries.some(function(r){return r.id===row;});});
      return { area: 'report', report: match[1], page: allowed.includes(match[2]) ? match[2] : firstPage(report), section: isLayer && section==='public-interfaces' ? 'layer-deliveries' : report.edition==='readable-workflow-v4' && /^(public-interfaces|read-group-L[1-4])$/.test(section||'') ? section : null, deliveryRow:validRow?row:null, deliveryPoint:validRow&&/^[a-z0-9-]+$/.test(point||'')?point:null };
    }
    if (['plan', 'reports', 'sources', 'appendix'].includes(hash)) return { area: hash, report: DB.reportIndex[0].id, page: firstPage(DB.reportMap[DB.reportIndex[0].id]) };
    var catalogMatch = hash.match(/^catalog\/([^/]+)\/(data|interfaces|native)(?:\/([A-Za-z0-9-]+))?$/);
    if (catalogMatch && DB.reportMap[catalogMatch[1]] && DB.reportMap[catalogMatch[1]].catalog && Array.isArray(DB.reportMap[catalogMatch[1]].catalog[catalogMatch[2]])) {
      var catalogType = catalogMatch[2], catalogFocus = catalogMatch[3];
      if (catalogFocus && !DB.reportMap[catalogMatch[1]].catalog[catalogType].some(function (r) { return r.id === catalogFocus; })) catalogFocus = null;
      return { area:'catalog', report:catalogMatch[1], page:firstPage(DB.reportMap[catalogMatch[1]]), catalogType:catalogType, catalogFocus:catalogFocus, catalogStep:routeOptions.get('step'), catalogLayer:routeOptions.get('layer'), delivery:routeOptions.get('delivery'), deliveryPoint:routeOptions.get('point') };
    }
    var appendixMatch = hash.match(/^appendix\/(foundation|layers)$/);
    if (appendixMatch) return { area: 'appendix', report: DB.briefing.id, page: 'overview', focus: appendixMatch[1] };
    var datedAppendix = hash.match(/^appendix\/([^/]+)$/);
    if (datedAppendix && DB.reportMap[datedAppendix[1]] && DB.reportMap[datedAppendix[1]].kind === 'briefing') return { area: 'appendix', report: datedAppendix[1], page: firstPage(DB.reportMap[datedAppendix[1]]) };
    return { area: 'report', report: DB.reportIndex[0].id, page: firstPage(DB.reportMap[DB.reportIndex[0].id]) };
  }
  function navMarkup(page) {
    return [['overview', '调研结论'], ['meshkit', '架构拆解'], ['matrix', '九层对照'], ['next', '结论与下一步']].map(function (n) {
      var active = n[0] === page || n[0] === 'meshkit' && projectKeys.includes(page);
      return '<a href="' + reportBase + n[0] + '"' + (active ? ' aria-current="page"' : '') + '><span class="nav-mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span>' + n[1] + '</a>';
    }).join('');
  }
  function viewForPage(page, print) {
    if (page === 'overview') return overview(print);
    if (page === 'matrix') return matrix(print);
    if (page === 'next') return nextView();
    return renderProject(project(page) || D.projects[0], print);
  }
  function render() {
    current = parseRoute();
    var r = DB.reportMap[current.report];
    MB.use(current.report);
    var architecture = current.area === 'report' && r.kind === 'architecture';
    var briefing = current.area === 'report' && r.kind === 'briefing';
    if (presenting && current.area !== 'report') setPresentation(false);
    document.getElementById('workspace').classList.toggle('wide', !architecture);
    document.getElementById('workspace').classList.toggle('briefing-workspace', briefing);
    document.body.classList.toggle('briefing-present', presenting && briefing);
    document.body.classList.toggle('workflow-current', r.edition === 'workflow-interfaces-v3');
    document.body.classList.toggle('readable-current', r.edition === 'readable-workflow-v4');
    document.body.classList.toggle('ir-current', r.edition === 'interface-review');
    document.body.classList.toggle('layer-current', r.edition === 'two-figures-one-table-v5');
    document.getElementById('report-sidebar').hidden = !architecture;
    document.querySelectorAll('[data-nav]').forEach(function (el) { if (el.dataset.nav === (current.area === 'catalog' ? 'appendix' : current.area)) el.setAttribute('aria-current', 'page'); else el.removeAttribute('aria-current'); });
    document.querySelector('[data-nav="report"]').href = reportURL(DB.reportIndex[0].id);
    document.querySelector('.brand').href = reportURL(DB.reportIndex[0].id);
    document.getElementById('report-nav').innerHTML = navMarkup(current.page);
    var html;
    if (current.area === 'report') {
      html = reportSwitch(current.report) + (briefing ? MB.nav(current.page) + MB.slide(current.page, false) + MB.pager(current.page) : architecture ? viewForPage(current.page, false) + pager(current.page) : genericReport(r));
      document.title = (briefing ? MB.data.slides.find(function (s) { return s.id === current.page; }).label + ' · ' + r.title : architecture ? pageNames[current.page] + ' · ' + r.title : r.title) + ' | AI 原生网格平台';
    } else {
      html = current.area === 'plan' ? plan() : current.area === 'reports' ? reports() : current.area === 'appendix' ? MB.appendix() : current.area === 'catalog' ? MB.catalog(current.catalogType,current.catalogFocus,current.catalogStep,{delivery:current.delivery,point:current.deliveryPoint,layer:current.catalogLayer}) : currentSources() + sources();
      document.title = (current.area === 'catalog' ? (r.catalog[current.catalogType].length + ' 项' + ({data:'公共数据草案',interfaces:'公共接口草案',native:'原生接口说明'}[current.catalogType])) : { plan: '项目路线', reports: '汇报记录', sources: '资料与来源', appendix: '备查材料' }[current.area]) + ' | AI 原生网格平台';
    }
    main.innerHTML = html;
    if (r.edition === 'interface-review') window.InterfaceReview.mount(r,current.page);
    updatePresentation();
    main.focus({ preventScroll: true });
    window.scrollTo({ top: 0, behavior: 'instant' });
    if (current.section) {
      var sectionTarget=main.querySelector('#'+current.section);
      if (sectionTarget) sectionTarget.scrollIntoView({block:'start',behavior:'instant'});
    }
    if (r.edition==='two-figures-one-table-v5') window.LayerReport.restore(r,current);
    if (current.catalogFocus) {
      var record = document.getElementById('catalog-' + current.catalogFocus);
      if (record) { record.open = true; record.scrollIntoView({ block:'start', behavior:'instant' }); }
    }
    if (current.focus) {
      var focusTarget = document.getElementById(current.focus === 'foundation' ? 'foundation-examples' : 'architecture-layer-map');
      if (focusTarget && focusTarget.tagName === 'DETAILS') focusTarget.open = true;
      if (focusTarget) focusTarget.scrollIntoView({ block: 'start', behavior: 'instant' });
    }
  }
  function stepPage(delta) {
    var r = DB.reportMap[current.report];
    if (current.area !== 'report' || !['architecture', 'briefing'].includes(r.kind)) return;
    var keys = r.kind === 'briefing' ? MB.data.slides.map(function (s) { return s.id; }) : pageKeys;
    var i = keys.indexOf(current.page), next = Math.max(0, Math.min(keys.length - 1, i + delta));
    if (next !== i) location.hash = '#report/' + current.report + '/' + keys[next];
  }
  function setPresentation(value) {
    if (value && current.area !== 'report') { location.hash = reportURL(DB.reportIndex[0].id); }
    presenting = value;
    document.body.classList.toggle('presentation', value);
    document.body.classList.toggle('briefing-present', value && DB.reportMap[current.report].kind === 'briefing' && current.area === 'report');
    var button = document.getElementById('present-action');
    button.setAttribute('aria-pressed', String(value));
    button.textContent = value ? '退出汇报' : '汇报模式';
    document.getElementById('presentation-toolbar').hidden = !value;
    updatePresentation();
  }
  function updatePresentation() {
    var r = DB.reportMap[current.report];
    var brief = r && r.kind === 'briefing';
    var keys = brief ? MB.data.slides.map(function (s) { return s.id; }) : pageKeys;
    var i = keys.indexOf(current.page), total = r && ['architecture', 'briefing'].includes(r.kind) ? keys.length : 1;
    var title = brief ? MB.data.slides[Math.max(0,i)].label : r && r.kind === 'architecture' ? pageNames[current.page] : '进度汇报';
    document.querySelector('#presentation-toolbar>div>span').textContent = ['readable-workflow-v4','two-figures-one-table-v5','interface-review'].includes(r.edition) ? '本章可向下阅读 · 左右键切章 · Esc 退出' : '左右键翻页 · Esc 退出';
    document.getElementById('slide-position').textContent = title + ' · ' + (total === 1 ? 1 : i + 1) + ' / ' + total;
    document.getElementById('slide-prev').disabled = total === 1 || i <= 0;
    document.getElementById('slide-next').disabled = total === 1 || i >= total - 1;
  }
  function openEvidence(id) {
    var p = project(id);
    document.getElementById('evidence-title').textContent = p.name + ' · 本页依据';
    document.getElementById('evidence-content').innerHTML = '<div class="evidence-links">' + p.evidence.map(function (e) { return '<a class="evidence-item" href="' + h(permalink(e[1], e[2], e[3])) + '" target="_blank" rel="noopener noreferrer"><strong>' + h(e[0]) + '</strong><span>' + h(e[2]) + '</span></a>'; }).join('') + '</div><p class="evidence-note">' + h(p.versionNote) + ' 架构差异属于对照分析，未运行软件进行验证。</p><p class="evidence-note"><a class="text-link" href="#sources" id="evidence-all">查看全部固定版本来源</a></p>';
    dialog.showModal();
  }
  function refreshSources() {
    document.getElementById('source-list').innerHTML = sourceRows();
    document.getElementById('source-count').textContent = '显示 ' + sourceFiles().length + ' / 53 个文件';
  }
  function preparePrint() {
    var r = DB.reportMap[current.report];
    var body = r && r.kind === 'briefing' ? MB.data.slides.map(function (s) { return '<section class="print-page">' + MB.slide(s.id, true) + '</section>'; }).join('') : r && r.kind !== 'architecture' ? '<section class="print-page">' + genericReport(r) + '</section>' : pageKeys.map(function (page) { return '<section class="print-page">' + printPage(page) + '</section>'; }).join('');
    document.getElementById('print-deck').innerHTML = body;
  }
  function printPage(page) {
    var prefix = '<div class="print-heading"><span>AI 原生网格平台 · 首次汇报 · 2026.11.28</span><h1>' + h(pageNames[page]) + '</h1></div>';
    if (page === 'overview') {
      return prefix + '<p class="print-intro">' + h(D.summary.conclusion) + '</p><div class="print-stats">5 个主要项目 · 6 个公开仓库 · 53 个关键源码文件</div><div class="print-findings">' + D.summary.findings.map(function (f) { return '<article><strong>' + h(f.title) + '</strong><p>' + h(f.text) + '</p></article>'; }).join('') + '</div><h2 class="print-subtitle">项目与架构中心</h2><table class="print-table"><thead><tr><th>项目</th><th>软件围绕什么组织</th><th>对应参照</th></tr></thead><tbody>' + D.projects.map(function (p) { return '<tr><th>' + h(p.name) + '</th><td>' + h(p.tagline) + '</td><td>' + h(p.role) + '</td></tr>'; }).join('') + '</tbody></table><p class="print-footnote">范围：固定提交源码与官方材料的静态调研，未进行运行和性能测量。平台架构为设计目标。</p>';
    }
    if (page === 'matrix') {
      return prefix + '<p class="print-intro">比较职责由哪里承担，不表示成熟度、精度或性能相同。</p><table class="print-table print-matrix"><thead><tr><th>平台职责</th><th>我们的设计目标</th>' + D.projects.map(function (p) { return '<th>' + h(p.name) + '</th>'; }).join('') + '</tr></thead><tbody>' + D.layers.map(function (l) { return '<tr><th>' + l.id + ' ' + h(l.name) + '</th><td class="print-ours">' + h(l.ours) + '</td>' + l.values.map(function (v) { return '<td>' + h(v) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table><p class="print-footnote">L2 仅说明职责位置，未逐项审计精确谓词、退化处理和线程确定性。操作图、工作流图、会话库与网格库需要分别理解。</p>';
    }
    if (page === 'next') {
      return prefix + '<p class="print-intro">本轮调研形成以下讨论对象。具体调整仍需结合执行计划和后续工程证据确定。</p><div class="print-questions">' + D.next.map(function (n) { return '<article><span>' + h(n.tag) + '</span><h2>' + h(n.title) + '</h2><p>' + h(n.detail) + '</p></article>'; }).join('') + '</div><div class="print-status"><article><h2>本轮已形成</h2><ul>' + D.status.done.map(function (t) { return '<li>' + h(t) + '</li>'; }).join('') + '</ul></article><article><h2>后续工作状态</h2><ul>' + D.status.pending.map(function (t) { return '<li>' + h(t) + '</li>'; }).join('') + '</ul></article></div><p class="print-footnote">调研材料完成，不等同于任何研发阶段已完成验收。</p>';
    }
    var p = project(page);
    return prefix + '<p class="print-intro">' + h(p.tagline) + '。' + h(p.description) + '</p><div class="print-project-layout"><div><div class="print-diagram">' + graphSVG(p, 'print') + '</div><div class="print-modules">' + p.modules.map(function (m) { return '<div><strong>' + h(m[0]) + '</strong><p>' + h(m[1]) + '</p></div>'; }).join('') + '</div></div><div><table class="print-table"><thead><tr><th>维度</th><th>' + h(p.name) + '</th><th>我们的设计目标</th></tr></thead><tbody>' + p.comparisons.map(function (c) { return '<tr><th>' + h(c[0]) + '</th><td>' + h(c[1]) + '</td><td class="print-ours">' + h(c[2]) + '</td></tr>'; }).join('') + '</tbody></table><div class="print-insight"><strong>对本计划的启发</strong><p>' + h(p.takeaway) + '</p></div><div class="print-insight boundary"><strong>需要区分的边界</strong><p>' + h(p.caveat) + '</p></div></div></div><p class="print-footnote">' + h(p.repo) + ' · ' + p.commit.slice(0, 12) + ' · ' + h(p.date) + '。' + h(p.versionNote) + '</p>';
  }
  document.addEventListener('click', function (event) {
    var target = event.target.closest('[data-filter],[data-layer],[data-plan-layer],[data-evidence],[data-page-step],[data-brief-evidence]');
    if (!target) return;
    if (target.dataset.filter) {
      var name = target.dataset.filter;
      filters[name] = target.dataset.value;
      if (name === 'matrix') {
        var available = D.layers.filter(function (l) { return filters.matrix === 'all' || l.group === filters.matrix; });
        if (!available.some(function (l) { return l.id === filters.layer; })) filters.layer = available[0].id;
      }
      if (name === 'family') { document.getElementById('work-list').innerHTML = workRows(filters.family); }
      else { document.getElementById('matrix-body').innerHTML = matrixRows(filters.matrix, filters.layer); document.getElementById('layer-detail').innerHTML = layerDetail(filters.layer); }
      target.closest('.filter-pills').querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', String(b === target)); });
    } else if (target.dataset.layer) {
      filters.layer = target.dataset.layer;
      document.getElementById('matrix-body').innerHTML = matrixRows(filters.matrix, filters.layer);
      document.getElementById('layer-detail').innerHTML = layerDetail(filters.layer);
    } else if (target.dataset.planLayer) {
      filters.layer = target.dataset.planLayer;
      var layer = D.layers.find(function (l) { return l.id === filters.layer; });
      document.querySelectorAll('[data-plan-layer]').forEach(function (b) { var active = b.dataset.planLayer === filters.layer; b.classList.toggle('selected', active); b.setAttribute('aria-pressed', String(active)); });
      document.getElementById('blueprint-detail').innerHTML = '<span class="eyebrow">' + layer.id + ' · ' + h(layer.group) + '</span><h3>' + h(layer.name) + '</h3><p>' + h(layer.purpose) + '</p><div class="detail-role"><span class="label">目标能力</span><p>' + h(layer.ours) + '</p></div>';
    } else if (target.dataset.briefEvidence) {
      document.getElementById('evidence-title').textContent = '本页架构与能力依据';
      document.getElementById('evidence-content').innerHTML = MB.evidence(target.dataset.briefEvidence);
      dialog.showModal();
    } else if (target.dataset.evidence) { openEvidence(target.dataset.evidence); }
    else if (target.dataset.pageStep) { stepPage(Number(target.dataset.pageStep)); }
  });
  document.addEventListener('input', function (event) { if (event.target.id === 'source-search') { filters.query = event.target.value; refreshSources(); } });
  document.addEventListener('change', function (event) { if (event.target.id === 'source-project') { filters.source = event.target.value; refreshSources(); } });
  document.getElementById('present-action').addEventListener('click', function () { setPresentation(!presenting); });
  document.getElementById('exit-presentation').addEventListener('click', function () { setPresentation(false); });
  document.getElementById('slide-prev').addEventListener('click', function () { stepPage(-1); });
  document.getElementById('slide-next').addEventListener('click', function () { stepPage(1); });
  document.getElementById('close-evidence').addEventListener('click', function () { dialog.close(); });
  dialog.addEventListener('click', function (event) { if (event.target.id === 'evidence-all') dialog.close(); if (event.target === dialog) { var r = dialog.getBoundingClientRect(); if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close(); } });
  document.getElementById('print-action').addEventListener('click', function () { preparePrint(); window.print(); });
  window.addEventListener('beforeprint', preparePrint);
  window.addEventListener('hashchange', render);
  document.addEventListener('keydown', function (event) {
    if (!presenting || document.querySelector('dialog[open]') || dialog.open || event.altKey || event.ctrlKey || event.metaKey || /^(INPUT|SELECT|TEXTAREA)$/.test(event.target.tagName)) return;
    if (event.key === 'Escape') setPresentation(false);
    if (event.target.closest('[data-layer-diagram]')) return;
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') { event.preventDefault(); stepPage(event.key === 'ArrowRight' ? 1 : -1); }
  });
  render();
}());
