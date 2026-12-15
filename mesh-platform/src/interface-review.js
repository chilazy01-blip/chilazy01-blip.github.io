'use strict';
window.InterfaceReview = (() => {
  const h = x => String(x ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const route = (b,k) => '#report/'+b.id+'/'+k;
  const all = b => b.slides.flatMap(s=>s.items||[]);
  const refs = item => item.refs.map(([name,url])=>'<a target="_blank" rel="noopener noreferrer" href="'+h(url)+'">'+h(name)+' ↗</a>').join('') || '平台内部规则';
  const titles = ['功能名称','这个接口做什么','开源参考接口','如何调用'];
  const svg = (s,v='0 0 420 134') => '<svg aria-hidden="true" viewBox="'+v+'" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">'+s+'</svg>';
  const icon = name => svg({
    search:'<circle cx="10.5" cy="10.5" r="7"/><path d="M16 16l5 5"/>',
    download:'<path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/>',
    next:'<path d="M4 12h16m-6-6 6 6-6 6"/>',
    l1:'<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 9h6v6H9zM9 5V2m6 3V2M9 22v-3m6 3v-3M2 9h3m-3 6h3m14-6h3m-3 6h3"/>',
    l2:'<path d="M4 18 9 4l12 13zM7 11l12-4"/><circle cx="9" cy="4" r="2"/><circle cx="4" cy="18" r="2"/><circle cx="20" cy="17" r="2"/>',
    l3:'<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0"/>',
    l4:'<path d="m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5M12 12v10M3 17l9-5 9 5M12 2v10"/>'
  }[name],'0 0 24 24');
  const downloads = b=>'<div class="ir-dl">'+b.downloads.map(d=>'<a download href="'+h(d.url)+'">'+icon('download')+h(d.label)+'</a>').join('')+'</div>';
  const link = (b,id,label)=>'<a href="'+route(b,id)+'">'+h(label)+icon('next')+'</a>';
  const rowBtn=(it,mini=false)=>'<button type="button" data-lookup="'+it.id+'"><b>'+it.id+'</b> '+h(it.title)+(mini?'':' <span>＋</span>')+'</button>';
  const nav=(b,id)=>'<nav aria-label="本期目录" class="ir-nav">'+b.slides.map(s=>'<a href="'+route(b,s.id)+'" '+(s.id===id?'aria-current="page"':'')+'>'+s.label+'</a>').join('')+'<button data-find type="button" aria-label="查找接口">'+icon('search')+'<span>查找接口</span></button></nav>';
  const pager=(b,id)=>{
    let n=b.slides.findIndex(s=>s.id===id);
    return '<div class="ir-pager">'+(n?link(b,b.slides[n-1].id,'上一节 · '+b.slides[n-1].label):'<a href="#appendix/'+b.id+'">下载本期资料</a>')+link(b,b.slides[n+1]?.id||'overview',n===6?'返回总览':'下一节 · '+b.slides[n+1].label)+'</div>';
  };
  // Orthographic projection of the actual plate triangles in the verification package.
  function plate(b,angle,mode) {
    const co=Math.cos(angle),si=Math.sin(angle),e=.67,ce=Math.sqrt(1-e*e);
    function proj([x,y,z]){
      x-=30;y-=20;z-=4;
      return [300+7.1*(x*co-y*si),175+7.1*((-x*si-y*co)*e-z*ce)];
    }
    const xy=v=>v.map(t=>t.toFixed(2)).join(' ');
    const path=ps=>'M'+ps.map(xy).join('L')+'Z';
    const verts=b.mesh.points.map(proj);
    const ring=(z,r=6)=>Array.from({length:120},(_,i)=>proj([30+r*Math.cos(i*Math.PI/60),20+r*Math.sin(i*Math.PI/60),z]));
    const rect=z=>[[0,0,z],[60,0,z],[60,40,z],[0,40,z]].map(proj);
    const area=([a,b,c])=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
    const face=(points,fill,stroke,width=1)=>'<path d="'+path(points)+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+width+'"/>';
    const bottom=rect(0),top=rect(8),cad=mode==='cad';
    let sides='',inner='',surface='',edges='';
    for(let i=0;i<4;i++){
      const j=(i+1)%4,side=[bottom[i],bottom[j],top[j],top[i]];
      if(area(side)<0) {
        sides+=face(side,i%2?'#87b9b9':'#559597','#204d5b');
        edges+=face(side,'none','#1e5562',1.25);
      }
    }
    if(cad){
      const t=ring(8),d=ring(0);
      inner='<path d="'+path(t)+'" fill="#438388"/><path d="'+path(d)+'" fill="#eff8f8"/>';
      surface='<path fill-rule="evenodd" fill="#cae7e4" stroke="#1b6672" d="'+path(top)+path(t)+'"/>';
    }else{
      const groups=[[],[],[],[]];
      for(const [a,c,d,hole] of b.mesh.faces){
        const ps=[verts[a],verts[c],verts[d]];
        if(area(ps)>=-.0001)continue;
        const pos=b.mesh.points[a];
        const type=hole?0:[a,c,d].every(i=>b.mesh.points[i][2]===8)?3:[a,c,d].every(i=>b.mesh.points[i][0]===pos[0])?1:2;
        groups[type].push(path(ps));
      }
      const tones=[['#f1a35f','#9e501c'],['#7ab9bb','#275e69'],['#519599','#1e5662'],['#c9e9e5','#397782']];
      [inner,sides,edges,surface]=groups.map((arr,i)=>'<path d="'+arr.join('')+'" stroke-width=".8" fill="'+tones[i][0]+'" stroke="'+tones[i][1]+'"/>');
      surface+=face(top,'none','#164f5f',1.3);
    }
    return svg(sides+edges+inner+surface,'0 -23 600 396');
  }
  const model=b=>'<figure class="ir-model" aria-label="带孔板的 CAD 示意和实测表面网格"><div class="ir-grid"></div><div class="ir-object">'+plate(b,-.53,'mesh')+'</div><div class="ir-model-menu"><div><button data-model="cad" aria-pressed="false">CAD 示意</button><button data-model="mesh" aria-pressed="true">三角网格</button></div><button type="button" data-rotate aria-label="旋转样件四十五度">↻ 旋转</button></div><figcaption>带孔板　60 × 40 × 8 mm　<span>孔壁 106 个三角形</span></figcaption></figure>';
  const head=(tag,title,desc)=>'<header class="ir-head"><div class="ir-tag">'+tag+'</div><h1>'+title+'</h1><p>'+desc+'</p></header>';
  function overview(b){
    return '<div class="ir-hero"><div><div class="ir-tag">2026.12.15　 /　接口评审</div><h1>L1–L4 基础层接口设计</h1><p>从读取一个带孔零件，到把网格交给下游，算法需要调用哪些基础能力？本次按四层梳理调用方式、开源依据和交接规则。</p><div class="ir-stats">'+[['45','公共接口讨论项'],['12','内部操作'],['6','交接试验']].map(([v,t])=>'<div><b>'+v+'</b>'+t+'</div>').join('')+'</div></div>'+model(b)+'</div>'+
    '<div class="ir-section"><h2>四层公共接口</h2><span>接口设计初稿 · 平台实现待验证</span></div><div class="ir-toc">'+b.slides.slice(1,5).map(s=>'<a href="'+route(b,s.id)+'">'+icon(s.id)+'<b>'+s.id.toUpperCase()+'</b><strong>'+s.title+'</strong><span>'+s.desc+'</span><em>'+s.items.length+' 项</em>'+icon('next')+'</a>').join('')+'</div>'+
    '<div class="ir-section"><h2>会上优先确认</h2><span>L2 的 7 项讨论内容中，4 项建议保留，以下 3 项先确认用途</span></div><div class="ir-questions">'+b.slides[2].items.filter(it=>it.decision?.[0]==='重点确认').map(it=>'<div>'+rowBtn(it)+'<p>'+h(it.decision[3])+'</p></div>').join('')+'</div>'+
    '<div class="ir-section"><h2>本期材料</h2>'+link(b,'review','查看 14 项交接核查')+'</div>'+downloads(b);
  }
  function diagram(key){
    const text=(x,y,t,c='#224956',sz=15)=>'<text x="'+x+'" y="'+y+'" text-anchor="middle" fill="'+c+'" stroke="none" font-size="'+sz+'" font-weight="550">'+t+'</text>';
    const box=(x,y,w,t,alt=false)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="35" rx="5" fill="'+(alt?'#fff0db':'#e2f3ef')+'" stroke="'+(alt?'#c47a3f':'#69a99e')+'"/>'+text(x+w/2,y+23,t);
    const arrow=(x,y,d)=>'<path d="M'+x+' '+y+'h'+d+'l-5 -4m5 4-5 4" stroke="#498b88"/>';
    const dot=(x,y,r=4,c='#d87532')=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="white"/>';
    const blocks=(xs,y,w)=>xs.map((v,i)=>box(12+i*(w+27),y,w,v,i===1)+(i<xs.length-1?arrow(16+w+i*(w+27),y+17,18):'')).join('');
    let pic;
    switch(key){
      case 'l1a':
        pic=blocks(['任务设置','同一任务','算法调用'],32,114)+text(69,99,'线程 · 精度')+text(210,99,'编号 · 额度')+text(351,99,'按需取用');break;
      case 'l1b':
        pic=box(9,48,90,'待查网格')+'<path d="M99 66H122V25H146M122 66V108H146M122 66H146M270 25H292V108H270M270 66H320"/>'+['第 1 批','第 2 批','第 3 批'].map((v,i)=>box(146,8+41*i,124,v)).join('')+box(320,48,90,'汇总结果',true);break;
      case 'l2a':
        pic='<path d="M40 100 108 18 187 109Z" stroke="#167876" fill="#d3ede8"/><rect x="81" y="37" width="66" height="57" fill="#fff" fill-opacity=".4" stroke-dasharray="5 3"/><path d="M81 51 92.25 37H124.5L147 63V94H81Z" fill="#f2ad68" stroke="#af591d"/>'+text(298,47,'19 个候选面')+text(298,82,'16 张真实相交','#a65018',19)+text(298,107,'闭合格子实测');break;
      case 'l2b':
        pic='<path fill="#d5eeeb" d="M36 10H148V122H36Z"/><path d="M92 10V122M36 66H148M120 10V66M92 38H148" stroke="#176e70"/><rect x="36" y="10" width="56" height="56" fill="#fbe7cd"/><path d="M92 10V66" stroke="#bf6127" stroke-width="3"/>'+text(64,43,'大格')+text(288,41,'从大格跨过一侧')+text(288,73,'找齐所有贴面的格子','#0c6b64',17)+text(288,103,'图为二维切面');break;
      case 'l3a':
        pic='<path d="M17 54H88V121H17M204 121V54H270V121" fill="#cdeae6"/><path d="M88 54H204" stroke-dasharray="4 4"/><path d="M165 17V54L204 54Z" stroke="#bf6127"/>'+dot(165,17)+dot(165,54)+dot(204,54)+text(118,22,'查询点')+text(144,99,'通孔')+text(341,35,'平面 2 mm')+text(341,72,'孔沿 4.47 mm','#a65018')+text(341,106,'剖面示意');break;
      case 'l3b':
        pic='<circle cx="82" cy="67" r="49" fill="#d9eeec"/><path d="M82 67H131" stroke-dasharray="3 3"/>'+Array.from({length:18},(_,i)=>dot(82+49*Math.cos(i*Math.PI/9),67+49*Math.sin(i*Math.PI/9),3.5)).join('')+text(82,61,'18 段')+text(276,40,'同一条圆边')+text(276,73,'按 0.10 mm 偏差布点','#0c6b64',17)+text(276,104,'两个面按各自方向共用');break;
      case 'l4a':
        pic='<path d="M36 12H146V96H36ZM260 12H370V96H260Z" fill="#d6eeea"/><path d="M36 96 146 12" stroke="#bf6127" stroke-width="2.6"/>'+arrow(167,53,70)+text(91,123,'两个三角形')+text(315,123,'一个四边形')+text(202,40,'重组');break;
      case 'l4b':
        pic=blocks(['原网格','写属性','更新分组'],30,114)+text(69,100,'版本 1')+text(210,100,'版本 2')+text(351,100,'版本 3');break;
    }
    return svg(pic);
  }
  const captions={
   l1:[['创建一次任务','发起方设置资源上限。后续每个算法都能拿到同一个任务编号。'],['并行检查一批网格面','算法划分独立工作块，L1 分配线程并汇总失败块号。']],
   l2:[['候选面和真实交集','包围盒只用来初筛。带孔板的一个格子里，19 张候选面有 3 张没有真正碰到格子。'],['八叉树里找相邻格子','细分后，大格的一侧可能贴着多个小格。读取时要找齐所有直接相邻的末级格子。']],
   l3:[['落在平面上，仍可能落进孔里','同一个点到完整平面的距离为 2 毫米。若要贴在带孔顶面上，最近点在孔沿。'],['沿整条边布点','独立计算圆周得到 18 段。整件自动划分得到 26 段，两种方法未必采用同一份点列。']],
   l4:[['改变了网格连接','算法在自己的工作区里合并三角形，整理属性和分组，再用 L4-01 提交完整网格。'],['只补写属性或分组','写入质量值后，再给一批面建组。将新版本传给下一步，避免丢掉已写入的值。']]
  };
  const table=items=>'<table class="ir-table"><thead><tr>'+titles.map(t=>'<th scope="col">'+t+'</th>').join('')+'</tr></thead><tbody>'+items.map(it=>'<tr data-row="row-'+it.id+'"><th scope="row">'+rowBtn(it)+(it.decision?'<span class="ir-flag">'+it.decision[0]+'</span>':'')+'</th><td data-label="'+titles[1]+'">'+h(it.what)+'</td><td class="ir-ref" data-label="'+titles[2]+'">'+refs(it)+'</td><td data-label="'+titles[3]+'">'+h(it.how)+'</td></tr>').join('')+'</tbody></table>';
  const section=(name,n)=>'<div class="ir-section"><h2>'+name+'</h2><span>'+n+'</span></div>';
  function layer(s){
    return head('公共接口　 /　 '+s.id.toUpperCase(),s.title,s.lead)+
     '<div class="ir-illustrations">'+captions[s.id].map(([t,v],i)=>'<figure>'+diagram(s.id+(i?'b':'a'))+'<figcaption><strong>'+t+'</strong>'+v+'</figcaption></figure>').join('')+'</div>'+
     section('公共接口 · '+s.items.length+' 项','点击功能名称查看详情，点击蓝字查看开源依据')+
     (s.id==='l2'?'<p class="ir-note">本层 9 项沿用上版。其余 7 项里，建议保留近邻查询和 3 项八叉树操作，优先讨论 14、15、16 的调用需求。</p>':'')+
     table(s.items);
  }
  function internal(b,s){
    return head('内部操作　 /　 L1–L4',s.title,'算法直接调用公共接口。平台内部按需完成下列 12 项工作，相关步骤可以合并实现。')+
      section('L1　任务与资源','6 项内部操作')+table(s.items.slice(0,6))+
      section('L2 与 L3　随公共操作处理','暂不单列内部接口')+
      '<div class="ir-pair"><p><b>L2　几何计算</b>在计算时处理精度、退化、索引过期和重复命中。</p><p><b>L3　CAD 查询</b>统一检查模型版本、边的使用方向和坐标变换。</p></div>'+
      section('L4　网格交付','6 项内部操作')+table(s.items.slice(6))+
      section('本轮未单列的操作','6 项预留 · 2 项合并')+b.reserved.map(([id,t,state,v])=>'<div class="ir-hold"><b>'+id+'　'+t+'</b><em>'+state+'</em><span>'+h(v)+'</span></div>').join('');
  }
  const checks=(b,print=false)=>b.handoffs.map(([i,k,t,r,s,a,m])=>'<details class="ir-check"'+(print?' open':'')+'><summary><span>'+i+'</span><b>'+h(t)+'</b><small>'+h(k)+'</small></summary><div><p>'+h(r)+'</p><p><b>交接约定　</b>'+h(s)+'</p><p><b>验收方法　</b>'+h(a)+'</p><small>'+h(m)+'</small></div></details>').join('');
  const discussion=b=>b.slides[2].items.filter(t=>t.decision).sort((a,c)=>a.id.localeCompare(c.id)).map(it=>'<div class="ir-talk">'+rowBtn(it,true)+'<b>'+h(it.decision[0])+'</b><span>'+h(it.decision[3])+'</span></div>').join('');
  function review(b,print){
    return head('审查结果　 /　 开源库与小程序','同一条射线，为什么会得到不同结果？','带孔板的真实孔壁是圆柱面，网格用三角形近似它。紧挨孔壁时，原始 CAD 和三角网格对同一个点可以给出不同的判断。')+
    '<div class="ir-demo"><div class="ir-buttons">'+['孔中心','距孔壁 0.08 mm','板内'].map((t,i)=>'<button data-case="'+i+'" aria-pressed="'+(i===1)+'">'+t+'</button>').join('')+'</div><div class="ir-case" aria-live="polite">'+compare(1)+'</div></div>'+
    section('6 组交接试验','Gmsh 4.15.0 · CGAL 5.4 · OCCT（OCP 7.9.3.1）· CGNS 3.4')+
    b.trials.map(([key,t,input,r,lim])=>'<div class="ir-trial"><h3>'+key+'　'+h(t)+'</h3><div><p>'+h(input)+'</p><p>'+h(r)+'</p><small>'+h(lim)+'</small></div></div>').join('')+
    section('14 项跨层交接核查','交接约定、验收方法与限制')+checks(b,print)+section('L2　会上要确认什么','7 项讨论内容')+discussion(b)+section('核查材料','开源库试验尚未覆盖平台实现、并发回滚与工程规模性能。')+downloads(b);
  }
  function compare(i){
    const [x,inside,cadZ,meshZ]=[['30','外',[],[]],['24.08','外',[],[5.524,6.575,8]],['23','内',[8],[8]]][i];
    return '<p>从 ('+x+', 20, 4) mm 沿 z 轴向上查找</p><div>'+[cadZ,meshZ].map((zs,j)=>'<section><strong>'+(j?'三角网格 · L2':'原始 CAD · L3')+'</strong><b>'+zs.length+' <small>个交点</small></b><span>起点在材料'+(j&&i===1?'内':inside)+(zs.length?'　命中高度 '+zs.join('、')+' mm':'　射线穿过通孔')+'</span></section>').join('')+'</div>';
  }
  const slide=(b,id,print)=>{
    const s=b.slides.find(s=>s.id===id);
    const body=id==='overview'?overview(b):id==='internal'?internal(b,s):id==='review'?review(b,print):layer(s);
    return '<article class="ir" data-brief-slide="'+id+'">'+body+'</article>';
  };
  const appendix=b=>'<div class="ir ir-extra">'+head('2026.12.15　 /　 备查材料','汇报与复核材料','先看 11 页汇报稿。逐项讨论时用评审表，按编号核对接口和旧字典的变化。')+downloads(b)+section('各层资料','本期公开讨论范围共 45 项')+b.slides.slice(1).map(s=>'<div class="ir-extra-row">'+link(b,s.id,s.title)+'<span>'+h(s.desc|| (s.id==='internal'?'12 项内部操作，6 项预留，2 项合并。':'6 组试验与 14 项交接约定。'))+'</span></div>').join('')+'<p class="ir-note">试验代码和带孔板样件收在复核包中。PDF 和 Excel 里的开源参考可直接点击。此前的调研快照保留在<a href="#reports">汇报记录</a>。</p></div>';
  const plan=(b,legacy)=>'<div class="ir ir-extra">'+head('近期工作　 /　 接口对齐','从生成算法核对基础层交付','P1 三角形、P2 四边形、P3 四面体和 P6 笛卡尔切割共享基础能力。先核对 L2 的直接调用需求，再验证跨层数据。')+discussion(b)+section('跨层检查','14 项')+checks(b)+'</div><details class="ir-check"><summary>查看初期项目路线</summary>'+legacy+'</details>';
  const sources=b=>'<div class="ir ir-extra">'+head('2026.12.15　 /　 开源参考','按接口查阅开源依据','每项列出函数定义、实际调用位置或文件格式约定。组合方式和版本管理由平台设计。')+b.slides.slice(1,6).map(s=>'<details class="ir-check"><summary>'+s.label+' · '+s.items.length+' 项</summary>'+s.items.map(it=>'<div class="ir-ref"><b>'+it.id+'　'+it.title+'</b>'+refs(it)+'</div>').join('')+'</details>').join('')+'</div>';
  let active=null,turn=-.53,mode='mesh';
  function mount(b,id){
    active=b;
    const dialog=document.createElement('dialog');
    dialog.className='ir-dialog ir';dialog.setAttribute('aria-labelledby','ir-detail-heading');
    document.getElementById('main-view').append(dialog);
    if(id==='overview'){turn=-.53;mode='mesh';}
  }
  function showInfo(dialog,it){
    const data=it.decision;
    // Expand references such as “L4-08 → 09 → 07、10” and “L2-11 至 14、07”.
    const match=active.handoffs.filter(row=>{
      const ids=[];
      let layer='';
      for(const token of row[1].matchAll(/(L[1-4]-)?(\d{2})(?: 至 (\d{2}))?/g)){
        if(token[1])layer=token[1];
        for(let n=+token[2];n<=+(token[3]||token[2]);n++)ids.push(layer+String(n).padStart(2,'0'));
      }
      return ids.includes(it.id);
    });
    dialog.innerHTML='<div class="ir-dialog-head"><b>'+it.id+'　/　'+(active.slides[5].items.includes(it)?'内部操作':'公共接口')+'</b><button data-dismiss>关闭 ×</button></div><h2 id="ir-detail-heading">'+it.title+'</h2><p>'+it.what+'</p><h3>如何调用</h3><p>'+it.how+'</p>'+
    (it.example?'<code>'+h(it.example)+'</code>':'')+(data?'<div class="ir-note"><b>'+data[0]+'</b><p>'+h(data[1])+'</p><p>'+h(data[2])+'</p><b>'+h(data[3])+'</b></div>':'')+
    (match.length?'<h3>交接时要注意什么</h3>'+match.map(row=>'<p>'+h(row[4])+'</p>').join(''):'')+'<h3>开源依据</h3><div class="ir-ref">'+refs(it)+'</div><p class="ir-muted">开源函数支持其中的具体操作，平台调用方式仍为设计稿。</p>'+(dialog.dataset.search?' <button data-find>← 返回查找</button>':'');
    dialog.scrollTop=0;
    if(!dialog.open)dialog.showModal();
    dialog.querySelector('[data-dismiss]').focus({preventScroll:true});
  }
  function find(dialog){
    dialog.dataset.search='yes';
    dialog.innerHTML='<div class="ir-dialog-head"><b id="ir-detail-heading">查找 45 项公共接口和 12 项内部操作</b><button data-dismiss>关闭 ×</button></div><input type="search" placeholder="编号、功能、开源函数名" aria-label="查找接口"><div class="ir-results"></div>';
    const input=dialog.querySelector('input');
    input.value=dialog.dataset.q||'';
    function update(){
      dialog.dataset.q=input.value;
      const matches=all(active).filter(it=>[it.id,it.title,it.what,it.how,...it.refs.map(r=>r[0])].join(' ').toLowerCase().includes(input.value.trim().toLowerCase()));
      dialog.querySelector('.ir-results').innerHTML=matches.map(it=>rowBtn(it,true)).join('')||'<p>未找到匹配项，试试“求交”或“分组”。</p>';
    }
    input.oninput=update;update();
    if(!dialog.open)dialog.showModal();dialog.scrollTop=0;input.focus();
  }
  document.addEventListener('click',e=>{
    const button=e.target.closest('button'),dialog=document.querySelector('#main-view .ir-dialog');
    if(!button||!dialog)return;
    const d=button.dataset;
    if('find' in d){find(dialog);return;}
    if('dismiss' in d){dialog.close();return;}
    if(d.lookup){showInfo(dialog,all(active).find(it=>it.id===d.lookup));return;}
    if(d.model||'rotate' in d){
      if(d.model)mode=d.model;else turn+=Math.PI/4;
      const fig=button.closest('.ir-model');
      fig.querySelector('.ir-object').innerHTML=plate(active,turn,mode);
      fig.querySelector('figcaption span').textContent=mode==='cad'?'孔壁 1 张圆柱面':'孔壁 106 个三角形';
      fig.querySelectorAll('[data-model]').forEach(el=>el.setAttribute('aria-pressed',el.dataset.model===mode));
    }
    if(d.case){
      const root=button.closest('.ir-demo');
      root.querySelector('.ir-case').innerHTML=compare(+d.case);
      root.querySelectorAll('[data-case]').forEach(el=>el.setAttribute('aria-pressed',el===button));
    }
  });
  document.addEventListener('close',e=>{if(e.target.matches('.ir-dialog')){delete e.target.dataset.search;delete e.target.dataset.q;}},true);
  return {nav,slide,pager,mount,appendix,sources,plan};
})();
