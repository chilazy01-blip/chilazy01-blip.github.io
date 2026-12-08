'use strict';
(function () {
  var positions=Object.create(null),pointPositions=Object.create(null),presentationPositions=Object.create(null),pointPresentation=Object.create(null);
  function h(v){return String(v==null?'':v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');}
  function route(b,id){return '#report/'+b.id+'/'+id;}
  function locate(b,rowId,pointId){
    for(var s of b.slides){var r=s.deliveries.find(function(r){return r.id===rowId;});if(r){var p=r.points.find(function(p){return p.id===pointId;});return {slide:s,row:r,point:p};}}
    return null;
  }
  function pointKey(row,p){return row.id+'/'+p.id;}
  function detailURL(b,row,p){return '#catalog/'+b.id+'/interfaces?delivery='+row.id+'&point='+p.id;}
  function returnURL(b,found){return route(b,found.slide.id)+'?row='+found.row.id+'&point='+found.point.id;}
  function nav(b,id){
    return '<nav class="layer-nav" aria-label="选择基础层板块">'+b.slides.map(function(s){return '<a href="'+route(b,s.id)+'"'+(id===s.id?' aria-current="page"':'')+'><strong>'+h(s.label)+'</strong><span>'+h({l1:'运行基础',l2:'公共几何计算',l3:'几何适配',l4:'共享网格'}[s.id])+'</span></a>';}).join('')+'</nav>';
  }
  function diagram(f){
    return '<section class="layer-figure-section"><h2>'+h(f.title)+'</h2><p class="layer-figure-guide">'+h(f.guide)+'</p><figure class="layer-figure"><div class="layer-figure-scroll" data-layer-diagram tabindex="0" role="region" aria-label="'+h(f.title)+'，可横向查看完整图"><img class="layer-diagram" src="'+h(f.asset)+'" alt="'+h(f.title)+'" width="'+f.width+'" height="'+f.height+'"></div><figcaption><span>'+(f.reused?'沿用分层调研报告原图。':'依据已有调研补充本层能力组织图。')+'</span><a href="'+h(f.asset)+'" target="_blank" rel="noopener">打开原图查看</a></figcaption></figure><p class="layer-pan-hint">图中文字保持原字号，可左右移动查看完整图，也可打开原图放大。</p><div class="layer-figure-reading">'+f.reading.map(function(p){return '<p>'+h(p)+'</p>';}).join('')+'</div></section>';
  }
  function deliveryTable(b,s){
    return '<section class="layer-deliveries" id="layer-deliveries"><h2>我们需要交付什么</h2><p class="layer-table-guide">先看每项数据或服务需要说清楚什么，再看它给下游带来的用途。第二列的说明可以点击，查看对应公共接口；查看后可返回刚才的位置。</p><div class="layer-table-wrap"><table class="layer-delivery-table"><colgroup><col class="layer-col-name"><col class="layer-col-description"><col class="layer-col-value"></colgroup><thead><tr><th scope="col">数据或服务</th><th scope="col">要说清楚的内容</th><th scope="col">对下游的价值</th></tr></thead><tbody>'+s.deliveries.map(function(r){return '<tr id="'+h(r.id)+'"><th scope="row">'+h(r.name)+'</th><td data-label="要说清楚的内容">'+r.points.map(function(p){return '<p id="'+h(r.id+'-'+p.id)+'"><a class="layer-delivery-point" href="'+detailURL(b,r,p)+'" data-layer-point="'+h(pointKey(r,p))+'">'+h(p.text)+'</a></p>';}).join('')+'</td><td data-label="对下游的价值">'+h(r.value)+'</td></tr>';}).join('')+'</tbody></table></div></section>';
  }
  function page(b,s){
    return '<p class="layer-intro">'+h(s.intro)+'</p>'+s.figures.map(diagram).join('')+deliveryTable(b,s)+'<div class="layer-footnotes"><p><strong>复用与自建的分工：</strong>'+h(s.reuseNote)+'</p><p><strong>当前状态：</strong>'+h(s.statusNote)+'</p><a href="#appendix/'+b.id+'">查看交付范围复核、完整资料与来源</a></div>';
  }
  function returnLink(b,found){return '<a class="layer-return" href="'+returnURL(b,found)+'">返回 '+h(found.slide.label)+' 交付表的“'+h(found.row.name)+'”说明</a>';}
  function apiDetails(b,a){
    var native=(a.sources||[]).map(function(source){return b.catalog.native.filter(function(n){return n.source===source;});}).flat();
    var seen=Object.create(null);native=native.filter(function(n){if(seen[n.id])return false;seen[n.id]=true;return true;});
    return '<article class="layer-api-detail" id="interface-'+h(a.id)+'"><h2>'+h(a.reader.purpose)+'</h2><p class="layer-api-name">平台公共接口草案：<code>'+h(a.name)+'</code></p><dl>'+[['传入什么',a.reader.input],['得到什么',a.reader.output],['修改、持有与释放',a.effects],['失败时怎样说明',a.failures],['现有库与平台怎样分工',a.backend]].map(function(x){return '<div><dt>'+h(x[0])+'</dt><dd>'+h(x[1])+'</dd></div>';}).join('')+'</dl><details class="layer-api-technical"><summary>查看语义签名、补充约定与验证方法</summary><pre>'+h(a.signature)+'</pre><p><strong>输入补充：</strong>'+h(a.inputs)+'</p><p><strong>输出补充：</strong>'+h(a.outputs)+'</p><p><strong>验证方法：</strong>'+h(a.acceptance)+'</p><p><strong>状态：</strong>'+h(a.status)+'</p><div class="layer-related-data">'+a.data_ids.map(function(id){var d=b.catalog.data.find(function(d){return d.id===id;});return '<a href="#catalog/'+b.id+'/data/'+h(id)+'">'+h(d.name)+'</a>';}).join('')+'</div>'+(native.length?'<p>对应固定版本资料中的原生入口：</p><ul>'+native.map(function(n){return '<li><a href="#catalog/'+b.id+'/native/'+h(n.id)+'">'+h(n.purpose)+' · <code>'+h(n.name)+'</code></a></li>';}).join('')+'</ul>':'')+'</details></article>';
  }
  function interfaces(b,options){
    var found=locate(b,options.delivery,options.point);
    if(!found||!found.point)return '<section class="layer-detail"><h1>没有找到这段交付说明</h1><a href="'+route(b,b.slides[0].id)+'">返回本期汇报</a></section>';
    return '<section class="layer-detail"><header><span class="eyebrow">'+h(found.slide.label)+' · '+h(found.row.name)+'</span><h1>这段交付说明对应哪些公共接口？</h1><p class="layer-selected-text">'+h(found.point.text)+'</p>'+returnLink(b,found)+'<p class="layer-detail-status">以下是平台计划提供的服务及调用约定。具体原生入口已有调研依据，平台组合与实现仍待验证。</p></header>'+found.point.apis.map(function(name){return apiDetails(b,b.catalog.interfaces.find(function(a){return a.name===name;}));}).join('')+returnLink(b,found)+'</section>';
  }
  function audit(b){
    var a=b.audit;
    return '<section class="layer-audit"><h2>交付范围怎样核对，是否有漏项？</h2><p>'+h(a.conclusion)+'</p><p>逐项对照了 '+a.basis.map(h).join('、')+'。</p><p>本轮交付表共有 '+a.counts.delivery_rows+' 类交付，覆盖现有 '+a.counts.public_interfaces+' 项公共接口和 '+a.counts.data_groups+' 组数据。这个数量表示当前草案的交叉对应，不表示接口已经实现。</p>'+a.requirements.map(function(r){return '<section><h3>'+h(r.requirement)+'</h3><p>'+h(r.status)+'</p><p class="layer-audit-source">依据：'+h(r.source)+'</p><div>'+r.rows.map(function(id){var found=locate(b,id);return '<a href="'+route(b,found.slide.id)+'?row='+id+'">'+h(found.row.name)+'</a>';}).join('')+'</div></section>';}).join('')+'<h3>本轮补明的规则</h3><ul>'+a.clarifications.map(function(p){return '<li>'+h(p)+'</li>';}).join('')+'</ul><h3>明确暂缓或仍待研究的内容</h3><ul>'+a.deferred.map(function(p){return '<li>'+h(p)+'</li>';}).join('')+'</ul></section>';
  }
  function appendix(b){
    return '<section class="layer-appendix"><div class="page-intro"><span class="eyebrow">本期资料与复核</span><h1>交付范围、接口详情与完整调研资料</h1><p>'+h(b.evidenceScope)+'</p></div>'+audit(b)+'<section class="layer-backup"><h2>按需查阅完整定义</h2><p>每层的交付表已经说明需要提供什么。这里供开发对接时继续查字段、接口约定和库的真实入口。</p><div class="layer-downloads"><a href="#catalog/'+b.id+'/data">全部数据定义</a><a href="#catalog/'+b.id+'/interfaces">全部公共接口草案</a><a href="#catalog/'+b.id+'/native">精选原生入口与固定来源</a></div></section><section class="layer-backup"><h2>下载正文和调研资料</h2><p>本期讲解稿与两图一表同步。四份 12 月 6 日调研报告保留当时的内容与范围，当前接口补充和暂缓项目以本期交付表及复核说明为准。</p><div class="layer-downloads">'+b.downloads.map(function(d){return '<a href="'+h(d.url)+'" download>'+h(d.label)+'</a>';}).join('')+'</div></section></section>';
  }
  function restore(b,current){
    if(current.area!=='report')return;
    var root=document.getElementById('main-view'),found=current.deliveryRow?locate(b,current.deliveryRow,current.deliveryPoint):null;
    var previousMode=found&&found.point?pointPresentation[pointKey(found.row,found.point)]:presentationPositions[location.hash];
    if(previousMode && !document.body.classList.contains('presentation'))document.getElementById('present-action').click();
    if(found&&found.slide.id===current.page){
      var id=found.point?found.row.id+'-'+found.point.id:found.row.id,el=root.querySelector('#'+id);
      if(el){el.classList.add('layer-return-focus');var saved=found.point?pointPositions[pointKey(found.row,found.point)]:null;if(saved!=null)window.scrollTo({top:saved,behavior:'instant'});else el.scrollIntoView({block:'start',behavior:'instant'});}
    }else if(positions[location.hash]!=null)window.scrollTo({top:positions[location.hash],behavior:'instant'});
  }
  document.addEventListener('click',function(event){var a=event.target.closest('[data-layer-point]');if(!a)return;positions[location.hash]=window.scrollY;pointPositions[a.dataset.layerPoint]=window.scrollY;var mode=document.body.classList.contains('presentation');presentationPositions[location.hash]=mode;pointPresentation[a.dataset.layerPoint]=mode;});
  window.LayerReport={page:page,nav:nav,interfaces:interfaces,appendix:appendix,audit:audit,restore:restore};
}());
