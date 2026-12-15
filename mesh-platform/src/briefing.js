'use strict';
(function () {
  var B = window.MESH_DATA.briefing;
  var guideURL = 'downloads/briefing-guide-20261201.md?v=' + B.guideVersion;
  function use(id) {
    B = (window.MESH_DATA.briefings || {})[id] || window.MESH_DATA.briefing;
    guideURL = (B.guideURL || 'downloads/briefing-guide-20261201.md') + '?v=' + B.guideVersion;
    window.MeshBriefing.data = B;
  }
  function h(v) { return String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'); }
  function route(id) { return '#report/' + B.id + '/' + id; }
  function link(url, title, cls) { return '<a class="' + (cls || '') + '" href="' + h(url) + '" target="_blank" rel="noopener noreferrer">' + h(title) + '</a>'; }
  function graph(g, key) {
    var marker = 'brief-arrow-' + key;
    return '<svg class="brief-graph" viewBox="0 0 ' + (g.width || 1000) + ' ' + g.height + '" role="img" aria-label="' + h(g.title) + '"><title>' + h(g.title) + '</title><defs><marker id="' + marker + '" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto-start-reverse"><path d="M0 0L8 4L0 8Z" fill="#718e9f"/></marker></defs>' +
      (g.groups || []).map(function (r) { return '<g class="brief-model-group"><rect x="' + r.x + '" y="' + r.y + '" width="' + r.w + '" height="' + r.h + '" rx="12"/><text x="' + (r.x+r.w/2) + '" y="' + (r.y+19) + '" text-anchor="middle">' + h(r.label) + '</text></g>'; }).join('') +
      g.edges.map(function (e,i) { return '<g class="brief-edge-group" data-edge-id="' + i + '"><path class="brief-edge' + (e.feedback ? ' feedback' : '') + '" d="' + h(e.path) + '" marker-end="url(#' + marker + ')"' + (e.both ? ' marker-start="url(#' + marker + ')"' : '') + '/>' + (e.label ? '<text class="brief-edge-label" x="' + e.x + '" y="' + e.y + '" text-anchor="middle">' + h(e.label) + '</text>' : '') + '</g>'; }).join('') +
      g.nodes.map(function (n) { return '<g class="brief-node node-' + h(n.kind) + '" data-node-id="' + h(n.id) + '"><rect x="' + n.x + '" y="' + n.y + '" width="' + n.w + '" height="68" rx="11"/><text class="brief-node-title" x="' + (n.x + n.w / 2) + '" y="' + (n.y + 28) + '" text-anchor="middle">' + h(n.label) + '</text><text class="brief-node-sub" x="' + (n.x + n.w / 2) + '" y="' + (n.y + 51) + '" text-anchor="middle">' + h(n.sub) + '</text></g>'; }).join('') + '</svg>';
  }
  function legend() { return '<div class="brief-legend"><span class="legend-control">规划与执行</span><span class="legend-geometry">几何查询</span><span class="legend-data">网格状态</span><span class="legend-algorithm">算法操作</span><span class="legend-check">核验</span></div>'; }
  function summaries(s) { return '<div class="brief-summary">' + s.summary.map(function (t) { return '<p>' + h(t) + '</p>'; }).join('') + '</div>'; }
  function diagram(g, key, id) {
    return '<div class="brief-diagram-block" data-reading-for="' + h(id || '') + '">' + (id ? '<div class="brief-reading-controls" role="group" aria-label="分步读图"><span>分步读图</span><button type="button" data-reading-step="all" aria-pressed="true">完整关系</button>' + g.reading.map(function (s,i) { return '<button type="button" data-reading-step="' + i + '" aria-pressed="false">' + h(s.label) + '</button>'; }).join('') + '</div><p class="brief-reading-caption" aria-live="polite">' + h(g.guide) + '</p>' : '<p class="brief-reading-caption">' + h(g.guide || g.title) + '</p>') + '<div class="brief-diagram" tabindex="0" role="region" aria-label="' + h(g.title) + '">' + graph(g, key) + '</div></div>';
  }
  function meaning(s) { return '<div class="brief-page-meaning"><div><strong>拿流道举例</strong><p>' + h(s.example) + '</p></div><div><strong>对我们的设计意味着' + (s.id === 'ours' ? '<a class="brief-layer-map-link" href="#appendix/layers">查看九层职责对照表</a>' : '') + '</strong><p>' + h(s.implication) + '</p></div></div>'; }
  function overview() {
    return '<div class="brief-opening brief-plain-opening"><div class="brief-thesis"><span class="eyebrow">用同一个任务理解所有页面</span><h2>给流道生成计算网格</h2><p>输入一个流道模型，要求入口附近更细，生成网格后检查并导出。</p><div class="brief-case-steps"><span>输入模型</span><span>设置要求</span><span>生成网格</span><span>检查导出</span></div></div><div class="brief-reference-list">' +
      [['Gmsh','算法怎样拿到几何和网格？'],['SALOME / SMESH','不同算法和局部参数怎样管理？'],['Ansys Prime','适配器怎样处理模型、结果与版本？']].map(function (r) { return '<div><strong>' + r[0] + '</strong><p>' + r[1] + '</p></div>'; }).join('') + '</div></div>' +
      '<div class="brief-questions">' + [['总体架构','需要哪些部分，各部分怎样连接'],['基础模块','哪些能力能复用，怎样交给算法'],['下一步','先核对接口，再验证小例子']].map(function (r) { return '<div><strong>' + r[0] + '</strong><p>' + r[1] + '</p></div>'; }).join('') + '</div>' +
      '<p class="brief-scope">证据：源码与官方文档；整套引擎未做运行基准。L2 另有 4 个定向微用例，不构成工程覆盖验证。</p>';
  }
  function reference(s, key) {
    if (s.id === 'prime') return commercial(s, key);
    return diagram(s.graph, key, s.id) + meaning(s);
  }
  function commercial(s, key) {
    return diagram(s.graph,key,s.id) + '<div class="brief-commercial-findings">' + B.commercialFindings.map(function (f) { return '<article><h2>' + h(f.fact) + '</h2><p class="brief-commercial-observation">' + h(f.evidence) + '</p><p><strong>对适配器的约束</strong>' + h(f.decision) + '</p></article>'; }).join('') + '</div><div class="brief-adapter-contract"><strong>建议的首版适配边界</strong><p><span>输入</span>' + h(B.adapterProposal.input) + '<span>输出</span>' + h(B.adapterProposal.output) + '</p><small>' + h(B.adapterProposal.record) + ' · 文档分析，未运行 Prime；此处是接口建议。</small></div>';
  }
  function ours(s, key) {
    return diagram(s.graph, key, s.id) + meaning(s);
  }
  function foundation() {
    var r = B.foundationResearch;
    return '<p class="brief-research-origin">' + h(r.origin) + '</p><div class="brief-foundation-integration" aria-label="接入方式影响自建范围，首版方案待确认">' + r.integration.map(function (x) { return '<div><strong>' + h(x.name) + ' <span>首版方式待确认</span></strong><p>' + h(x.focus) + '</p></div>'; }).join('') + '</div><div class="brief-research-table-wrap"><table class="brief-research-table brief-foundation-progress-table"><thead><tr><th scope="col">核对对象</th><th scope="col">现有证据</th><th scope="col">可提出的判断</th></tr></thead><tbody>' + r.findings.map(function (x) { return '<tr><th scope="row">' + h(x.name) + '</th><td data-label="现有证据">' + h(x.evidence) + '</td><td data-label="可提出的判断">' + h(x.judgment) + '</td></tr>'; }).join('') + '</tbody></table></div><p class="brief-foundation-pending">' + h(r.remaining) + '</p><p class="brief-research-boundary">' + h(r.boundary) + '</p><a class="brief-research-backup" href="#appendix/foundation">查看完整调研范围与技术例子（备查）</a>';
  }
  function foundationExamples() {
    var f=B.foundationFindings, c=B.predicateEvidence.cases[0];
    return '<div class="brief-foundation-findings"><article><span class="brief-finding-state">L3 · 源码接口分析</span><h2>' + h(f.geometry.finding) + '</h2><p>' + h(f.geometry.evidence) + ' ' + h(f.geometry.case) + '</p><div class="brief-face-demo"><svg viewBox="0 0 200 110" role="img" aria-label="带孔平面的示意：底层平面上的投影点位于孔内，仍需裁剪面域判断"><rect x="4" y="4" width="192" height="102" rx="7" fill="#e5f0f7" stroke="#aac5d7"/><circle cx="78" cy="56" r="27" fill="white" stroke="#7999ad" stroke-width="1.5"/><circle cx="78" cy="56" r="4" fill="#b84a43"/><path d="M83 56H121" stroke="#b84a43"/><text x="124" y="61">孔内点</text><text x="16" y="24">有孔的面</text></svg><div><span>建议的查询返回值</span><p>位置 + 距离<br>面内 / 面外等状态<br>失败原因</p></div></div><div class="brief-finding-decision"><strong>本次建议</strong><p>' + h(f.geometry.proposal) + '</p></div></article><article><span class="brief-finding-state verified">L2 · 4 个二维微用例已运行</span><h2>' + h(f.predicate.finding) + '</h2><p>' + h(f.predicate.case) + '</p><table class="brief-predicate-table"><tbody><tr><th>直接双精度计算</th><td>' + c.c_fast_determinant + '：判为共线</td></tr><tr><th>精确整数真值</th><td>+' + c.exact_integer_determinant + '：实际非共线</td></tr><tr class="verified"><th>现有自适应谓词</th><td>+' + c.c_adaptive_determinant + '：符号与真值一致</td></tr></tbody></table><div class="brief-finding-decision"><strong>本次建议</strong><p>' + h(f.predicate.proposal) + '</p></div><div class="brief-proof-downloads"><a href="downloads/predicate-evidence-20261201.json" download>输入与结果记录</a><a href="downloads/predicate-counterexample.py" download>复现脚本</a></div></article></div><p class="brief-foundation-scope">L3 尚未运行 OCCT；L2 只验证 4 个二维定向用例，未测性能，也不代表工程覆盖。完整调研范围见主讲第 6 页。</p>';
  }
  function next() {
    return '<div class="brief-next-grid"><section><span class="eyebrow">下一步优先交付</span><h2>先补齐复用与接口清单</h2><ol><li>五类能力的可用实现与适用限制。</li><li>输入、输出、错误与资源约定。</li><li>已核依据、待测项目和验证方法。</li></ol><p>调研充分后，用 STEP 读入、投影与网格导出核对交接。</p></section><section class="brief-decisions"><span class="eyebrow">本次请团队确认</span><h2>先明确两项协作事项</h2><p><strong>几何边界是否按只读推进？</strong><br>保留投影、求交等查询；旧稿中的 CAD 修复是否排除？</p><p><strong>先共同约定哪些输入输出？</strong><br>优先对齐 STEP 读入、几何查询与 CGNS/VTU 导出。</p></section></div>' +
      '<div class="brief-finish"><span>已做资料调研与 L2 微例；引擎集成和性能测量待推进。</span><strong>主讲 13 分钟 · 预留 2 分钟讨论</strong></div>';
  }
  function slide(id, print) {
    if (B.edition === 'interface-review') return window.InterfaceReview.slide(B,id,print);
    var s = B.slides.find(function (x) { return x.id === id; }) || B.slides[0];
    var key = (print ? 'print-' : 'view-') + s.id;
    var content = B.template === 'foundation' ? foundationPage(s) : s.kind === 'overview' ? overview() : s.kind === 'reference' ? reference(s, key) : s.kind === 'ours' ? ours(s, key) : s.kind === 'foundation' ? foundation() : next();
    return '<article class="briefing-slide brief-kind-' + h(s.kind) + (B.template === 'foundation' ? ' foundation-slide' : '') + (B.edition === 'data-organization-v2' ? ' foundation-v2-slide' : '') + (B.edition === 'workflow-interfaces-v3' ? ' workflow-slide' : '') + (B.edition === 'readable-workflow-v4' ? ' readable-slide' : '') + (B.edition === 'two-figures-one-table-v5' ? ' layer-slide' : '') + '" data-brief-slide="' + h(s.id) + '"><header class="briefing-head"><div class="briefing-meta"><span class="briefing-context">' + h(s.subtitle) + '</span></div><div class="briefing-title"><h1>' + h(s.title) + '</h1>' + (s.refs.length ? '<button class="button button-quiet brief-source-button" type="button" data-brief-evidence="' + h(s.id) + '">依据与术语</button>' : '') + '</div><p class="brief-takeaway"><strong>本页结论</strong>' + h(s.takeaway) + '</p></header>' + content + '</article>';
  }
  function nav(id) {
    if (B.edition === 'interface-review') return window.InterfaceReview.nav(B,id); if (B.edition === 'two-figures-one-table-v5') return window.LayerReport.nav(B,id); if (B.edition === 'readable-workflow-v4') return window.ReadableReport.nav(B,id); return '<nav class="briefing-nav" aria-label="本次汇报目录">' + B.slides.map(function (s, i) { return '<a href="' + route(s.id) + '"' + (id === s.id ? ' aria-current="page"' : '') + '><span>' + (i + 1) + '</span>' + h(s.label) + '</a>'; }).join('') + '</nav>'; }
  function pager(id) {
    if (B.edition === 'interface-review') return window.InterfaceReview.pager(B,id);
    var i = B.slides.findIndex(function (s) { return s.id === id; });
    return '<nav class="briefing-pager" aria-label="汇报翻页"><button class="button" type="button" data-page-step="-1"' + (i <= 0 ? ' disabled' : '') + '>上一页</button><a href="' + guideURL + '" download>下载辅助讲解稿 · MD</a><a href="#appendix/' + B.id + '">查看本期备查</a><span>' + (i + 1) + ' / ' + B.slides.length + '</span><button class="button button-dark" type="button" data-page-step="1"' + (i === B.slides.length - 1 ? ' disabled' : '') + '>下一页</button></nav>' + (B.template === 'foundation' && !['readable-workflow-v4','two-figures-one-table-v5'].includes(B.edition) ? downloadBar() : '');
  }
  function evidence(id) {
    var s = B.slides.find(function (x) { return x.id === id; });
    return '<div class="evidence-links">' + s.refs.map(function (id) { var r = B.sources.find(function (x) { return x.id === id; }); return link(r.url, r.title, 'evidence-item'); }).join('') + '</div>' + ((s.technical || []).length ? '<div class="brief-technical"><h3>中文职责对应的技术名字</h3>' + s.technical.map(function (r) { return '<p><strong>' + h(r[0]) + '</strong>' + h(r[1]) + '</p>'; }).join('') + '</div>' : '') + '<p class="evidence-note">' + h(['readable-workflow-v4','two-figures-one-table-v5'].includes(B.edition) ? '分层调研基线：2026.12.06；正文与阅读方式复核：2026.12.08。' : B.template === 'foundation' ? '资料核查基线：2026.12.01；网页整理：2026.12.04。' : '查阅与整理：2026.12.01。') + h(s.evidenceNote || '开源架构沿用 11.28 固定提交；Prime 只核对官方 API。主图为职责示意，未做整套引擎运行或性能基准。') + '</p>';
  }
  function comparison() { return '<div class="brief-comparison-wrap" tabindex="0" role="region" aria-label="架构机制比较表，可横向滚动"><table class="brief-comparison"><thead><tr><th>维度</th><th>Gmsh</th><th>SMESH</th><th>Prime 公开接口</th><th>我们的目标</th></tr></thead><tbody>' + B.comparison.map(function (r) { return '<tr>' + r.map(function (v,i) { return '<' + (i ? 'td' : 'th') + '>' + h(v) + '</' + (i ? 'td' : 'th') + '>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>'; }
  function layerCorrespondence() {
    var m = B.layerCorrespondence;
    return '<section class="brief-appendix-block brief-layer-map" id="architecture-layer-map" aria-labelledby="layer-map-title"><h2 id="layer-map-title">' + h(m.title) + '</h2><p>' + h(m.intro) + '</p><div class="brief-layer-table-wrap"><table class="brief-layer-table"><thead><tr><th scope="col">我们的层</th><th scope="col">Gmsh 中的对应部分</th><th scope="col">SMESH 中的对应部分</th><th scope="col">对应程度</th></tr></thead><tbody>' + m.rows.map(function (r) { return '<tr><th scope="row">' + h(r.id) + ' ' + h(r.name) + '</th><td data-label="Gmsh 中的对应部分">' + h(r.gmsh) + '</td><td data-label="SMESH 中的对应部分">' + h(r.smesh) + '</td><td data-label="对应程度">' + h(r.assessment) + '</td></tr>'; }).join('') + '</tbody></table></div><p class="brief-layer-map-note">' + h(m.note) + '</p><details class="brief-layer-map-sources"><summary>查看对应分析的来源</summary>' + m.refs.map(function (id) { var r=B.sources.find(function (x) { return x.id===id; }); return link(r.url,r.title,'text-link'); }).join('') + '</details><a class="text-link brief-layer-map-return" href="' + route('ours') + '">返回我们的架构页</a></section>';
  }
  function appendix() {
    if (B.edition === 'interface-review') return window.InterfaceReview.appendix(B);
    if (B.template === 'foundation') return foundationAppendix();
    return '<div class="page-intro"><span class="eyebrow">主讲以外 · 按问题查阅</span><h1>备查材料</h1><p>保留完整来源、历史样本与九层细节；主讲选择两项开源参照及一个商业调用架构。</p></div>' +
      layerCorrespondence() +
      '<section class="brief-appendix-block"><h2>为什么选择这些样本</h2><div class="brief-sample-list">' + B.sampleSelection.map(function (r) { return '<article><span class="tag">' + h(r[1]) + '</span><strong>' + h(r[0]) + '</strong><p>' + h(r[2]) + '</p><a class="text-link" href="#report/2026-11-28/' + r[3] + '">查看原调研</a></article>'; }).join('') + '</div></section>' +
      '<section class="brief-appendix-block"><h2>把可对应的机制放在一起看</h2><p>不同项目范围不同，未核实的机制保留未知。没有运行与故障注入测试，不据此排名性能或可靠性。</p>' + comparison() + '</section>' +
      '<section class="brief-appendix-block"><h2>当前需要对齐的口径</h2><div class="brief-alignment">' + B.alignment.map(function (r) { return '<p><strong>' + h(r[0]) + '</strong>' + h(r[1]) + '</p>'; }).join('') + '</div></section>' +
      '<section class="brief-appendix-block"><details class="brief-foundation-backup" id="foundation-examples"><summary>基础模块技术备查：投影面域与数值反例</summary><p>完整调研范围：文件 I/O、只读几何查询、几何谓词、空间索引、运行时。五项尚未完成选型；以下例子仅说明查询接口与数值正确性风险。</p>' + foundationExamples() + '</details></section>' +
      '<section class="brief-appendix-block"><h2>术语与资料</h2><div class="glossary-grid">' + B.glossary.map(function (r) { return '<article><h3>' + h(r[0]) + '</h3><p>' + h(r[1]) + '</p></article>'; }).join('') + '</div><div class="brief-downloads"><a class="button button-dark" href="' + guideURL + '" download>下载辅助理解与讲解稿</a><a class="button" href="#report/2026-11-28/matrix">历史九层矩阵</a><a class="button" href="#sources">固定版本与官方来源</a></div></section>';
  }
  function plan(legacy) {
    if (B.edition === 'interface-review') return window.InterfaceReview.plan(B,legacy);
    if (B.template === 'foundation') return foundationPlan(legacy);
    return '<div class="page-intro"><span class="eyebrow">当前讨论口径 · 2026.12.01</span><h1>从任务与模块接口理解平台</h1><p>九层是设计职责，三大模块是会议分工；以下均为架构目标，运行与阶段验收尚未完成。</p></div>' +
      '<section class="brief-plan-diagram">' + diagram(B.slides[4].graph, 'plan') + '</section><div class="brief-module-map">' + B.moduleMap.map(function (r) { return '<div><strong>' + h(r[0]) + '</strong><span>' + h(r[1]) + '</span></div>'; }).join('') + '</div>' +
      '<section class="brief-appendix-block"><h2>计划版本与责任边界</h2><div class="brief-alignment">' + B.alignment.map(function (r) { return '<p><strong>' + h(r[0]) + '</strong>' + h(r[1]) + '</p>'; }).join('') + '</div><p>会议目录计划包含 P1–P9；启动日、节奏、产品边界等仍列为需确认事项，本页不据此承诺实际日历。</p></section>' +
      '<details class="brief-legacy-plan"><summary>查看 11.28 历史九层说明与 0–6 阶段路线</summary>' + legacy + '</details>';
  }
  function downloadBar() {
    return '<section class="foundation-downloads" aria-label="本期材料下载"><strong>本期材料</strong>' + B.downloads.map(function (d) { return '<a href="' + h(d.url) + '" download>' + h(d.label) + '</a>'; }).join('') + '</section>';
  }
  function foundationTable(s) {
    return '<div class="foundation-table-wrap" tabindex="0" role="region" aria-label="' + h(s.tableLabel || s.title) + '"><table class="foundation-interface-table"><thead><tr>' + s.columns.map(function (c) { return '<th scope="col">' + h(c) + '</th>'; }).join('') + '</tr></thead><tbody>' + s.rows.map(function (r) {
      return '<tr><th scope="row"><strong>' + h(r.name) + '</strong><code>' + h(r.api) + '</code></th><td data-label="' + h(s.columns[1]) + '">' + r.input.map(h).join('<br>') + '</td><td data-label="' + h(s.columns[2]) + '">' + r.output.map(h).join('<br>') + '</td></tr>';
    }).join('') + '</tbody></table></div>';
  }
  function foundationPage(s) {
    if (B.edition === 'two-figures-one-table-v5') return window.LayerReport.page(B,s);
    if (B.edition === 'readable-workflow-v4') return window.ReadableReport.page(B,s);
    if (B.edition === 'workflow-interfaces-v3') return window.WorkflowReport.page(B,s);
    if (B.edition === 'data-organization-v2' && !s.pipeline) return window.FoundationResearch.page(B,s);
    var body = '';
    if (s.diagramSVG) {
      body += '<div class="foundation-diagram-layout' + (s.finding ? '' : ' full-width') + '"><figure class="foundation-figure"><figcaption>' + h(s.diagramGuide) + '</figcaption><div class="foundation-svg-scroll" tabindex="0" role="region" aria-label="' + h(s.title) + '，小屏可横向查看">' + s.diagramSVG + '</div></figure>';
      if (s.finding) body += '<aside class="foundation-finding"><h2>' + h(s.finding.title) + '</h2>' + s.finding.items.map(function (f) { return '<div><h3>' + h(f.label) + '</h3><p>' + h(f.text) + '</p></div>'; }).join('') + '</aside>';
      body += '</div>';
    }
    if (s.rows) body += foundationTable(s);
    if (s.pipeline) body += '<section class="foundation-pipeline"><h2>' + h(s.pipelineTitle) + '</h2><ol>' + s.pipeline.map(function (p) { return '<li><strong>' + h(p[0]) + '</strong><span>' + h(p[1]) + '</span></li>'; }).join('') + '</ol></section><div class="foundation-next-columns"><section><h2>先验证四类问题</h2><ul>' + s.validation.map(function (v) { return '<li><strong>' + h(v[0]) + '</strong>' + h(v[1]) + '</li>'; }).join('') + '</ul></section><section><h2>近期交付与待对齐</h2><ul>' + s.deliverables.map(function (v) { return '<li><strong>' + h(v[0]) + '</strong>' + h(v[1]) + '</li>'; }).join('') + '</ul></section></div>';
    body += '<div class="foundation-impact"><strong>' + h(s.impactLabel || '接口影响') + '</strong><p>' + h(s.implication) + '</p></div>';
    body += '<details class="foundation-speaker-notes"><summary>讲解备注与详细约定</summary>' + s.notes.map(function (p) { return '<p>' + h(p) + '</p>'; }).join('') + '</details>';
    return body;
  }
  function foundationAppendix() {
    if (B.edition === 'two-figures-one-table-v5') return window.LayerReport.appendix(B);
    if (B.edition === 'readable-workflow-v4') return window.ReadableReport.appendix(B);
    if (B.edition === 'workflow-interfaces-v3') return window.WorkflowReport.appendix(B);
    if (B.edition === 'data-organization-v2') return window.FoundationResearch.appendix(B);
    return '<div class="page-intro"><span class="eyebrow">12.04 本期备查</span><h1>基础层接口与调研资料</h1><p>与本期 8 页主讲配套；架构和 API 已核对，接口与组合方案仍为待验证草案。</p></div>' + downloadBar() + '<section class="brief-appendix-block"><h2>会议要求内容复核</h2><p>已覆盖本人应说明的数据结构、公共计算、几何适配、接口草案及近期交付。接口定稿、四库集成、性能和工程规模验证仍属后续工作。</p><div class="foundation-appendix-grid">' + B.review.map(function (r) { return '<article><h3>' + h(r[0]) + '</h3><p>' + h(r[1]) + '</p></article>'; }).join('') + '</div></section><section class="brief-appendix-block"><h2>当前需要共同确定</h2><ul class="foundation-questions">' + B.openQuestions.map(function (q) { return '<li>' + h(q) + '</li>'; }).join('') + '</ul></section><section class="brief-appendix-block"><h2>版本与证据范围</h2><p>' + h(B.evidenceScope) + '</p><div class="foundation-version-grid">' + B.versions.map(function (v) { return '<div><strong>' + h(v[0]) + '</strong><span>' + h(v[1]) + '</span><code>' + h(v[2]) + '</code></div>'; }).join('') + '</div></section><section class="brief-appendix-block"><h2>历史汇报</h2><p>保留各期当时的结论与边界，查阅时以对应日期为准。</p><div class="brief-downloads"><a class="button" href="#report/2026-12-01/overview">12.01 架构参照</a><a class="button" href="#appendix/2026-12-01">12.01 备查材料</a><a class="button" href="#report/2026-11-28/overview">11.28 首次调研</a></div></section>';
  }
  function foundationPlan(legacy) {
    if (B.edition === 'two-figures-one-table-v5') return '<section class="layer-appendix"><h1>当前交付范围与下一步验证</h1>'+window.LayerReport.audit(B)+'</section>';
    if (B.edition === 'readable-workflow-v4') return '<article class="readable-slide briefing-slide"><h1>从具体工作验证公共服务</h1>' + window.ReadableReport.page(B,B.slides[B.slides.length-1]) + '</article>';
    if (B.edition === 'workflow-interfaces-v3') return '<div class="page-intro"><span class="eyebrow">本期设计与验证</span><h1>先验证接口怎样组合工作</h1><p>以带孔 CAD、共享表面与候选修改为主线。以下为待验证方案。</p></div>' + window.WorkflowReport.page(B,B.slides[B.slides.length-1]);
    var s = B.slides[B.slides.length-1];
    return '<div class="page-intro"><span class="eyebrow">依据 12.01 新纪要 · 12.04 整理</span><h1>基础层近期设计与验证</h1><p>先复用现有 CAD 内核，统一几何和网格数据接口，再通过小模型验证交接。以下为计划与设计建议。</p></div>' + foundationPage(s) + '<section class="brief-appendix-block"><h2>本轮范围</h2><p>覆盖 CAD 访问、调用内核完成有限修复、网格与半边/体数据、公共计算、索引与八叉树基础结构。完整动态 AMR 等按会议安排暂缓。</p></section><details class="brief-legacy-plan"><summary>查看 11.28 历史九层构想与阶段路线</summary>' + legacy + '</details>';
  }
  window.MeshBriefing = { data:B, use:use, graph:graph, slide:slide, nav:nav, pager:pager, evidence:evidence, appendix:appendix, plan:plan, comparison:comparison, catalog:function (type,focus,step,options) { if (B.edition === 'two-figures-one-table-v5' && type === 'interfaces' && options && options.delivery) return window.LayerReport.interfaces(B,options); return ['workflow-interfaces-v3','readable-workflow-v4','two-figures-one-table-v5'].includes(B.edition) ? window.WorkflowReport.catalog(B,type,focus,step,options&&options.layer) : window.FoundationResearch.catalog(B,type,focus); } };
  document.addEventListener('click', function (event) {
    var button=event.target.closest('[data-reading-step]');
    if (!button) return;
    var block=button.closest('[data-reading-for]');
    var s=B.slides.find(function (x) { return x.id===block.dataset.readingFor; });
    if (!s) return;
    var all=button.dataset.readingStep==='all';
    var r=all ? null : s.graph.reading[Number(button.dataset.readingStep)];
    block.querySelectorAll('[data-reading-step]').forEach(function (b) { b.setAttribute('aria-pressed',String(b===button)); });
    block.querySelector('.brief-reading-caption').textContent=all ? s.graph.guide : r.text;
    block.querySelectorAll('[data-node-id]').forEach(function (n) { var selected=all || r.nodes.includes(n.dataset.nodeId); n.classList.toggle('reading-dim',!selected); n.classList.toggle('reading-selected',!all && selected); });
    block.querySelectorAll('[data-edge-id]').forEach(function (e) { e.classList.toggle('reading-dim',!all && !r.edges.includes(Number(e.dataset.edgeId))); });
  });
}());
