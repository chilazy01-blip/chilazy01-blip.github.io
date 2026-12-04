'use strict';
(function () {
  var state = {
    data: { query:'', group:'all', priority:'all', open:new Set() },
    interfaces: { query:'', group:'all', priority:'all', open:new Set() }
  };
  function h(x) { return String(x == null ? '' : x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;'); }
  function code(x) { return '<code>' + h(x) + '</code>'; }
  function route(b,type,id) { return '#catalog/' + b.id + '/' + type + (id ? '/' + id : ''); }
  function isCurrent(b) { return b.edition === 'data-organization-v2'; }
  function dataGroup(d) {
    var n = Number(d.id.slice(1));
    return n <= 5 ? 'common' : n <= 14 ? 'L3' : n <= 23 || n === 26 ? 'L4' : n === 25 ? 'OCT' : 'L2';
  }
  function links(b, pairs, type) {
    return '<div class="foundation-catalog-links">' + pairs.map(function (p) {
      return '<a href="' + route(b,type || p[0],type ? p[0] : '') + '">' + h(type ? p[0] + ' ' + p[1] : p[1]) + '</a>';
    }).join('') + '</div>';
  }
  function table(s) {
    return '<div class="foundation-table-wrap"><table class="foundation-interface-table"><thead><tr>' + s.columns.map(function (c) { return '<th scope="col">' + h(c) + '</th>'; }).join('') + '</tr></thead><tbody>' + s.rows.map(function (r) {
      return '<tr><th scope="row"><strong>' + h(r.name) + '</strong>' + code(r.api) + '</th><td data-label="' + h(s.columns[1]) + '">' + r.input.map(h).join('<br>') + '</td><td data-label="' + h(s.columns[2]) + '">' + r.output.map(h).join('<br>') + '</td></tr>';
    }).join('') + '</tbody></table></div>';
  }
  function details(b,s) {
    if (!s.organization) return '';
    return '<details class="foundation-extra"><summary>展开数据对象、功能入口与术语解释</summary>' +
      '<div class="foundation-explanation">' + s.explanation.map(function (p) { return '<p>' + h(p) + '</p>'; }).join('') + '</div>' +
      '<div class="foundation-org-wrap"><table class="foundation-org-table"><thead><tr><th scope="col">组件或真实入口</th><th scope="col">保存或提供的数据</th><th scope="col">功能怎样访问</th></tr></thead><tbody>' +
      s.organization.map(function (r) { return '<tr>' + r.map(function (v,i) { return '<' + (i ? 'td' : 'th scope="row"') + '>' + h(v) + '</' + (i ? 'td' : 'th') + '>'; }).join('') + '</tr>'; }).join('') +
      '</tbody></table></div><p class="foundation-detail-intro">对应我们需要交付的公共数据：</p>' + links(b,s.dataTargets,'data') + '</details>';
  }
  function page(b,s) {
    var out = '';
    if (s.catalogLinks && !s.catalogLinksAfter) out += links(b,s.catalogLinks);
    if (s.diagramSVG) {
      out += '<figure class="foundation-figure foundation-v2-diagram"><figcaption>' + h(s.diagramGuide) + '</figcaption><div class="foundation-svg-scroll" tabindex="0" role="region" aria-label="' + h(s.title) + '，小屏可横向查看">' + s.diagramSVG + '</div></figure>';
    }
    if (s.meanings) out += '<div class="foundation-meaning-grid">' + s.meanings.map(function (r) { return '<section><h2>' + h(r[0]) + '</h2><p>' + h(r[1]) + '</p></section>'; }).join('') + '</div>';
    if (s.rows) out += table(s);
    if (s.dataHandoffs) out += '<div class="foundation-data-handoffs">' + s.dataHandoffs.map(function (c) {
      return '<section><h2>' + h(c.title) + '</h2><p class="foundation-handoff-scope">' + h(c.scope) + '</p><dl>' +
        c.fields.map(function (f) { return '<div><dt>' + h(f[0]) + '</dt><dd>' + h(f[1]) + '</dd></div>'; }).join('') + '</dl></section>';
    }).join('') + '</div>';
    if (s.dataExample) out += '<section class="foundation-data-example"><div class="foundation-example-heading"><h2>' + h(s.dataExample.title) + '</h2>' + (s.catalogLinks ? links(b,s.catalogLinks) : '') + '</div><p>' + h(s.dataExample.text) + '</p></section>';
    if (s.apiSummary) out += '<div class="foundation-table-wrap"><table class="foundation-interface-table foundation-api-summary"><thead><tr><th scope="col">接口分组</th><th scope="col">具体包含什么</th></tr></thead><tbody>' +
      s.apiSummary.map(function (r) { return '<tr><th scope="row">' + h(r.name) + '<span class="foundation-summary-count">' + h(r.count) + ' 项</span></th><td data-label="具体包含什么">' + h(r.detail) + '</td></tr>'; }).join('') +
      '</tbody></table></div>';
    if (s.apiExample) {
      var ex=s.apiExample;
      out += '<nav class="foundation-api-groups" aria-label="完整接口按模块查阅">' + s.apiGroups.map(function (g) {
        return '<a href="' + route(b,'interfaces',g[0]) + '">' + h(g[1]) + '</a>';
      }).join('') + '</nav><section class="foundation-api-example" aria-label="完整接口调用例子"><pre>' + code(ex.call) + '</pre><div class="foundation-api-flow">' +
        ex.steps.map(function (step) { return '<section><h2>' + h(step[0]) + '</h2><p>' + h(step[1]) + '</p></section>'; }).join('') +
        '</div><p class="foundation-api-case">' + h(ex.case) + '</p></section>';
    }
    if (s.catalogLinks && s.catalogLinksAfter && !s.dataHandoffs) out += links(b,s.catalogLinks);
    if (!s.dataHandoffs) out += '<div class="foundation-impact"><strong>' + h(s.impactLabel || '我们的交付') + '</strong><p>' + h(s.implication) + '</p></div>';
    out += details(b,s);
    out += '<details class="foundation-speaker-notes"><summary>讲解备注与详细约定</summary>' + s.notes.map(function (p) { return '<p>' + h(p) + '</p>'; }).join('') + '</details>';
    return out;
  }
  function sourceLinks(b,refs) {
    if (!refs.length) return '<span>平台设计约定</span>';
    return refs.map(function (id) {
      var s=b.sources.find(function (s) { return s.id===id || id==='M1' && s.id==='meeting-scope'; });
      return s ? '<a href="' + h(s.url) + '" target="_blank" rel="noopener noreferrer">' + h(id + ' ' + s.title) + '</a>' : '<span>' + h(id) + '</span>';
    }).join('');
  }
  function dataCard(b,d) {
    return '<details class="foundation-catalog-card" id="catalog-' + h(d.id) + '" data-catalog-id="' + h(d.id) + '"' + (state.data.open.has(d.id) ? ' open' : '') + '><summary><span class="catalog-record-id">' + h(d.id) + '</span><span class="catalog-record-title">' + h(d.name) + '<small>' + h(d.meaning) + '</small></span><span class="catalog-record-meta">' + h(d.layer) + ' · ' + h(d.priority) + '</span></summary>' +
      '<div class="catalog-record-body"><p class="catalog-record-status">平台设计草案 · ' + h(d.priority) + ' 优先级</p><table class="catalog-fields"><thead><tr><th scope="col">字段或组成</th><th scope="col">类型</th><th scope="col">具体含义</th></tr></thead><tbody>' +
      d.fields.map(function (f) { return '<tr><th scope="row">' + code(f.name) + '</th><td data-label="类型">' + h(f.type) + '</td><td data-label="具体含义">' + h(f.meaning) + '</td></tr>'; }).join('') + '</tbody></table>' +
      '<h3>使用规则</h3><ul>' + d.rules.map(function (r) { return '<li>' + h(r) + '</li>'; }).join('') + '</ul><p><strong>产生者：</strong>' + h(d.producers) + '</p><p><strong>使用者：</strong>' + h(d.consumers) + '</p>' +
      '<div class="catalog-source-links"><strong>设计依据与上游参考</strong>' + sourceLinks(b,d.sources) + '</div><a class="text-link catalog-permalink" href="' + route(b,'data',d.id) + '">定位到此项</a></div></details>';
  }
  function apiCard(b,a) {
    var fields=[['输入',a.inputs],['输出',a.outputs],['调用者',a.callers],['实现落点',a.backend],['修改和生命周期',a.effects],['错误与边界',a.failures],['验收例',a.acceptance]];
    return '<details class="foundation-catalog-card" id="catalog-' + h(a.id) + '" data-catalog-id="' + h(a.id) + '"' + (state.interfaces.open.has(a.id) ? ' open' : '') + '><summary><span class="catalog-record-id">' + h(a.id) + '</span><span class="catalog-record-title">' + code(a.name) + '<small>' + h(a.purpose) + '</small></span><span class="catalog-record-meta">' + h(a.group) + ' · ' + h(a.priority) + '</span></summary>' +
      '<div class="catalog-record-body"><p class="catalog-record-status">平台拟议接口 · ' + h(a.status) + '</p><pre>' + code(a.signature) + '</pre><dl class="catalog-definition-list">' +
      fields.map(function (r) { return '<div><dt>' + h(r[0]) + '</dt><dd>' + h(r[1]) + '</dd></div>'; }).join('') + '</dl><h3>对应数据合同</h3>' +
      links(b,a.data_ids.map(function (id) { var d=b.catalog.data.find(function (d) { return d.id===id; }); return [id,d.name]; }),'data') +
      '<div class="catalog-source-links"><strong>设计依据与上游参考</strong>' + sourceLinks(b,a.sources) + '</div><a class="text-link catalog-permalink" href="' + route(b,'interfaces',a.id) + '">定位到此项</a></div></details>';
  }
  function items(b,type) { return b.catalog[type]; }
  function filtered(b,type) {
    var f=state[type],q=f.query.trim().toLowerCase();
    return items(b,type).filter(function (r) {
      return (f.group==='all' || (type==='data' ? dataGroup(r) : r.group)===f.group) &&
        (f.priority==='all' || r.priority===f.priority) && (!q || JSON.stringify(r).toLowerCase().includes(q));
    });
  }
  function records(b,type) {
    var rows=filtered(b,type);
    return rows.length ? rows.map(function (r) { return type==='data' ? dataCard(b,r) : apiCard(b,r); }).join('') : '<p class="catalog-no-results">没有匹配条目，请清空关键词或调整筛选。</p>';
  }
  function options(b) {
    return '<details class="catalog-options"><summary>统一参数对象：16 组 options / policy 字段</summary><div class="catalog-option-grid">' +
      b.catalog.options.map(function (o) { return '<article><h3>' + code(o.name) + '</h3><p><strong>字段：</strong>' + h(o.fields) + '</p><p>' + h(o.meaning) + '</p></article>'; }).join('') + '</div></details>';
  }
  function catalog(b,type,focus) {
    var isData=type==='data', f=state[type];
    if (focus) { f.query='';f.group='all';f.priority='all';f.open.add(focus); }
    var groups=isData ? [['common','跨层共同约定'],['L2','L2 计算与索引'],['L3','L3 几何适配与结果'],['L4','L4 网格与修改'],['OCT','共享八叉树']] : [['L1','L1 运行支持'],['L2','L2 计算与索引'],['L3','L3 几何适配（本轮 CAD）'],['L4','L4 共享网格'],['OCT','共享八叉树']];
    return '<div class="foundation-catalog" data-catalog-type="' + type + '"><div class="page-intro"><span class="eyebrow">本轮 P1 / P2 / P3 / P6 基础层 · v0.1 草案</span><h1>' + (isData ? '27 组公共数据：字段与含义' : '58 个公共接口：输入、输出与实现') + '</h1><p>' +
      (isData ? '逐项说明保存什么、谁产生、谁使用、修改后怎样保持有效。一个编号可包含一组紧密关联的记录。' : '逐项给出语义签名、调用者、后端入口、修改与失败规则、验收例。A 为主线优先定稿，B 为近期协作，C 为后续扩展。') +
      '</p><p class="foundation-catalog-scope">' + h(b.scopeNote) + ' <a href="#report/' + b.id + '/l3-scope">查看 L3 职责与本轮覆盖</a></p></div><nav class="catalog-tabs" aria-label="本轮草案清单"><a href="' + route(b,'data') + '"' + (isData ? ' aria-current="page"' : '') + '>公共数据 · 27</a><a href="' + route(b,'interfaces') + '"' + (!isData ? ' aria-current="page"' : '') + '>公共接口 · 58</a><a href="#report/' + b.id + '/' + (isData ? 'data-delivery' : 'interface-summary') + '">' + (isData ? '返回数据交付页' : '返回五组接口总览') + '</a><a href="downloads/foundation-research-20261204.pdf" target="_blank" rel="noopener noreferrer">原报告 PDF · 范围见说明</a></nav>' +
      '<div class="catalog-filter-bar"><label><span>搜索编号、名称或说明</span><input type="search" data-catalog-search value="' + h(f.query) + '" placeholder="' + (isData ? '例如 D17、半边、CAD 关联' : '例如 L2-05、project_on_face、取消') + '" autocomplete="off"></label>' +
      '<label><span>模块分组</span><select data-catalog-group><option value="all">全部模块</option>' + groups.map(function (g) { return '<option value="' + g[0] + '"' + (f.group===g[0] ? ' selected' : '') + '>' + g[1] + '</option>'; }).join('') + '</select></label>' +
      '<label><span>优先级</span><select data-catalog-priority>' + [['all','全部优先级'],['A','A 主线优先'],['B','B 近期协作'],['C','C 后续扩展']].map(function (g) { return '<option value="' + g[0] + '"' + (f.priority===g[0] ? ' selected' : '') + '>' + g[1] + '</option>'; }).join('') + '</select></label></div>' +
      '<div class="catalog-result-bar"><span id="catalog-count" aria-live="polite">显示 ' + filtered(b,type).length + ' / ' + items(b,type).length + ' 项</span><div><button class="button button-quiet" data-catalog-action="open">展开当前结果</button><button class="button button-quiet" data-catalog-action="close">收起当前结果</button><button class="button button-quiet" data-catalog-action="clear">清空筛选</button></div></div>' +
      '<div id="catalog-records">' + records(b,type) + '</div>' + (isData ? '' : options(b)) + '</div>';
  }
  function appendix(b) {
    return '<div class="page-intro"><span class="eyebrow">本轮已列条目的详细定义 · v0.1 草案</span><h1>本轮草案清单与讲解材料</h1><p>主讲先按五组说明公共能力；这里的逐字段、逐函数定义用于具体开发对接。可搜索、筛选和展开。</p><p class="foundation-catalog-scope">' + h(b.scopeNote) + ' 原报告 PDF 保留为此前资料快照，范围解释请结合本期网页和最新讲解稿。 <a href="#report/' + b.id + '/l3-scope">查看 L3 职责与本轮覆盖</a></p><a class="text-link" href="#report/' + b.id + '/interface-summary">先看五组公共接口总览</a></div>' +
      '<div class="foundation-catalog-entry-grid"><a href="' + route(b,'data') + '"><strong>27 组公共数据</strong><span>字段、类型、含义、规则与使用者</span></a><a href="' + route(b,'interfaces') + '"><strong>58 个公共接口</strong><span>输入输出、实现、生命周期与验收例</span></a></div>' +
      '<section class="brief-appendix-block"><h2>新版报告与清单下载</h2><div class="brief-downloads">' + b.downloads.map(function (d) { return '<a class="button" href="' + h(d.url) + '" download>' + h(d.label) + '</a>'; }).join('') + '</div></section>' +
      '<section class="brief-appendix-block"><h2>这次明确回答的四件事</h2><div class="foundation-appendix-grid">' + b.review.map(function (r) { return '<article><h3>' + h(r[0]) + '</h3><p>' + h(r[1]) + '</p></article>'; }).join('') + '</div></section>' +
      '<section class="brief-appendix-block"><h2>初学者常用概念</h2><div class="foundation-appendix-grid">' + b.glossaryV2.map(function (r) { return '<article><h3>' + h(r[0]) + '</h3><p>' + h(r[1]) + '</p></article>'; }).join('') + '</div></section>' +
      '<section class="brief-appendix-block"><h2>版本与证据范围</h2><p>' + h(b.evidenceScope) + '</p><div class="foundation-version-grid">' + b.versions.map(function (v) { return '<div><strong>' + h(v[0]) + '</strong><span>' + h(v[1]) + '</span>' + code(v[2]) + '</div>'; }).join('') + '</div></section>' +
      '<section class="brief-appendix-block"><h2>需要共同确定</h2><ul class="foundation-questions">' + b.openQuestions.map(function (p) { return '<li>' + h(p) + '</li>'; }).join('') + '</ul></section>' +
      '<details class="foundation-history"><summary>历史汇报与旧版 PPT</summary><p>旧版 8 页 PPT 的组织和清单摘要早于本次更新，作为历史材料查阅。</p><div class="brief-downloads"><a class="button" href="#report/2026-12-01/overview">12.01 架构参照</a><a class="button" href="#report/2026-11-28/overview">11.28 首次调研</a><a class="button" href="downloads/foundation-briefing-20261204.pptx" download>旧版 PPT · 8 页</a><a class="button" href="downloads/foundation-briefing-20261204.pdf" download>旧版 PPT 的 PDF</a></div></details>';
  }
  function refresh() {
    var root=document.querySelector('[data-catalog-type]');
    if (!root) return;
    var b=window.MeshBriefing.data,type=root.dataset.catalogType;
    document.getElementById('catalog-records').innerHTML=records(b,type);
    document.getElementById('catalog-count').textContent='显示 '+filtered(b,type).length+' / '+items(b,type).length+' 项';
  }
  document.addEventListener('input',function (event) {
    if (!event.target.matches('[data-catalog-search]')) return;
    var type=event.target.closest('[data-catalog-type]').dataset.catalogType;
    state[type].query=event.target.value;refresh();
  });
  document.addEventListener('change',function (event) {
    if (!event.target.matches('[data-catalog-group],[data-catalog-priority]')) return;
    var type=event.target.closest('[data-catalog-type]').dataset.catalogType;
    state[type][event.target.hasAttribute('data-catalog-group') ? 'group' : 'priority']=event.target.value;refresh();
  });
  document.addEventListener('toggle',function (event) {
    if (!event.target.matches('[data-catalog-id]')) return;
    var root=event.target.closest('[data-catalog-type]');
    if (!root || !event.target.isConnected) return;
    var opened=state[root.dataset.catalogType].open;
    if (event.target.open) opened.add(event.target.dataset.catalogId); else opened.delete(event.target.dataset.catalogId);
  },true);
  document.addEventListener('click',function (event) {
    var button=event.target.closest('[data-catalog-action]');
    if (!button) return;
    var root=button.closest('[data-catalog-type]'),type=root.dataset.catalogType,action=button.dataset.catalogAction;
    if (action==='clear') {
      state[type].query='';state[type].group='all';state[type].priority='all';
      root.querySelector('[data-catalog-search]').value='';root.querySelector('[data-catalog-group]').value='all';root.querySelector('[data-catalog-priority]').value='all';refresh();
    } else {
      root.querySelectorAll('[data-catalog-id]').forEach(function (d) {
        d.open=action==='open';
        if (d.open) state[type].open.add(d.dataset.catalogId); else state[type].open.delete(d.dataset.catalogId);
      });
    }
  });
  window.FoundationResearch={isCurrent:isCurrent,page:page,catalog:catalog,appendix:appendix};
}());
