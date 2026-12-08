'use strict';
(function () {
  function h(v) { return String(v == null ? '' : v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;'); }
  function path(b,page) { return '#report/'+b.id+'/'+page; }
  function cat(b,type,id,step) { return '#catalog/'+b.id+'/'+type+(id?'/'+id:'')+(step?'?step='+encodeURIComponent(step):''); }
  var figureId=0;
  function svg(title,content,height) { var id='case-arrow-'+(++figureId);content=content.replace(/<path d="([^"]+)"\/>/g,'<path d="$1" marker-end="url(#'+id+')"/>');return '<svg viewBox="0 0 600 '+(height||340)+'" role="img" aria-label="'+h(title)+'"><title>'+h(title)+'</title><defs><marker id="'+id+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#65899c"/></marker></defs>'+content+'</svg>'; }
  function text(x,y,t,size,anchor) { return '<text x="'+x+'" y="'+y+'" font-size="'+(size||25)+'"'+(anchor?' text-anchor="'+anchor+'"':'')+'>'+h(t)+'</text>'; }
  function rect(x,y,w,hh,label,cls) { return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+hh+'" rx="9" class="'+(cls||'')+'"/>'+text(x+w/2,y+hh/2+9,label,25,'middle'); }
  function visual(name) {
    if(name==='cad') return svg('CAD 对象：模型含面；面关联支撑曲面和边界环；环按顺序使用边；边关联曲线',
      rect(15,4,190,46,'模型 BRep')+'<path d="M205 27H237"/>'+rect(240,4,230,46,'一张真实的面')+'<path d="M315 50V67H140V82"/><path d="M405 50V67H460V82"/>'+rect(20,86,240,48,'支撑曲面')+rect(340,86,240,48,'有序边界环')+'<path d="M460 134V163"/>'+rect(340,167,240,48,'边及对应曲线')+text(20,181,'UV：曲面上的',24)+text(20,214,'二维地址。',24),230);
    if(name==='conversion') return svg('每张 CAD 面的离散节点与三角形转换为共享坐标、连接与来源关联',
      rect(25,4,550,44,'CAD 每张面的三角化')+'<path d="M300 48V70"/>'+rect(25,76,550,44,'应用位置变换，解释面方向')+'<path d="M300 120V142"/>'+rect(25,148,550,44,'转换为公共编号，保留来源')+text(25,233,'交出：坐标、连接、CAD 关联。',26),248);
    if(name==='mesh') return svg('四个顶点组成共享 0—2 边的两个三角形，面连接 F0 为 0,1,2，F1 为 0,2,3',
      '<path d="M65 230H290V45H65Z" class="mesh-face"/><path d="M65 230L290 45" class="shared-edge"/>'+text(38,266,'0')+text(290,266,'1')+text(290,32,'2')+text(38,32,'3')+text(203,182,'F0',28)+text(102,111,'F1',28)+text(365,90,'F0 = [0,1,2]',26)+text(365,144,'F1 = [0,2,3]',26)+text(365,210,'共享边 0—2',26)+text(35,310,'移动顶点 0，两张面的形状都会变化。',26),330);
    if(name==='hole') return svg('带孔面上的查询：红点落在孔内，绿色点位于真实面边界',
      '<rect x="30" y="10" width="540" height="155" rx="10" class="mesh-face"/><circle cx="300" cy="88" r="52" class="hole"/><circle cx="329" cy="88" r="8" class="bad-point"/><circle cx="352" cy="88" r="8" class="good-point"/>'+text(50,44,'真实可用的面',26)+text(282,75,'孔',28)+text(30,215,'红点在孔里；绿色点在有效边界上。',26),235);
    if(name==='intersection') return svg('候选筛选与真实求交为两个不同步骤',
      rect(18,18,564,64,'待修改三角形 + 来源数据版本')+'<path d="M300 82V111"/>'+rect(18,116,564,64,'包围盒查询：得到候选面编号')+'<path d="M300 180V209"/>'+rect(18,214,564,64,'真实求交：计算交集的具体类型')+text(28,330,'空 / 点 / 线段 / 重合区域',27),350);
    if(name==='edit') return svg('原版本经过独立候选修改、结构检查和质量验收后登记为新版本',
      rect(18,14,260,62,'原版本 V0，只读')+rect(322,14,260,62,'独立候选 C0')+'<path d="M278 45H319M452 76V105"/>'+rect(322,110,260,62,'写入明确的修改')+'<path d="M452 172V201"/>'+rect(18,206,564,62,'冻结候选，检查结构，再取得 L6 验收')+'<path d="M300 268V296"/>'+rect(18,302,564,62,'L4 按有效验收凭据登记新版本 V1'),385);
    return '';
  }
  function baseline(b,s,large) {
    var out='<nav class="case-baseline'+(large?' case-baseline-large':'')+'" aria-label="本次工作流程">';
    out+='<ol>'+b.stages.map(function(st,i){var active=s.active==='all'||s.active===st.id;return '<li class="'+(active?'case-current':'')+'"><a href="'+path(b,st.page)+'"'+(s.id===st.page?' aria-current="step"':'')+'><span class="case-stage-name">'+(i+1)+' '+h(st.name)+'</span>'+(large?'<span class="case-stage-layer">'+h(st.layer)+' · 公共接口草案</span><span class="case-stage-apis">'+st.apis.map(function(a){return '<code>'+h(a).replace(/_/g,'_<wbr>')+'</code>';}).join('')+'</span>':'')+'</a>'+(large?'<p class="case-edge-data"><strong>'+h(st.output)+'</strong><span>'+h(st.data)+'</span></p>':'')+'</li>';}).join('')+'</ol>';
    return out+'<a class="case-runtime'+(s.active==='runtime'?' case-runtime-active':'')+'" href="'+path(b,'runtime')+'"><strong>L1 全程支撑</strong><span>执行额度 · 临时内存 · 随机流 · 进度与取消 · 诊断与清理</span></a></nav>';
  }
  function links(b,s) {
    var names=s.apiNames||[],step=s.active!=='all'?s.active:null;
    var apis=names.map(function(n){return b.catalog.interfaces.find(function(a){return a.name===n;});}).filter(Boolean);
    return '<div class="case-reference-links"><a href="'+path(b,'overview')+'">回到总流程</a>'+ (apis.length?'<a href="'+cat(b,'interfaces',apis[0].id,step)+'">本步公共接口：输入与输出</a>':'')+(s.dataIds&&s.dataIds.length?'<a href="'+cat(b,'data',s.dataIds[0],step)+'">对应数据：字段与使用规则</a>':'')+'<a href="'+cat(b,'native')+'">查库的真实入口</a></div>';
  }
  function native(b,s) {
    var names=(s.nativeNames||[]).slice(0,3);
    if(!names.length)return '';
    return '<div class="case-native-caption"><strong>库已有的真实入口</strong>'+names.map(function(name){var a=b.catalog.native.find(function(a){return a.name===name;});return a?'<a href="'+cat(b,'native',a.id)+'"><code>'+h(name)+'</code></a>':'';}).join('')+'</div>';
  }
  function facts(s) { return '<div class="case-facts">'+(s.facts||[]).map(function(f){return '<section><h2>'+h(f[0])+'</h2><p>'+h(f[1])+'</p></section>';}).join('')+'</div>'; }
  function table(s,headers,cls) {return '<div class="case-table-wrap"><table class="case-table '+(cls||'')+'"><thead><tr>'+headers.map(function(x){return '<th scope="col">'+h(x)+'</th>';}).join('')+'</tr></thead><tbody>'+s.rows.map(function(r){return '<tr>'+r.map(function(c,i){return '<'+(i?'td':'th scope="row"')+'>'+h(c)+'</'+(i?'td':'th')+'>';}).join('')+'</tr>';}).join('')+'</tbody></table></div>';}
  function page(b,s) {
    var body=baseline(b,s,s.kind==='overview');
    if(s.kind==='overview')body='<p class="case-intro">'+h(s.intro)+'</p>'+body+'<div class="case-reading-key"><p><strong>沿流程看什么：</strong>每一步需要什么输入、调用什么接口、交出什么数据。</p><p><strong>本期进展：</strong>已核对原生入口，补充公共接口与交接规则；组合过程仍待运行验证。</p></div>';
    if(s.kind==='contract') {
      body+='<div class="case-contract-layout"><div class="case-visual">'+visual(s.visual)+facts(s)+'</div><dl class="case-contract">'+[['输入','input'],['调用与处理','operation'],['输出数据','output'],['下游怎样使用','consumer']].map(function(k){return '<div><dt>'+k[0]+'</dt><dd>'+(k[1]==='operation'?'<span class="case-operation-apis">'+s.apiNames.slice(0,2).map(function(n){var a=b.catalog.interfaces.find(function(a){return a.name===n;});return '<a href="'+cat(b,'interfaces',a.id,s.active)+'"><code>'+h(n)+'</code></a>';}).join('')+'</span>':'')+h(s.contract[k[1]])+'</dd></div>';}).join('')+'</dl></div>'+native(b,s);
    }
    if(s.kind==='mesh') body+='<div class="case-mesh-layout"><div class="case-visual">'+visual(s.visual)+'<p>Geogram：坐标、面连接、面角点和属性分组保存在同一 Mesh。CGAL Surface_mesh 提供半边遍历作为对照。</p></div>'+table(s,['想做什么','Geogram 入口简写','得到什么'],'case-native-table')+'</div>'+native(b,s);
    if(s.kind==='intersections')body+='<div class="case-query-layout"><div class="case-visual">'+visual(s.visual)+'</div>'+table(s,['步骤','输入','输出与规则'])+'</div><p class="case-important">方向、共面等判断可复用精确谓词。正常的共边或共点由算法结合连接关系解释，不把任何接触都自动判成冲突。</p>';
    if(s.kind==='edit')body+='<div class="case-edit-layout"><div class="case-visual">'+visual(s.visual)+'</div>'+facts(s)+'</div>'+native(b,s);
    if(s.kind==='runtime')body+='<div class="case-runtime-grid">'+facts(s)+'</div><div class="case-call-strip">'+['acquire_execution_resources','parallel_for_blocks','create_scratch','get_random_stream'].map(function(n){var a=b.catalog.interfaces.find(function(a){return a.name===n;});return '<a href="'+cat(b,'interfaces',a.id)+'"><strong>'+h(a.purpose)+'</strong><code>'+h(n)+'</code></a>';}).join('')+'</div>'+native(b,s);
    if(s.kind==='delivery')body+=table(s,['交给下游的数据','至少包含什么','拿到后怎样使用']);
    if(s.kind==='api-summary')body+=table(s,['接口分组','具体可以调用什么','带给调用方什么'])+'<div class="case-group-links">'+['L1','L2','L3','L4'].map(function(g){var a=b.catalog.interfaces.find(function(a){return a.group===g;});return '<a href="'+cat(b,'interfaces',a.id)+'">查看 '+g+' 完整草案条目</a>';}).join('')+'</div>';
    if(s.kind==='coverage')body+=table(s,['内容','具体是什么','当前状态'])+'<p class="case-important">验证时逐步记录：输入、实际原生调用、输出、失败状态、对象释放。完整四面体闭环由生成方向继续衔接。</p>';
    body+=links(b,s)+'<details class="case-notes"><summary>本页怎样讲：开场、解释与过渡</summary>'+s.notes.map(function(n){return '<p>'+h(n)+'</p>';}).join('')+'</details>';
    return body;
  }
  function card(b,type,a) {
    var title=type==='interfaces' && a.reader?a.reader.purpose:type==='data'?a.name:a.purpose;
    var sub=type==='data' && a.reader?a.reader.description:type==='data'?a.meaning:a.name;
    var out='<details class="case-catalog-card" id="catalog-'+h(a.id)+'"><summary><span class="case-record-id">'+h(a.id)+'</span><span><strong>'+h(title)+'</strong><small>'+h(sub)+'</small></span><span>'+h(a.layer||a.group)+'</span></summary><div class="case-record-body">';
    if(a.reader)out+='<section class="case-reader-explanation"><h2>先理解这项内容怎样使用</h2>'+(type==='data'?'<p>'+h(a.reader.description)+'</p><p>'+h(a.reader.usage)+'</p>':'<p>'+h(a.reader.purpose)+'</p><p><strong>传入什么：</strong>'+h(a.reader.input)+'</p><p><strong>得到什么：</strong>'+h(a.reader.output)+'</p>')+'</section>';
    if(type==='data')out+='<p>'+h(a.status)+'</p><table class="case-table"><thead><tr><th>字段</th><th>类型</th><th>具体含义</th></tr></thead><tbody>'+a.fields.map(function(f){return '<tr><th>'+h(f.name)+'</th><td>'+h(f.type)+'</td><td>'+h(f.meaning)+'</td></tr>';}).join('')+'</tbody></table><ul>'+a.rules.map(function(r){return '<li>'+h(r)+'</li>';}).join('')+'</ul><p><strong>产生者：</strong>'+h(a.producers)+'</p><p><strong>使用者：</strong>'+h(a.consumers)+'</p>';
    if(type==='interfaces')out+='<p class="case-record-status">'+h(a.status)+'</p><pre>'+h(a.signature)+'</pre><dl>'+[['输入',a.inputs],['输出',a.outputs],['调用者',a.callers],['库与平台怎样配合',a.backend],['修改与释放',a.effects],['失败怎么说明',a.failures],['用什么验证',a.acceptance]].map(function(r){return '<div><dt>'+r[0]+'</dt><dd>'+h(r[1])+'</dd></div>';}).join('')+'</dl><div class="case-reference-links">'+a.data_ids.map(function(id){var d=b.catalog.data.find(function(d){return d.id===id;});return '<a href="'+cat(b,'data',id)+'">'+h(d.name)+'</a>';}).join('')+'</div>';
    if(type==='native')out+='<p>固定版本原生入口 · 资料与源码调研，尚未集成运行</p><pre>'+h(a.name)+'</pre><dl>'+[['传入什么',a.input],['得到什么',a.output],['需要注意',a.note]].map(function(r){return '<div><dt>'+r[0]+'</dt><dd>'+h(r[1])+'</dd></div>';}).join('')+'</dl><a href="'+h(a.source_url)+'" target="_blank" rel="noopener noreferrer">查看固定提交源码 · '+h(a.library)+'</a>';
    return out+'<a class="case-card-back" href="'+path(b,'overview')+'">回到工作流程</a></div></details>';
  }
  var filters={};
  function list(b,type) {
    var f=filters[b.id+'/'+type]||{q:'',layer:'all',step:'all'};
    return b.catalog[type].filter(function(a){return (f.step==='all'||a.flow_steps.includes(f.step))&&(f.layer==='all'||String(a.group||a.layer).includes(f.layer))&&(!f.q||JSON.stringify(a).toLowerCase().includes(f.q.toLowerCase()));});
  }
  function records(b,type) {var rows=list(b,type);return rows.length?rows.map(function(a){return card(b,type,a);}).join(''):'<p class="case-empty">没有匹配结果，请调整关键词或分组。</p>';}
  function catalog(b,type,focus,step,layer) {
    var key=b.id+'/'+type, f=filters[key]||(filters[key]={q:'',layer:'all',step:'all'});if(focus){f.q='';f.layer='all';f.step='all';}if(step&&b.stages.concat([{id:'runtime'}]).some(function(s){return s.id===step;}))f.step=step;
    if (['L1','L2','L3','L4'].includes(layer)) {f.q='';f.step='all';f.layer=layer;}
    var title={data:'公共数据：保存什么，怎样交接',interfaces:'公共接口：输入、输出与使用规则',native:'原生接口：按中文用途查库的真实入口'}[type];
    return '<section class="case-catalog" data-case-catalog="'+type+'"><div class="page-intro"><span class="eyebrow">'+h(b.date)+' · 与具体工作流程对应</span><h1>'+title+'</h1><p>'+h(b.scopeNote)+'</p></div><nav class="case-catalog-tabs">'+[['data','公共数据'],['interfaces','公共接口草案'],['native','库的原生入口']].map(function(t){return '<a href="'+cat(b,t[0],null,f.step==='all'?null:f.step)+'"'+(type===t[0]?' aria-current="page"':'')+'>'+t[1]+' · '+b.catalog[t[0]].length+'</a>';}).join('')+'<a href="'+path(b,f.step==='all'?'overview':f.step)+'">返回对应流程页</a></nav><div class="case-filters"><label>按中文用途、名称或编号搜索<input type="search" data-case-search value="'+h(f.q)+'" placeholder="例如：临时内存、最近点、标签"></label><label>按层查看<select data-case-layer>'+[['all','全部'],['L1','L1 运行'],['L2','L2 计算'],['L3','L3 几何'],['L4','L4 网格']].map(function(g){return '<option value="'+g[0]+'"'+(f.layer===g[0]?' selected':'')+'>'+g[1]+'</option>';}).join('')+'</select></label><label>按工作步骤查看<select data-case-step>'+[['all','全部步骤']].concat(b.stages.map(function(s){return [s.id,s.label||s.name];}),[['runtime','L1 全程支撑']]).map(function(g){return '<option value="'+g[0]+'"'+(f.step===g[0]?' selected':'')+'>'+g[1]+'</option>';}).join('')+'</select></label></div><p class="case-result-count" aria-live="polite">显示 '+list(b,type).length+' / '+b.catalog[type].length+' 项</p><div class="case-catalog-records">'+records(b,type)+'</div></section>';
  }
  function appendix(b) {
    return '<div class="page-intro"><span class="eyebrow">本期备查与下载</span><h1>沿流程查数据、接口和源码</h1><p>'+h(b.evidenceScope)+'</p></div><div class="case-download-categories">'+[['data','公共数据','字段、来源、使用者与有效期'],['interfaces','公共接口草案','输入、输出、修改、释放和失败规则'],['native','库的真实入口','中文用途、调用语义与固定源码']].map(function(t){return '<a href="'+cat(b,t[0])+'"><strong>'+t[1]+'</strong><span>'+t[2]+'</span></a>';}).join('')+'</div><section class="case-downloads"><h2>报告与讲解材料</h2><p>四份分层报告为 12 月 6 日的完整调研资料快照；本期主讲与接口范围以当前流程页为准。</p><div>'+b.downloads.map(function(d){return '<a href="'+h(d.url)+'" download>'+h(d.label)+'</a>';}).join('')+'</div></section><section class="case-downloads"><h2>阅读顺序</h2><p>先看总流程，再点击某一步。每页默认显示输入、处理、输出及使用者；英文名称可以在对应目录继续查。逐页讲解备注包含开场句、图示解释和过渡。</p><a href="'+path(b,'overview')+'">进入本期工作流程</a></section><section class="case-downloads"><h2>历史汇报</h2><p>早期材料按原日期保留。</p><a href="#report/2026-12-04/overview">12.04 数据组织调研</a><a href="#report/2026-12-01/overview">12.01 架构参照</a></section>';
  }
  document.addEventListener('input',function(event){if(!event.target.matches('[data-case-search]'))return;refresh(event.target,'q',event.target.value);});
  document.addEventListener('change',function(event){if(event.target.matches('[data-case-layer]'))refresh(event.target,'layer',event.target.value);if(event.target.matches('[data-case-step]'))refresh(event.target,'step',event.target.value);});
  function refresh(el,field,value){var root=el.closest('[data-case-catalog]'),type=root.dataset.caseCatalog,b=window.MeshBriefing.data;filters[b.id+'/'+type][field]=value;root.querySelector('.case-catalog-records').innerHTML=records(b,type);root.querySelector('.case-result-count').textContent='显示 '+list(b,type).length+' / '+b.catalog[type].length+' 项';root.querySelector('.case-catalog-tabs>a:last-child').href=path(b,filters[b.id+'/'+type].step==='all'?'overview':filters[b.id+'/'+type].step);}
  window.WorkflowReport={page:page,catalog:catalog,appendix:appendix};
}());
