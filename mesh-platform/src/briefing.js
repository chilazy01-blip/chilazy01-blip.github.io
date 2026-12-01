'use strict';
(function () {
  var B = window.MESH_DATA.briefing;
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
  function meaning(s) { return '<div class="brief-page-meaning"><div><strong>拿流道举例</strong><p>' + h(s.example) + '</p></div><div><strong>对我们的设计意味着</strong><p>' + h(s.implication) + '</p></div></div>'; }
  function overview() {
    return '<div class="brief-opening brief-plain-opening"><div class="brief-thesis"><span class="eyebrow">用同一个任务理解所有页面</span><h2>给流道生成计算网格</h2><p>输入一个流道模型，要求入口附近更细，生成网格后检查并导出。</p><div class="brief-case-steps"><span>输入模型</span><span>设置要求</span><span>生成网格</span><span>检查导出</span></div></div><div class="brief-reference-list">' +
      [['Gmsh','算法怎样拿到几何和网格？'],['SALOME / SMESH','不同算法和局部参数怎样管理？'],['Ansys Prime','现成商业引擎怎样被程序调用？']].map(function (r) { return '<div><strong>' + r[0] + '</strong><p>' + r[1] + '</p></div>'; }).join('') + '</div></div>' +
      '<div class="brief-questions">' + [['总体架构','需要哪些部分，各部分怎样连接'],['基础模块','哪些能力能复用，怎样交给算法'],['下一步','先核对接口，再验证小例子']].map(function (r) { return '<div><strong>' + r[0] + '</strong><p>' + r[1] + '</p></div>'; }).join('') + '</div>' +
      '<p class="brief-scope">证据：固定源码与官方文档。尚未构建或运行基准；我们的架构与组件采用仍是设计目标。</p>';
  }
  function reference(s, key) {
    return diagram(s.graph, key, s.id) + meaning(s);
  }
  function ours(s, key) {
    return diagram(s.graph, key, s.id) + meaning(s);
  }
  function foundation() {
    return '<div class="brief-foundations">' + B.foundation.map(function (f) { return '<article><span class="brief-foundation-layer">' + h(f.layer) + '</span><h2>' + h(f.name) + '</h2><p>' + h(f.need) + '</p><div><span>候选方向</span><strong>' + h(f.candidate) + '</strong></div><div><span>下一步核对</span><p>' + h(f.verify) + '</p></div></article>'; }).join('') + '</div>' +
      '<p class="brief-foundation-note">一个节点移动会同时用到这些支撑：查曲面投影、判断相邻单元、安排计算资源。</p>' +
      '<p class="brief-scope">本轮只列候选，尚未集成或实测。几何先按只读范围讨论，网格数据与算子接口由基础、网格模块共同约定。</p>';
  }
  function next() {
    return '<div class="brief-next-grid"><section><span class="eyebrow">下一步建议留下三份结果</span><h2>先用一个节点修改核对接口</h2><ol><li>几何查询结果：原位置与曲面投影。</li><li>候选网格：修改前后的位置与单元。</li><li>检查报告：是否可接受，问题在哪里。</li></ol><p>先交接口草案；小例子实现后再记录测量。</p></section><section class="brief-decisions"><span class="eyebrow">本次请团队确认</span><h2>先明确两项协作事项</h2><p><strong>几何先做哪些能力？</strong><br>按只读范围保留投影、求交等查询，CAD 修复是否排除？</p><p><strong>先共同约定哪些输入输出？</strong><br>基础模块怎样提供查询，网格模块怎样提交修改与检查？</p></section></div>' +
      '<div class="brief-finish"><span>已做资料调研；接口实现和性能测量待推进。</span><strong>主讲 13 分钟 · 预留 2 分钟讨论</strong></div>';
  }
  function slide(id, print) {
    var s = B.slides.find(function (x) { return x.id === id; }) || B.slides[0];
    var key = (print ? 'print-' : 'view-') + s.id;
    var content = s.kind === 'overview' ? overview() : s.kind === 'reference' ? reference(s, key) : s.kind === 'ours' ? ours(s, key) : s.kind === 'foundation' ? foundation() : next();
    return '<article class="briefing-slide brief-kind-' + h(s.kind) + '" data-brief-slide="' + h(s.id) + '"><header class="briefing-head"><div class="briefing-meta"><span>' + h(s.subtitle) + '</span><span>' + h(s.time) + ' · ' + s.minutes + ' 分钟</span></div><div class="briefing-title"><h1>' + h(s.title) + '</h1>' + (s.refs.length ? '<button class="button button-quiet brief-source-button" type="button" data-brief-evidence="' + h(s.id) + '">依据与术语</button>' : '') + '</div><p class="brief-takeaway"><strong>本页结论</strong>' + h(s.takeaway) + '</p></header>' + content + '</article>';
  }
  function nav(id) { return '<nav class="briefing-nav" aria-label="本次汇报目录">' + B.slides.map(function (s, i) { return '<a href="' + route(s.id) + '"' + (id === s.id ? ' aria-current="page"' : '') + '><span>' + (i + 1) + '</span>' + h(s.label) + '</a>'; }).join('') + '</nav>'; }
  function pager(id) {
    var i = B.slides.findIndex(function (s) { return s.id === id; });
    return '<nav class="briefing-pager" aria-label="汇报翻页"><button class="button" type="button" data-page-step="-1"' + (i <= 0 ? ' disabled' : '') + '>上一页</button><a href="downloads/briefing-guide-20261201.md" download>下载辅助讲解稿 · MD</a><a href="#appendix">查看备查材料</a><span>' + (i + 1) + ' / ' + B.slides.length + '</span><button class="button button-dark" type="button" data-page-step="1"' + (i === B.slides.length - 1 ? ' disabled' : '') + '>下一页</button></nav>';
  }
  function evidence(id) {
    var s = B.slides.find(function (x) { return x.id === id; });
    return '<div class="evidence-links">' + s.refs.map(function (id) { var r = B.sources.find(function (x) { return x.id === id; }); return link(r.url, r.title, 'evidence-item'); }).join('') + '</div>' + ((s.technical || []).length ? '<div class="brief-technical"><h3>中文职责对应的技术名字</h3>' + s.technical.map(function (r) { return '<p><strong>' + h(r[0]) + '</strong>' + h(r[1]) + '</p>'; }).join('') + '</div>' : '') + '<p class="evidence-note">查阅与整理：2026.12.01。开源架构沿用 11.28 固定提交；Prime 只核对官方公开调用边界。主图是与本页问题有关的职责示意，未执行构建或性能测试。</p>';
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
