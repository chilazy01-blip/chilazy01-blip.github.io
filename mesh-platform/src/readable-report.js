'use strict';
(function () {
  function h(v) { return String(v == null ? '' : v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;'); }
  function route(b,id) { return '#report/'+b.id+'/'+id; }
  function cat(b,type,id) { return '#catalog/'+b.id+'/'+type+(id?'/'+id:''); }
  function sectionRoute(b,id,section) { return route(b,id)+'?section='+section; }
  function paragraphs(items) { return items.map(function(p){return '<p>'+h(p)+'</p>';}).join(''); }
  function flow(nodes) {
    return '<ol class="read-flow">'+nodes.map(function(n,i){return '<li><div class="read-flow-node"><span class="read-node-number" aria-hidden="true">'+(i+1)+'</span><div><h3>'+h(n.title)+'</h3><p>'+h(n.body)+'</p></div></div><p class="read-transfer"><span aria-hidden="true">↓</span><span>'+h(n.transfer)+'</span></p></li>';}).join('')+'</ol>';
  }
  function overviewFlow(b) {
    return '<div class="read-overview-flow">'+[
      {heading:'前两步先把文件变成后续算法能够使用的数据。',nodes:b.stages.slice(0,2)},
      {heading:'模型和共享网格准备好以后，算法才能继续读、查和改。',nodes:b.stages.slice(2)}
    ].map(function(group){return '<h3 class="read-phase">'+h(group.heading)+'</h3><ol class="read-flow read-stage-flow">'+group.nodes.map(function(n){var i=b.stages.indexOf(n);return '<li><div class="read-flow-node"><span class="read-node-number" aria-hidden="true">'+(i+1)+'</span><div><p class="read-responsibility">本步由 '+h(n.layer)+' 提供支持</p><h3><a href="'+route(b,n.page)+'">'+h(n.name)+'</a></h3><p>'+h(n.explain)+'</p>'+stageApis(b,n)+'<a class="read-expand" href="'+sectionRoute(b,n.page,'public-interfaces')+'">直接查看本步骤的公共接口、输入和输出</a></div></div><p class="read-transfer"><span aria-hidden="true">↓</span><span>'+h(n.handoff)+'</span></p></li>';}).join('')+'</ol>';}).join('')+'<aside class="read-alongside"><h3>L1 在上述各步中提供运行条件。</h3><p>每项工作都需要明确实际可用的计算资源、临时内存、停止请求和最终状态。这些条件决定一次计算怎样开始、怎样结束，以及失败后哪些数据还能使用。</p><a href="'+sectionRoute(b,'runtime','public-interfaces')+'">查看运行过程中使用的 L1 公共接口</a></aside></div>';
  }
  function stageApis(b,stage) {
    return '<div class="read-stage-apis"><p><strong>本步骤会用到这些主要公共接口：</strong></p><ul>'+stage.apis.map(function(name){var a=b.catalog.interfaces.find(function(a){return a.name===name;});return '<li><p>'+h(a.reader.purpose)+'</p><a href="'+cat(b,'interfaces',a.id)+'"><code>'+h(name)+'</code></a></li>';}).join('')+'</ul></div>';
  }
  function localApis(b,s) {
    var names=[];s.sections.filter(function(block){return block.type==='calls';}).forEach(function(block){block.names.forEach(function(name){if(!names.includes(name))names.push(name);});});
    if(!names.length)return '';
    return '<nav class="read-local-apis" aria-label="本板块的公共接口"><h2>本板块的公共接口，共 '+names.length+' 项</h2><p>这里先列出本章使用的接口。点击下面的入口，可以直接查看它们在本页的输入和输出说明；按 L1–L4 查全部接口，请使用上方的分层入口。</p><ul>'+names.map(function(name){var a=b.catalog.interfaces.find(function(a){return a.name===name;});return '<li><a href="'+sectionRoute(b,s.id,'public-interfaces')+'" data-read-jump="public-interfaces"><span>'+h(a.reader.purpose)+'</span><code>'+h(name)+'</code></a></li>';}).join('')+'</ul><a class="read-api-jump" href="'+sectionRoute(b,s.id,'public-interfaces')+'" data-read-jump="public-interfaces">直接查看这 '+names.length+' 项公共接口的输入与输出</a></nav>';
  }
  function layerApiNav(b) {
    return '<nav class="read-layer-apis" aria-label="按层查看完整公共接口"><h2>按 L1–L4 直接查看完整公共接口</h2><div>'+[['L1','运行支持'],['L2','公共几何计算'],['L3','原几何访问与适配'],['L4','共享网格数据与修改']].map(function(g){var count=b.catalog.interfaces.filter(function(a){return a.group===g[0];}).length;return '<a href="'+sectionRoute(b,'interfaces','read-group-'+g[0])+'" data-read-jump="read-group-'+g[0]+'">'+h(g[0]+' '+g[1])+'：全部 '+count+' 项公共接口</a>';}).join('')+'</div></nav>';
  }
  function relationships(nodes) {
    return '<div class="read-relations">'+nodes.map(function(n,i){return '<section class="read-relation-node" style="--relation-depth:'+i+'"><h3>'+h(n.title)+'</h3><p>'+h(n.body)+'</p><p class="read-relation-use">'+h(n.transfer)+'</p></section>';}).join('')+'</div>';
  }
  function choices(nodes) {
    var root=nodes[0];
    return '<div class="read-choice-root"><h3>'+h(root.title)+'</h3><p>'+h(root.body)+'</p><p>'+h(root.transfer)+'</p></div><p class="read-choice-guide">从同一个起点出发，下面两种操作回答不同问题。算法按需要选择，不能把它们当成固定的先后顺序。</p><div class="read-choice-branches">'+nodes.slice(1).map(function(n){return '<section><h3>'+h(n.title)+'</h3><p>'+h(n.body)+'</p><p class="read-relation-use">'+h(n.transfer)+'</p></section>';}).join('')+'</div>';
  }
  function table(block) {
    return '<div class="read-table-wrap"><table class="read-table"><thead><tr>'+block.columns.map(function(c){return '<th scope="col">'+h(c)+'</th>';}).join('')+'</tr></thead><tbody>'+block.rows.map(function(r){return '<tr>'+r.map(function(v,i){return '<'+(i?'td':'th scope="row"')+' data-label="'+h(block.columns[i])+'">'+(v&&typeof v==='object'?'<a href="'+h(v.url)+'">'+h(v.text)+'</a>':h(v))+'</'+(i?'td':'th')+'>';}).join('')+'</tr>';}).join('')+'</tbody></table></div>';
  }
  function apiCard(b,a,inventory) {
    var r=a.reader;
    return '<section class="read-api"'+(inventory?' id="read-api-'+h(a.id)+'"':'')+'><h3>'+h(r.purpose)+'</h3><p class="read-api-name">平台公共接口草案：<a href="'+cat(b,'interfaces',a.id)+'"><code>'+h(a.name)+'</code></a></p><dl class="read-io"><div><dt>传入什么</dt><dd>'+h(r.input)+'</dd></div><div><dt>得到什么</dt><dd>'+h(r.output)+'</dd></div></dl><a class="read-expand" href="'+cat(b,'interfaces',a.id)+'">查看这项草案的字段、修改规则与失败约定 →</a></section>';
  }
  function apiInventory(b) {
    var groups=[['L1','计算怎样开始、获得资源并正确结束？'],['L2','算法怎样请求共同的几何判断和查找？'],['L3','算法怎样读入并查询原几何模型？'],['L4','算法怎样读取共同网格，并安全地登记修改？']];
    return '<nav class="read-inventory-index" aria-label="公共接口分组">'+groups.map(function(g){return '<a href="'+sectionRoute(b,'interfaces','read-group-'+g[0])+'" data-read-jump="read-group-'+g[0]+'">'+h(g[0]+'：'+g[1])+'</a>';}).join('')+'</nav>'+groups.map(function(g){var apis=b.catalog.interfaces.filter(function(a){return a.group===g[0];});return '<section class="read-api-group" id="read-group-'+g[0]+'"><h3>'+h(g[0]+'：'+g[1])+'</h3><p>这一组共 '+apis.length+' 项，以下逐项说明用途、输入和输出。英文名用于定位，均为平台设计草案。</p>'+apis.map(function(a){return apiCard(b,a,true);}).join('')+'</section>';}).join('');
  }
  function dataInventory(b) {
    return table({columns:['需要交付的数据','这份数据具体保存什么','下游拿到后怎样使用'],rows:b.catalog.data.map(function(d){return [{text:d.name,url:cat(b,'data',d.id)},d.reader.description,d.reader.usage];})})+'<p class="read-directory-link"><a href="'+cat(b,'data')+'">需要对接字段时，进入全部 '+b.catalog.data.length+' 组数据定义 →</a></p>';
  }
  function requirements(b,block) {
    return '<div class="read-requirements">'+block.rows.map(function(r){return '<section><h3>'+h(r.topic)+'</h3><p><strong>正文已经说明：</strong>'+h(r.answer)+'</p><p><strong>实际工作仍待完成：</strong>'+h(r.pending)+'</p><nav aria-label="对应正文">'+r.pages.map(function(id){var s=b.slides.find(function(s){return s.id===id;});return '<a href="'+route(b,id)+'">'+h(s.label)+'</a>';}).join('')+'</nav></section>';}).join('')+'</div>';
  }
  function plot(name) {
    if(name==='mesh') return '<svg class="read-plot" viewBox="0 0 900 440" role="img" aria-label="四个顶点形成两个三角形，连接分别为 0,1,2 和 0,2,3，共享编号 0 和 2。"><rect x="130" y="70" width="260" height="260" fill="#e7f1ed" stroke="#366958" stroke-width="3"/><path d="M130 330L390 70" stroke="#bd6b33" stroke-width="5"/><g fill="#173d32" font-size="26"><text x="93" y="364">0</text><text x="396" y="364">1</text><text x="396" y="57">2</text><text x="93" y="57">3</text><text x="278" y="270">F0</text><text x="188" y="165">F1</text><text x="475" y="125">F0 = [0, 1, 2]</text><text x="475" y="185">F1 = [0, 2, 3]</text><text x="475" y="255">两张面都引用顶点 0 和 2。</text><text x="130" y="410">对角线表示两张三角形共享的边。</text></g></svg>';
    return '<svg class="read-plot" viewBox="0 0 900 470" role="img" aria-label="孔心在 50,40，半径为10。支撑平面上的投影55,40落在孔内，有效最近点60,40位于孔边。图为俯视示意，不按比例。"><rect x="70" y="40" width="750" height="285" rx="6" fill="#e7f1ed" stroke="#366958" stroke-width="2"/><circle cx="390" cy="180" r="105" fill="#fff" stroke="#366958" stroke-width="3"/><circle cx="390" cy="180" r="4" fill="#173d32"/><circle cx="443" cy="180" r="9" fill="#b34837"/><circle cx="495" cy="180" r="9" fill="#117459"/><path d="M443 180V100H610M495 180L555 245H620" fill="none" stroke="#607e73" stroke-width="2"/><g fill="#173d32" font-size="25"><text x="94" y="85">真实可用的面</text><text x="348" y="222">孔洞</text><text x="613" y="104">(55, 40, 0)</text><text x="623" y="252">(60, 40, 0)</text><text x="70" y="382">红点落在孔内，不能作为有效面上的位置。</text><text x="70" y="427">绿点位于孔边；它才是这个例子的有效最近位置。</text></g></svg>';
  }
  function mobilePlot(name) {
    if(name==='mesh')return '<svg class="read-plot-mobile" viewBox="0 0 320 275" role="img" aria-label="两个三角形共享编号0和2，连接与下方表格一致。"><rect x="55" y="35" width="200" height="200" fill="#e7f1ed" stroke="#366958" stroke-width="2"/><path d="M55 235L255 35" stroke="#bd6b33" stroke-width="4"/><g fill="#173d32" font-size="23"><text x="27" y="261">0</text><text x="261" y="261">1</text><text x="261" y="28">2</text><text x="27" y="28">3</text><text x="186" y="196">F0</text><text x="92" y="104">F1</text></g></svg>';
    return '<svg class="read-plot-mobile" viewBox="0 0 320 235" role="img" aria-label="红点在孔内，绿点在孔边；详细坐标在下方图注中。"><rect x="8" y="15" width="304" height="205" rx="5" fill="#e7f1ed" stroke="#366958" stroke-width="2"/><circle cx="145" cy="120" r="65" fill="#fff" stroke="#366958" stroke-width="2"/><circle cx="177" cy="120" r="7" fill="#b34837"/><circle cx="210" cy="120" r="7" fill="#117459"/><g fill="#173d32" font-size="23"><text x="20" y="48">真实面</text><text x="104" y="149">孔洞</text><text x="216" y="112">Q</text></g></svg>';
  }
  function section(b,block) {
    var body='',type=block.type;
    if(type==='prose')body=paragraphs(block.paragraphs);
    if(type==='flow')body=flow(block.nodes);
    if(type==='relations')body=relationships(block.nodes);
    if(type==='choices')body=choices(block.nodes);
    if(type==='overview-flow')body=overviewFlow(b);
    if(type==='table')body=table(block);
    if(type==='calls')body='<div class="read-api-list">'+block.names.map(function(n){return apiCard(b,b.catalog.interfaces.find(function(a){return a.name===n;}));}).join('')+'</div>';
    if(type==='data-inventory')body=dataInventory(b);
    if(type==='api-inventory')body=apiInventory(b);
    if(type==='requirements')body=requirements(b,block);
    if(type==='plot')body='<figure class="read-figure">'+plot(block.plot)+mobilePlot(block.plot)+'<figcaption>'+h(block.description)+'</figcaption></figure>';
    return '<section class="read-section read-section-'+h(type)+'"'+(type==='calls'?' id="public-interfaces"':'')+'><h2>'+(type==='calls'?'本板块公共接口：':'')+h(block.title)+'</h2>'+(block.description&&type!=='plot'?'<p class="read-figure-guide">'+h(block.description)+'</p>':'')+body+'</section>';
  }
  function nativeSources(b,s) {
    if(!s.nativeNames.length)return '';
    return '<section class="read-section read-native"><h2>这些说明对应哪些库的真实入口？</h2><p>下列名称来自固定版本的资料与源码，不是平台公共接口的最终函数名。这里给出用途和定位入口，未把它们组合运行。</p><ul>'+s.nativeNames.map(function(name){var a=b.catalog.native.find(function(a){return a.name===name;});return '<li><p>'+h(a.purpose)+'。</p><p class="read-native-name">'+h(a.library)+' · <a href="'+cat(b,'native',a.id)+'"><code>'+h(name)+'</code></a></p></li>';}).join('')+'</ul></section>';
  }
  function nav(b,id) {
    var groups=[['沿具体工作理解接口',['overview','load','surface','read','query','intersections','edit','runtime']],['展开必要知识与交接规则',['parameters','halfedges','precision','attributes','volume','cancel']],['汇总清单与要求复核',['data','interfaces','coverage']]];
    return '<nav class="read-chapter-nav" aria-label="本次汇报目录"><label for="read-chapter-select">按问题选择章节</label><select id="read-chapter-select" data-read-chapter>'+groups.map(function(g){return '<optgroup label="'+h(g[0])+'">'+g[1].map(function(key){var s=b.slides.find(function(s){return s.id===key;});return '<option value="'+route(b,key)+'"'+(key===id?' selected':'')+'>'+h(s.title)+'</option>';}).join('')+'</optgroup>';}).join('')+'</select><details><summary>展开全部问题目录</summary>'+groups.map(function(g){return '<section><h2>'+h(g[0])+'</h2><ol>'+g[1].map(function(key){var s=b.slides.find(function(s){return s.id===key;});return '<li><a href="'+route(b,key)+'"'+(key===id?' aria-current="page"':'')+'>'+h(s.title)+'</a></li>';}).join('')+'</ol></section>';}).join('')+'</details></nav>'+layerApiNav(b);
  }
  function page(b,s) {
    var body=s.id==='overview'?'<div class="read-intro"><p>'+h(s.intro[0])+'</p></div>':'<div class="read-context"><h2>这一章接着前面哪件事？</h2><p>'+h(s.context)+'</p></div><div class="read-intro">'+paragraphs(s.intro)+'</div>';
    body=localApis(b,s)+body;
    body+=s.sections.map(function(block){return section(b,block);}).join('')+nativeSources(b,s);
    if(s.id==='overview')body+='<aside class="read-reading-note"><h2>这份汇报怎样读，当前做到哪一步？</h2><p>'+h(s.context)+'</p><p>'+h(s.intro[1])+'</p><p>先沿五个步骤理解同一个零件，再进入需要展开的章节。曲线参数、半边、属性继承和体网格都有独立解释。数据与接口清单适合按需查阅，无需在口头汇报中逐项念完。</p><p>层号只是定位：L1 提供运行条件；L2 提供共同计算；L3 查询和适配原几何；L4 保存并维护共享网格。它们共同支持流程，并不是必须依次经过的四道工序。</p></aside>';
    body+='<nav class="read-chapter-links" aria-label="相关材料"><a href="'+route(b,'overview')+'">回到五步总流程</a><a href="'+route(b,'data')+'">查完整已列数据清单</a><a href="'+route(b,'interfaces')+'">查完整公共接口草案</a><a href="'+cat(b,'native')+'">查库的真实接口与源码</a></nav><details class="read-speaking-notes"><summary>口头讲述提示</summary>'+paragraphs(s.notes)+'</details>';
    return body;
  }
  function appendix(b) {
    return '<section class="read-appendix"><div class="page-intro"><span class="eyebrow">2026.12.08 · 本期材料</span><h1>按问题查阅正文、接口与来源</h1><p>'+h(b.evidenceScope)+'</p></div><h2>本期正文与清单</h2><p>正文使用完整说明和具体数据串起一项工作。公共接口属于平台草案，原生目录记录库本身的真实入口；两者分别查阅。</p><div class="read-download-links"><a href="'+route(b,'overview')+'">从五步总流程开始阅读</a><a href="'+route(b,'data')+'">阅读 30 组数据的含义与用途</a><a href="'+route(b,'interfaces')+'">阅读 56 项公共接口的用途与输入输出</a><a href="'+cat(b,'native')+'">核对 98 个已选原生入口</a><a href="'+route(b,'coverage')+'">查看会议与汇报要求的逐项复核</a></div><h2>下载材料</h2><p>完整正文与讲解稿已与本轮网页同步。四份分层报告及其 PDF 是 12 月 6 日的调研快照；本轮流程、解释和范围以当前网页与本期讲解稿为准。</p><div class="read-download-links">'+b.downloads.map(function(d){return '<a href="'+h(d.url)+'" download>'+h(d.label)+'</a>';}).join('')+'</div><h2>历史汇报</h2><p>各期材料保留当时的结论与边界。</p><div class="read-download-links"><a href="#report/2026-12-04/overview">12.04 数据组织调研</a><a href="#report/2026-12-01/overview">12.01 架构参照</a><a href="#report/2026-11-28/overview">11.28 首次调研</a></div></section>';
  }
  document.addEventListener('change',function(e){if(e.target.matches('[data-read-chapter]'))location.hash=e.target.value;});
  document.addEventListener('click',function(e){var a=e.target.closest('[data-read-jump]');if(!a||a.hash!==location.hash)return;var el=document.getElementById('main-view').querySelector('#'+a.dataset.readJump);if(el){e.preventDefault();el.scrollIntoView({block:'start',behavior:'instant'});}});
  window.ReadableReport={page:page,nav:nav,appendix:appendix};
}());
