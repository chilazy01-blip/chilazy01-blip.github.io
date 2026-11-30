'use strict';
(function () {
  var B = window.MESH_DATA.briefing;
  function h(v) { return String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'); }
  function route(id) { return '#report/' + B.id + '/' + id; }
  function link(url, title, cls) { return '<a class="' + (cls || '') + '" href="' + h(url) + '" target="_blank" rel="noopener noreferrer">' + h(title) + '</a>'; }
  function graph(g, key) {
    var marker = 'brief-arrow-' + key;
    return '<svg class="brief-graph" viewBox="0 0 1000 ' + g.height + '" role="img" aria-label="' + h(g.title) + '"><title>' + h(g.title) + '</title><defs><marker id="' + marker + '" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#718e9f"/></marker></defs>' +
      g.edges.map(function (e) { return '<path class="brief-edge' + (e.feedback ? ' feedback' : '') + '" d="' + h(e.path) + '" marker-end="url(#' + marker + ')"/>' + (e.label ? '<text class="brief-edge-label" x="' + e.x + '" y="' + e.y + '" text-anchor="middle">' + h(e.label) + '</text>' : ''); }).join('') +
      g.nodes.map(function (n) { return '<g class="brief-node node-' + h(n.kind) + '"><rect x="' + n.x + '" y="' + n.y + '" width="' + n.w + '" height="68" rx="11"/><text class="brief-node-title" x="' + (n.x + n.w / 2) + '" y="' + (n.y + 28) + '" text-anchor="middle">' + h(n.label) + '</text><text class="brief-node-sub" x="' + (n.x + n.w / 2) + '" y="' + (n.y + 51) + '" text-anchor="middle">' + h(n.sub) + '</text></g>'; }).join('') + '</svg>';
  }
  function legend() { return '<div class="brief-legend"><span class="legend-control">规划与执行</span><span class="legend-geometry">几何查询</span><span class="legend-data">网格状态</span><span class="legend-algorithm">算法操作</span><span class="legend-check">核验</span></div>'; }
  function summaries(s) { return '<div class="brief-summary">' + s.summary.map(function (t) { return '<p>' + h(t) + '</p>'; }).join('') + '</div>'; }
  function diagram(g, key) { return '<div class="brief-diagram" tabindex="0" role="region" aria-label="' + h(g.title) + '">' + graph(g, key) + '</div>'; }
  function overview() {
    return '<div class="brief-opening"><div class="brief-thesis"><span class="eyebrow">本次要讲清</span><h2>现成能力怎样组织，<br>我们需要补齐哪些协议？</h2><p>先借鉴模型、算法与程序化接口，再明确候选网格怎样被核验、接受和追溯。</p></div><div class="brief-reference-list">' +
      [['Gmsh','引擎内部：几何、模型与网格'],['SALOME / SMESH','平台集成：算法插件与子网格状态'],['Ansys Prime','商业能力：公开客户端与服务边界']].map(function (r) { return '<div><strong>' + r[0] + '</strong><p>' + r[1] + '</p></div>'; }).join('') + '</div></div>' +
      '<div class="brief-questions">' + [['数据放哪里','模型、网格与候选状态'],['操作怎样执行','调用入口、依赖与预算'],['结果怎样接受','检查、失败反馈与版本']].map(function (r) { return '<div><strong>' + r[0] + '</strong><p>' + r[1] + '</p></div>'; }).join('') + '</div>' +
      '<p class="brief-scope">证据：固定源码与官方文档。尚未构建或运行基准；我们的架构与组件采用仍是设计目标。</p>';
  }
  function reference(s, key) {
    return legend() + diagram(s.graph, key) + '<div class="brief-lens">' + s.lens.map(function (r) { return '<div><span>' + h(r[0]) + '</span><strong>' + h(r[1]) + '</strong></div>'; }).join('') + '</div>' + summaries(s) + (s.graph.note ? '<p class="brief-scope">' + h(s.graph.note) + '</p>' : '');
  }
  function ours(s, key) {
    return legend() + diagram(s.graph, key) + '<div class="brief-module-map">' + B.moduleMap.map(function (r) { return '<div><strong>' + h(r[0]) + '</strong><span>' + h(r[1]) + '</span></div>'; }).join('') + '</div>' +
      '<div class="brief-direct-compare"><div><strong>参照的组织方式</strong><p>Gmsh：模型与 API；SMESH：子网格与插件；Prime：客户端与服务。</p></div><div><strong>我们的组合目标</strong><p>统一规格与预算；候选核验后接受；运行记录关联输入、规则与结果版本。</p></div></div>';
  }
  function foundation() {
    return '<div class="brief-foundations">' + B.foundation.map(function (f) { return '<article><span class="brief-foundation-layer">' + h(f.layer) + '</span><h2>' + h(f.name) + '</h2><p>' + h(f.need) + '</p><div><span>候选方向</span><strong>' + h(f.candidate) + '</strong></div><div><span>下一步核对</span><p>' + h(f.verify) + '</p></div></article>'; }).join('') + '</div>' +
      '<p class="brief-foundation-note">L3 以只读几何查询为讨论边界；L4 数据与算子接口同网格模块协作。精确谓词的保证范围、空间索引的更新和资源预算需要分别验证。</p>' +
      '<p class="brief-scope">以上为调研候选，尚未完成集成或性能验证。CAD 修复与持久模型关联按开发计划排除，最终范围待组内对齐。</p>';
  }
  function next() {
    return '<div class="brief-next-grid"><section><span class="eyebrow">建议的最小验证</span><h2>让一次节点修改走完交接</h2><ol><li>检查干净 STEP，调用投影与法向查询。</li><li>约定节点修改的输入、候选输出和失败返回。</li><li>核对相邻单元，保留版本与检查证据。</li></ol><p>先明确接口；运行后再填写耗时、内存和失败记录。</p></section><section class="brief-decisions"><span class="eyebrow">本次请团队确认</span><h2>两个影响接口的边界</h2><p><strong>L3 的只读范围</strong><br>是否按开发计划排除 CAD 修复，保留投影、求交等查询？</p><p><strong>最先协作的接口</strong><br>基础模块与网格模块先共同确定哪些数据访问和算子输入输出？</p></section></div>' +
      '<div class="brief-finish"><span>已形成：架构对照、商业公开接口、基础能力与验证问题。</span><strong>主讲 13 分钟 · 预留 2 分钟讨论</strong></div>';
  }
  function slide(id, print) {
    var s = B.slides.find(function (x) { return x.id === id; }) || B.slides[0];
    var key = (print ? 'print-' : 'view-') + s.id;
    var content = s.kind === 'overview' ? overview() : s.kind === 'reference' ? reference(s, key) : s.kind === 'ours' ? ours(s, key) : s.kind === 'foundation' ? foundation() : next();
    return '<article class="briefing-slide brief-kind-' + h(s.kind) + '" data-brief-slide="' + h(s.id) + '"><header class="briefing-head"><div class="briefing-meta"><span>' + h(s.subtitle) + '</span><span>' + h(s.time) + ' · ' + s.minutes + ' 分钟</span></div><div class="briefing-title"><h1>' + h(s.title) + '</h1>' + (s.refs.length ? '<button class="button button-quiet brief-source-button" type="button" data-brief-evidence="' + h(s.id) + '">本页依据</button>' : '') + '</div></header>' + content + '</article>';
  }
  function nav(id) { return '<nav class="briefing-nav" aria-label="本次汇报目录">' + B.slides.map(function (s, i) { return '<a href="' + route(s.id) + '"' + (id === s.id ? ' aria-current="page"' : '') + '><span>' + (i + 1) + '</span>' + h(s.label) + '</a>'; }).join('') + '</nav>'; }
  function pager(id) {
    var i = B.slides.findIndex(function (s) { return s.id === id; });
    return '<nav class="briefing-pager" aria-label="汇报翻页"><button class="button" type="button" data-page-step="-1"' + (i <= 0 ? ' disabled' : '') + '>上一页</button><a href="downloads/briefing-guide-20261201.md" download>下载辅助讲解稿 · MD</a><a href="#appendix">查看备查材料</a><span>' + (i + 1) + ' / ' + B.slides.length + '</span><button class="button button-dark" type="button" data-page-step="1"' + (i === B.slides.length - 1 ? ' disabled' : '') + '>下一页</button></nav>';
  }
  function evidence(id) {
    var s = B.slides.find(function (x) { return x.id === id; });
    return '<div class="evidence-links">' + s.refs.map(function (id) { var r = B.sources.find(function (x) { return x.id === id; }); return link(r.url, r.title, 'evidence-item'); }).join('') + '</div><p class="evidence-note">查阅与整理：2026.12.01。开源架构沿用 11.28 固定提交；Prime 只核对官方公开调用边界。主图是职责示意，未执行构建或性能测试。</p>';
  }
  function comparison() { return '<div class="brief-comparison-wrap" tabindex="0" role="region" aria-label="架构机制比较表，可横向滚动"><table class="brief-comparison"><thead><tr><th>维度</th><th>Gmsh</th><th>SMESH</th><th>Prime 公开接口</th><th>我们的目标</th></tr></thead><tbody>' + B.comparison.map(function (r) { return '<tr>' + r.map(function (v,i) { return '<' + (i ? 'td' : 'th') + '>' + h(v) + '</' + (i ? 'td' : 'th') + '>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>'; }
  function appendix() {
    return '<div class="page-intro"><span class="eyebrow">主讲以外 · 按问题查阅</span><h1>备查材料</h1><p>保留完整来源、历史样本与九层细节；主讲选择两项开源参照及一个商业调用架构。</p></div>' +
      '<section class="brief-appendix-block"><h2>为什么选择这些样本</h2><div class="brief-sample-list">' + B.sampleSelection.map(function (r) { return '<article><span class="tag">' + h(r[1]) + '</span><strong>' + h(r[0]) + '</strong><p>' + h(r[2]) + '</p><a class="text-link" href="#report/2026-11-28/' + r[3] + '">查看原调研</a></article>'; }).join('') + '</div></section>' +
      '<section class="brief-appendix-block"><h2>把可对应的机制放在一起看</h2><p>不同项目范围不同，未核实的机制保留未知。没有运行与故障注入测试，不据此排名性能或可靠性。</p>' + comparison() + '</section>' +
      '<section class="brief-appendix-block"><h2>当前需要对齐的口径</h2><div class="brief-alignment">' + B.alignment.map(function (r) { return '<p><strong>' + h(r[0]) + '</strong>' + h(r[1]) + '</p>'; }).join('') + '</div></section>' +
      '<section class="brief-appendix-block"><h2>术语与资料</h2><div class="glossary-grid">' + B.glossary.map(function (r) { return '<article><h3>' + h(r[0]) + '</h3><p>' + h(r[1]) + '</p></article>'; }).join('') + '</div><div class="brief-downloads"><a class="button button-dark" href="downloads/briefing-guide-20261201.md" download>下载辅助理解与讲解稿</a><a class="button" href="#report/2026-11-28/matrix">历史九层矩阵</a><a class="button" href="#sources">固定版本与官方来源</a></div></section>';
  }
  function plan(legacy) {
    return '<div class="page-intro"><span class="eyebrow">当前讨论口径 · 2026.12.01</span><h1>从任务与模块接口理解平台</h1><p>九层是设计职责，三大模块是会议分工；以下均为架构目标，运行与阶段验收尚未完成。</p></div>' +
      '<section class="brief-plan-diagram">' + diagram(B.slides[4].graph, 'plan') + '</section><div class="brief-module-map">' + B.moduleMap.map(function (r) { return '<div><strong>' + h(r[0]) + '</strong><span>' + h(r[1]) + '</span></div>'; }).join('') + '</div>' +
      '<section class="brief-appendix-block"><h2>计划版本与责任边界</h2><div class="brief-alignment">' + B.alignment.map(function (r) { return '<p><strong>' + h(r[0]) + '</strong>' + h(r[1]) + '</p>'; }).join('') + '</div><p>会议目录计划包含 P1–P9；启动日、节奏、产品边界等仍列为需确认事项，本页不据此承诺实际日历。</p></section>' +
      '<details class="brief-legacy-plan"><summary>查看 11.28 历史九层说明与 0–6 阶段路线</summary>' + legacy + '</details>';
  }
  window.MeshBriefing = { data:B, graph:graph, slide:slide, nav:nav, pager:pager, evidence:evidence, appendix:appendix, plan:plan, comparison:comparison };
}());
