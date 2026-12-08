"""Prepare the researched case study and its versioned, public reference assets."""
from pathlib import Path
import copy, csv, json, re, shutil, hashlib, zipfile
from urllib.parse import unquote, quote
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT.parents[1] / '网格/分层调研报告-通俗重写版-20261206'
ASSETS = ROOT / 'content/foundation-assets'
DATE = '2026-12-08'
if json.loads((ROOT/'content/briefings/2026-12-08.json').read_text()).get('edition') in ('readable-workflow-v4','two-figures-one-table-v5'):
    raise SystemExit('This is the historical v3 generator. Use checks/rewrite_readable_report.py for the readable edition.')

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

catalog = copy.deepcopy(json.loads((ASSETS/'foundation-catalog-20261204.json').read_text()))
catalog.update(schema_version='0.2-draft', date=DATE, scope='CAD 读入、共享三角网格、几何查询、候选修改与 L1 运行支持', scope_note='本期目录是已列能力的设计草案，尚未完成库集成或运行验收。CAD 是 L3 当前重点；三角模型适配新增草案，其他几何表示仍需继续研究。')
catalog['data'] = [d for d in catalog['data'] if d['id']!='D25']
catalog['interfaces'] = [a for a in catalog['interfaces'] if a['group']!='OCT']
catalog['options'] = [o for o in catalog['options'] if not re.search('Octree|AttachmentOptions',o['name'])]
for d in catalog['data']:
    for f in d['fields']:
        for k in ['name','meaning']:
            f[k] = f[k].replace(' / OctreeRef','').replace('、八叉树关联','')

def data(id,name,layer,meaning,fields,rules,producers,consumers):
    return dict(id=id,name=name,layer=layer,priority='A',meaning=meaning,fields=[dict(name=a,type=b,meaning=c) for a,b,c in fields],rules=rules,producers=producers,consumers=consumers,sources=[],status='新增设计草案，待验证')

catalog['data'] += [
 data('D28','执行额度与并行结果','L1','记录这项任务实际取得的计算资源，以及各逻辑块的执行结果。',[
  ('ExecutionLease','record','job_id、requested_threads、granted_threads、execution_mode、deadline、lease_state'),
  ('BlockExecutionReport','record[]','固定 block_id、输入范围、完成或失败状态；合并顺序及输出是否完整')],
  ['资源请求与实际授予分开；同一额度不被两个任务重复使用。','任务关闭前等待活动计算结束；后端进程级设置不得由并发任务随意覆盖。','固定逻辑分块；按约定顺序合并结果。'], 'L1 执行服务','L2/L3 查询适配和调用算法'),
 data('D29','临时内存使用区','L1','让一项计算明确地申请、复用和结束使用临时数据。',[
  ('ScratchScope','record','scope_id、job_id、owner、allocator_kind、generation、closed'),
  ('ScratchAllocation','record','scope_id、generation、byte_count、alignment；进程内地址不能直接跨进程交换')],
  ['allocate 取得临时空间；reset 使此前分配失效；close 结束使用。','重置前停止使用旧引用，完成必要析构；reset 的容量保留方式由选项说明。','统计覆盖的分配不等于整个后端的硬内存上限。'],'L1 内存适配','批量查询及算子内部临时数据'),
 data('D30','逻辑块随机状态','L1','让随机序列跟随固定工作块，而不是跟随碰巧执行它的线程。',[
  ('RandomStreamRef','record','job_seed、operation_key、block_id、generator_version、state'),
  ('ReproductionPolicy','record','固定分块、结果合并顺序、环境范围；明确要求哪一级可复现')],
  ['相同任务种子与逻辑块标识对应相同流；共享对象并发访问需要保护或隔离。','固定种子不自动保证跨硬件、版本和不同合并顺序逐位相同。'],'L1 随机状态服务','需要随机抽样的计算'),
 data('D31','可查询的几何目标','L3','把 CAD 面、有限边或指定版本的三角表面登记成可以明确指向的查询目标。',[
  ('GeometryTargetRef','record','target_id、representation、source_ref/revision、entity_selection'),
  ('QueryCapabilities','record','最近点、参数求值、内外分类分别是否支持；输入前提及可返回字段')],
  ['三角模型登记后保留来源网格版本；修改生成新版本时旧目标不能默默换绑。','CAD 最近点使用真实裁剪目标；三角表面查询通过 L2 计算。','不能取得的 UV、法向或命中实体明确标记不可用。'],'L3 模型登记服务','需要几何约束的调用算法')]

def api(id,name,purpose,signature,inputs,outputs,callers,backend,effects,failures,acceptance,data_ids):
    return dict(id=id,group=id.split('-')[0],name=name,priority='A',purpose=purpose,signature=signature,inputs=inputs,outputs=outputs,callers=callers,backend=backend,effects=effects,failures=failures,acceptance=acceptance,data_ids=data_ids,sources=[],status='本期补入的接口草案，未实现验收')

catalog['interfaces'] += [
 api('L1-08','acquire_execution_resources','给当前任务取得实际可用的执行额度。','(job, ExecutionRequest) → Result<ExecutionLease>','请求线程数、允许等待或减少额度的规则。','D28：实际额度和执行方式。','计算适配器','平台统一分配；Geogram 配置或 OCCT Launcher 按能力接入。','额度绑定任务；不得任意改动共享进程配置。','资源不足、后端并发方式不支持时明确返回。','两个任务同时申请时，总使用量受控；记录实际授予量。',['D03','D04','D28']),
 api('L1-09','parallel_for_blocks','按固定逻辑块执行一组独立计算。','(lease, block_ranges, work, ReductionPolicy) → Result<BlockExecutionReport>','互不冲突的输入输出范围；进程内可用函数回调，跨进程须登记操作和数据。','D28：逐块状态、输出完整性及约定的合并顺序。','L2/L3 批量处理与算子','Geogram parallel_for、OCCT Launcher 等提供执行基础。','同步形式等待本次执行结束；局部失败按政策停止或保留已完成块。','非法范围、回调失败、取消、后端退出分别报告。','不同线程数下输出仍对应相同输入编号；固定顺序合并。',['D28','D05']),
 api('L1-10','create_scratch','建立一轮计算的临时内存使用区。','(job, ScratchOptions) → Result<ScratchScope>','分配器选择、容量复用方式和观测范围。','D29；使用区提供 allocate(bytes,alignment)、reset(mode)、close()。','计算适配器','可参照 OCCT IncAllocator；平台负责拥有关系和失效检查。','reset 提升 generation 并使旧分配失效；close 释放本区资源。','分配失败、旧引用仍被持有或已经关闭时给出确定结果。','旧引用在 reset 后被判无效；已发布输出不依赖本区临时内存。',['D29','D04']),
 api('L1-11','get_random_stream','为一个固定逻辑块提供独立随机流。','(job, operation_key, block_id) → Result<RandomStreamRef>','任务种子、操作标识和稳定块编号。','D30：随机流及可保存的状态。','抽样或带随机性的算法','CGAL Random 作为参照；流的分配规则由平台统一。','流按逻辑块使用，生命周期受任务或显式移交约束。','重复并发使用同一可变流、版本不匹配等应可诊断。','改变执行线程数后，同一块仍取得相同序列。',['D30','D04']),
 api('L3-14','register_triangle_geometry','把共享三角网格登记为一个可查询的几何目标。','(mesh_ref, selection, job) → Result<GeometryTargetRef>','确定版本的三角网格和目标面片范围。','D31：几何目标、来源版本和能力说明。','STL 等离散模型通路','L4 提供数据持有；L3 登记语义；计算复用 L2。','登记保持来源版本可用；释放目标时归还持有。','非法面片、过期版本、不支持的面型明确拒绝。','注册后移动来源副本，不会使旧目标悄悄查询到新表面。',['D31','D01','D16']),
 api('L3-15','nearest_on_geometry','对明确登记的几何目标请求有效范围内的最近位置。','(target, xyz[N,3], QueryOptions, job) → Result<ProjectionBatch>','D31 目标和查询点；最近点模式及必要约束。','D09：逐点位置、距离、命中和有效字段；D05 状态。','表面点约束与模型查询','CAD 分支可组合 project_on_face/closest_on_edge；三角分支调用 L2 nearest_on_surface。','只读来源；批次与逐点失败分开；不静默更换目标表示。','不支持的约束或字段、无解、过期目标分别说明。','同一个查询请求在 CAD 和三角模型上都返回含义清楚、能力相符的结果。',['D31','D09','D05'])]

by_data={d['id']:d for d in catalog['data']}; by_api={a['name']:a for a in catalog['interfaces']}
by_data['D01']['fields'].append(dict(name='RuntimeResourceRef',type='record',meaning='任务私有的执行额度、临时区、随机流；明确拥有者与有效代数，不跨进程传裸地址。'))
by_api['release']['data_ids'] += ['D28','D29','D30','D31']
by_api['query_candidates']['callers']='需要保守候选的几何计算与调用算法'
by_data['D16']['fields'].append(dict(name='face_neighbors',type='optional array',meaning='按面内局部边排列的相邻面；边界明确无邻居。简单邻接视图要求相应流形条件，不支持时返回诊断。'))
by_api['read_surface_view']['outputs']='D15 坐标、D16 表面连接和按请求取得的邻接，附版本、租约与支持状态。'
by_data['D07']['fields'].append(dict(name='parameter_domains',type='record[]',meaning='曲线有限参数范围、曲面参数范围、周期与接缝标记；矩形参数范围不替代真实裁剪边界。'))
by_data['D14']['fields'].append(dict(name='conversion_map',type='record[]',meaning='后端面局部节点 → 公共顶点；局部三角形 → 公共面；共享 CAD 边上的配对依据；未解决关联单列。'))
by_data['D14']['rules'] += ['共享边点的配对优先依据 CAD 拓扑与参数关系；单凭坐标接近不得合并不同拓扑实体。','共享三维点可保留不同面角点 UV；合并与重复点政策写入报告，无法建立的对应标记未解决。']
by_data['D23']['fields'] += [
 dict(name='patch_records',type='record[]',meaning='新增顶点 {temp_id,xyz}、新增面/体 {temp_id,vertex_refs,kind,parent_ids}、删除实体 ID、坐标/连接更新；属性、分组与关联更新显式给出。'),
 dict(name='identity_and_inheritance',type='record',meaning='临时 ID → 正式 ID；父实体 → 子实体；标签 copy_from_parent / explicit / unresolved；必要字段未解决时禁止发布。')]
by_data['D23']['rules'] += ['同一 CAD 面内拆面且父标签明确时，可以显式选择继承标签；跨组归属不明时要求调用者给出，不静默猜测。','补丁按准确基版本应用；失败时整体回滚或保持候选此前状态，不能留下半次修改。']
by_api['tessellate_boundary']['outputs']='共享 MeshRef、D22 CAD 关联、D14 转换报告；包含面局部编号到公共编号的对应及未解决项。'
by_api['tessellate_boundary']['acceptance']='先用带孔与共享边模型核对变换、朝向、共享边连续性和关联；不完整输出不得登记为完整边界。'
by_api['apply_patch']['inputs']='D23 的类型化新增/删除/更新记录，含父实体、标签继承政策和几何关联更新；连接可引用本补丁临时 ID。'
by_api['apply_patch']['outputs']='临时 ID 到正式 ID 的映射、父子变化、未解决的标签/关联，以及失效的邻接和空间索引。'
by_api['query_candidates']['backend']='Geogram 包围盒候选入口，或明确实现保守候选语义的适配。CGAL all_intersected_primitives 按真实相交语义处理，不直接标成盒候选。'
catalog['options'] += [dict(name='ExecutionRequest / ScratchOptions / ReductionPolicy',fields='请求和实际额度；临时区容量复用；逻辑分块与结果合并顺序',meaning='支持 L1 新增草案；具体调度方式、默认值和并发能力待样例确认。',status='新增草案，待验证')]

native=[copy.deepcopy(a) for a in json.loads((RESEARCH/'selected-interfaces.json').read_text()) if 'Orthtree' not in a['name']]
sources={s['id']:s for s in json.loads((RESEARCH/'source-index.json').read_text())}
extras=[
 ('L3','BRepExtrema_DistShapeShape::IsDone','o-distance',88,'确认最近距离求解是否成功','已执行求解的对象。','布尔完成状态。','未完成时不读取最近位置与距离。'),
 ('L3','Poly_Triangulation::Triangle','o-poly',165,'读取一块三角形的连接','局部三角形编号。','Poly_Triangle，其中包含三个局部节点编号。','还需读取节点编号、转换局部编号并解释面方向。'),
 ('L3','BRep_Tool::Curve','o-brep-tool',101,'取得有限边的三维曲线与参数范围','目标边及接收位置变换和参数范围的变量。','支撑曲线引用、位置和有限参数范围。','可能没有三维曲线；按有限边范围求值，保留变换与使用方向。'),
 ('L4','GEO::MeshCells::vertex','g-mesh',2340,'读取体单元的一个顶点编号','体单元编号和局部顶点位置。','当前网格的顶点下标。','局部顶点数依单元类型，索引不是永久实体身份。'),
 ('L4','GEO::MeshCells::adjacent','g-mesh',2389,'读取体单元沿某个面的邻居','体单元编号和局部面编号。','相邻体单元编号或无邻居标记。','需先建立邻接，并核对局部面编号与公共四面体视图的对应。'),
 ('L4','GEO::MeshCells::connect','g-mesh',2842,'根据体单元连接建立邻接','已有体单元连接及支持选项。','更新体单元邻接。','支持的单元及非流形情况需验证；不代表完成体网格生成。')]
for layer,name,sid,line,purpose,inp,out,note in extras:
 s=sources[sid]
 assert name.split('::')[-1] in (RESEARCH/s['local']).read_text().splitlines()[line-1], name
 native.append(dict(layer=layer,name=name,source=sid,library=s['library'],input=inp,output=out,note=note,source_url=s['url']+'#L'+str(line),line=line,purpose=purpose))
for layer in ['L1','L2','L3','L4']:
 for i,a in enumerate([n for n in native if n['layer']==layer],1):a['id']=f'N-{layer}-{i:02}'
catalog['native']=native
write(ASSETS/'foundation-catalog-20261208.json',catalog)

with (ASSETS/'foundation-interfaces-20261208.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['编号','公共接口草案','用途','语义签名','输入','输出','修改与释放','错误','状态'])
 w.writerows([[a[k] for k in ['id','name','purpose','signature','inputs','outputs','effects','failures','status']] for a in catalog['interfaces']])
with (ASSETS/'foundation-data-20261208.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['编号','数据','含义','字段','使用规则'])
 w.writerows([[d['id'],d['name'],d['meaning'],'；'.join(f['name']+': '+f['meaning'] for f in d['fields']),'；'.join(d['rules'])] for d in catalog['data']])

# Reports remain intact as dated research; public website routes carry the current scope.
dst=ASSETS/'research-20261206';dst.mkdir(exist_ok=True)
for path in RESEARCH.iterdir():
 if path.suffix in ['.md','.pdf','.html','.csv'] and not path.name.startswith('内容复核'):shutil.copyfile(path,dst/path.name)
shutil.copyfile(RESEARCH/'source-index.json',dst/'source-index.json')
shutil.copytree(RESEARCH/'figures',dst/'figures',dirs_exist_ok=True)
original_bundle=RESEARCH.parent/'L1-L4分层调研报告-通俗重写版-20261206.zip'
with zipfile.ZipFile(original_bundle) as archive:
 bundle_files={entry.filename:archive.read(entry) for entry in archive.infolist() if not entry.is_dir()}
for name,payload in list(bundle_files.items()):
 if not name.endswith('.pdf'):continue
 document=pymupdf.open(stream=payload,filetype='pdf');rewritten=0
 for page in document:
  for link in page.get_links():
   if link.get('kind') in (pymupdf.LINK_LAUNCH,pymupdf.LINK_GOTOR) or '/data1/' in str(link) or 'file://' in str(link):
    target=Path(unquote(link.get('file',link.get('uri','')))).name
    page.delete_link(link)
    page.insert_link({'kind':pymupdf.LINK_URI,'from':link['from'],'uri':'https://chilazy01-blip.github.io/mesh-platform/downloads/research-20261206/'+quote(target)})
    rewritten+=1
 if rewritten:bundle_files[name]=document.tobytes(garbage=4,deflate=True)
 document.close()
for name,payload in list(bundle_files.items()):
 if not name.endswith('/文件校验.json'):continue
 check=json.loads(payload);prefix=name.rsplit('/',1)[0]+'/'
 for entry in check['files']:
  item=bundle_files.get(prefix+entry['file'])
  if item is not None:entry.update(bytes=len(item),sha256=hashlib.sha256(item).hexdigest())
 check['public_link_rewrite']='PDF 中的资料链接改为本网站公开下载地址；正文与研究状态保持原义。'
 bundle_files[name]=(json.dumps(check,ensure_ascii=False,indent=2)+'\n').encode()
with zipfile.ZipFile(ASSETS/'layer-research-20261206.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
 for name,payload in bundle_files.items():archive.writestr(name,payload)

STAGES=[
 dict(id='load',name='读入并检查 CAD',layer='L3',apis=['load_geometry','inspect_geometry'],output='可引用的几何模型',data='模型编号、面边与单位',page='load'),
 dict(id='surface',name='转成共享三角网格',layer='L3 / L4',apis=['tessellate_boundary','create_mesh'],output='共同可读的表面网格',data='坐标、三角形与 CAD 关联',page='surface'),
 dict(id='read',name='读取待修改区域',layer='L4',apis=['read_surface_view','get_geometry_association'],output='点、面、邻居及约束',data='局部连接与原 CAD 面',page='read'),
 dict(id='query',name='查询位置与相交',layer='L3 / L2',apis=['project_on_face','intersect_triangles'],output='算法可判断的查询结果',data='有效位置、距离与交集',page='query'),
 dict(id='edit',name='写候选并核对',layer='L4',apis=['apply_patch','publish_candidate'],output='经约定验收的新版本',data='变更记录与新网格引用',page='edit')]

SLIDES=[]
def slide(id,label,title,takeaway,active,kind,**kw):
 s=dict(id=id,label=label,title=title,takeaway=takeaway,active=active,kind=kind,subtitle='同一个带孔零件 · 按处理步骤看接口',refs=[],notes=[],evidenceNote='固定源码调研；公共服务与组合流程为设计草案，尚未集成运行。',implication=takeaway)
 s.update(kw);SLIDES.append(s)

slide('overview','总流程','沿一次具体工作，说明基础层要交付什么','例子：读入带孔 CAD 零件，得到共享三角网格，再查询并修改一个表面点。','all','overview',
 intro='图中每个方框是一组拟提供的公共接口；箭头下方写交接的数据。点击步骤可以进入对应说明。',
 notes=['先说清任务：为后续算法提供一份能读、能查、能改的网格。这里展示的是计划中的接入过程。','沿总图读一遍：CAD 模型、共享网格、局部数据、查询结果、候选与新版本。线程和内存服务贯穿全程。','后面每页回到这条主线。库的真实入口与平台拟议接口分别标明。'])
slide('load','读入模型','第一步：CAD 读进来后，库里保存了什么？','CAD 面由支撑曲面和真实边界共同定义；算法还需要知道面、边界环和边怎样关联。','load','contract',visual='cad',
 contract=dict(input='STEP 文件、单位约定与允许的修复范围。',operation='读入 → 检查；确需修复时在副本上处理并重新检查。',output='GeometryRef：模型编号和版本；面、环、边及方向；导入和检查报告。',consumer='后续离散、沿边布点与表面几何查询。'),
 apiNames=['load_geometry','inspect_geometry','get_topology','heal_geometry'],dataIds=['D06','D07','D11','D12','D13'],
 nativeNames=['STEPControl_Reader::ReadFile','STEPControl_Reader::TransferRoots','BRep_Tool::Surface','SmApiFaceGetBoundaryLoops'],
 facts=[['OCCT 怎样组织','TopoDS 保存形状关系；BRep_Tool 访问曲线、曲面及其参数。'],['SMLib 的对应','BRep 与有序边界环组织模型；本轮原生文件入口读取 .smb。']],
 notes=['先指零件的一张面和孔边界，再指对象图。曲面表示形状，边界环规定这张面哪些地方有效。','平台返回可检查的模型和实体引用，调用者不直接持有后端私有指针。','修复先保留原模型；无法建立的新旧实体对应必须标为未知。','过渡：模型可以查询以后，下一步把边界离散成后续算法共用的数据。'])
slide('surface','转换网格','第二步：CAD 的三角化，怎样交成共享网格？','离散后要交出坐标、三角形连接和来源关联，并检查它们是否完整对应。','surface','contract',visual='conversion',
 contract=dict(input='确定版本的几何模型，以及线性、角度离散参数。',operation='调用 CAD 三角化 → 转换坐标与连接 → 对齐共享边和面方向 → 建立 CAD 关联。',output='网格编号与版本（MeshRef）、坐标表、三角形连接、CAD 来源关联与转换报告。',consumer='表面和体网格算法读取边界；修改点时仍能找到原 CAD 面或边。'),
 apiNames=['tessellate_boundary','create_mesh'],dataIds=['D14','D15','D16','D22'],
 nativeNames=['BRepMesh_IncrementalMesh::Perform','Poly_Triangulation::Node','Poly_Triangulation::Triangle','SmApiTessellate'],
 facts=[['本期补入转换规则','按 CAD 共享边和参数关系配对；共享点可保留不同面内 UV。'],['仍需样例验证','核对变换、朝向和共享边；关联不完整时单列未解决项。']],
 notes=['这一步是本次接口复核最需要补齐的交接。两张面各自离散，公共边不一定能靠数组下标直接拼接。','先指出三份输出：坐标、连接、几何来源。来源关联使网格修改后还能够返回原几何。','UV 是曲面上的二维地址；一个空间点可以在两张面上各有一组地址。','CAD 自带边界离散不代表体网格已经生成，也不自动证明输出满足所有算法要求。'])
slide('read','读取网格','第三步：算法怎样读点、读面、找相邻面？','同一份坐标被不同三角形引用；连接和邻接让算法找到需要操作的局部区域。','read','mesh',visual='mesh',
 apiNames=['read_surface_view','build_halfedge_view','get_geometry_association'],dataIds=['D15','D16','D17','D22'],
 nativeNames=['GEO::MeshVertices::point','GEO::MeshFacets::vertex','GEO::MeshFacets::adjacent','CGAL::Surface_mesh::opposite'],
 rows=[['读取顶点 0 的位置','vertices.point(0)','得到它的三维坐标。'],['读取面 0 的第三个顶点','facets.vertex(0,2)','得到顶点编号 2。'],['沿面 0 的 2→0 边找邻居','facets.adjacent(0,2)','建立邻接后得到面 1。']],
 notes=['先读两行连接：F0=[0,1,2]，F1=[0,2,3]。两个面共用编号 0 和 2，因此共用这条边。','Geogram 的 Mesh 把顶点、面连接、面角点、体单元和各自属性组织在一起；表中是其中三个真实访问入口的简写。','CGAL 的 Surface_mesh 可通过半边沿面或跨面遍历；它是另一种组织方式，不等于 Geogram 内部也使用同样的半边对象。','平台还需保证读取期间版本和数组位置有效。体单元的读取入口在备查中补列，不能用两张三角形证明全部体网格能力。'])
slide('query','查询几何','第四步：移动后的点，应放回哪一个表面位置？','最近位置必须属于目标的真实有效区域；带孔面上的孔洞不能被当作可用表面。','query','contract',visual='hole',
 contract=dict(input='原 CAD 面的引用、待查询点，以及“真实面最近点”模式。',operation='L3 找到目标面，调用对应内核，并检查结果是否有效。',output='有效位置、距离、命中信息和逐点状态；UV 等字段仅在可取得时返回。',consumer='调用算法决定是否采用该位置，再将修改写入候选网格。'),
 apiNames=['project_on_face','closest_on_edge','register_triangle_geometry','nearest_on_geometry'],dataIds=['D09','D22','D31'],
 nativeNames=['GeomAPI_ProjectPointOnSurf::NearestPoint','BRepExtrema_DistShapeShape::IsDone','SmApiFaceClosestPoint'],
 facts=[['CAD 分支','可组合 OCCT 真实面距离查询，或调用 SMLib 裁剪面最近点。'],['输入只有三角形时','L3 登记来源版本，L2 计算表面最近点；接入草案仍待验证。']],
 notes=['指红点：它在整张支撑曲面上，却落在孔里。绿色点示意真实面允许使用的位置。','公共接口必须先说明求最近位置，还是沿给定方向投影，两种问题不可静默混用。','查询 CAD 面通过 CAD 内核；查询三角表面时再复用 L2。统一的是目标和结果含义。','SMLib 成功码为 SM_SUCCESS=1000；具体分类值按接口语义翻译。'])
slide('intersections','检查相交','还要问：拟修改的三角形，会与哪些面相交？','先筛选可能相关的面，再计算真实交集；把交集交回算法解释。','query','intersections',visual='intersection',
 apiNames=['build_spatial_index','query_candidates','intersect_triangles','orient2d','orient3d','incircle','insphere'],dataIds=['D24','D27','D02'],
 nativeNames=['GEO::MeshFacetsAABB::compute_bbox_facet_bbox_intersections','CGAL::intersection','CGAL::orientation'],
 rows=[['建立或使用索引','来源网格版本与三角形','返回可复用索引；数据改变后重新验证或重建。'],['筛选候选','待查询三角形的包围盒','得到可能相关的面编号；还没有求出交集。'],['计算真实交集','候选面与待查三角形坐标','得到空、点、线段或重合区域及调用状态。']],
 notes=['沿同一个移动点的例子，调用算法构造拟修改的局部三角形，并按其策略选择要查询的区域。','共边或共点可能是正常连接，不能把任何接触都自动判成碰撞；基础层返回交集，算法解释是否允许。','精确谓词为方向和圆球内外判断提供基础。容差和几何构造精度分别约定。','CGAL all_intersected_primitives 是真实相交编号，不直接当作只筛包围盒的接口。索引查询必须绑定来源版本。'])
slide('edit','修改候选','第五步：怎样修改，并保留正确的标签和关联？','在独立候选上修改；结构和约定质量验收通过后，再登记为新版本。','edit','edit',visual='edit',
 apiNames=['begin_edit','apply_patch','finish_candidate','validate_mesh_structure','publish_candidate','discard_candidate'],dataIds=['D20','D21','D22','D23','D26'],
 nativeNames=['GEO::Mesh::copy','GEO::Attribute<T>'],
 facts=[['补丁要明确写什么','新增、删除或更新哪些实体；临时编号怎样变成正式编号；哪些属性、分组和 CAD 关联随之变化。'],['继承规则要能检查','同一父面的壁面标签可按明确规则继承；归属不明时要求补充。坐标或连接改变后，旧查询索引需更新或作废。']],
 notes=['候选是尚未发布的修改副本。Geogram copy 可以复制网格与属性，平台外存的关联和版本记录仍需处理。','本期将原先泛泛的 EditPatch 补为新增、删除和更新记录，返回临时编号映射与未解决项。','L4 检查结构，L6 负责约定质量验收；发布凭据必须绑定刚刚检查的准确候选。','原 CAD 修复后引用发生变化，也需要更新或作废网格关联。'])
slide('runtime','运行支持','整条流程运行时，谁管资源、临时数据和停止？','L1 贯穿各步：分配实际额度，让临时数据按时结束使用，并报告真实退出状态。','runtime','runtime',
 apiNames=['create_job','acquire_execution_resources','parallel_for_blocks','create_scratch','get_random_stream','request_cancel','get_diagnostics','release','end_job'],dataIds=['D03','D04','D05','D28','D29','D30'],
 nativeNames=['GEO::parallel_for','OSD_ThreadPool::Launcher::Perform','NCollection_IncAllocator::Reset','Message_ProgressIndicator::UserBreak'],
 facts=[['先分资源，再运行','记录请求量与实际授予量；固定工作块可并行执行，结果按约定顺序合并。'],['临时数据有结束时刻','临时区提供申请、重置和关闭；旧引用在重置后失效，发布结果不能仍依赖临时区。'],['收到停止请求后','等待后端检查并真正退出，再清理、归还额度。不能响应取消的入口明确说明。']],
 notes=['这不是完成五个步骤后才调用的第六步，L1 在整个处理期间提供运行条件。','本期补入执行额度、范围计算、临时区和逻辑块随机流四个公共入口草案。','Geogram 有进程共享配置；OCCT 线程与临时内存可作参照；SMLib 通用入口按独立进程组织并发。','release 和 end_job 处理持有与任务私有资源，已经移交的发布网格继续有效。'])
slide('data','数据交付','沿着流程，各方向最终拿到哪些数据？','每份数据都要能说清来源、内容、用途和什么时候仍然有效。','all','delivery',
 rows=[['可查询的原几何','模型与面边引用、单位、边界关系及参数范围。','沿边布点，查询表面位置，保护孔边界。'],['共享网格与关联','坐标、表面/体连接、邻接、标签，以及原几何来源。','遍历和修改局部网格；修改点时找到正确的几何约束。'],['计算结果与索引','最近位置、交集、逐点状态；索引绑定来源版本。','调用算法据结果决定下一步；拒绝使用过期查询数据。'],['变更与运行记录','新旧编号对应、失效项、候选状态、线程额度和诊断。','知道改了什么、是否可发布，以及失败或取消发生在哪一步。']],
 dataIds=['D01','D02','D05','D06','D07','D08','D09','D10','D11','D12','D13','D14','D15','D16','D17','D18','D19','D20','D21','D22','D23','D24','D26','D27','D28','D29','D30','D31'],
 notes=['这页是前面出现过的数据汇总。按产生者和使用者查清单，不需要背数据编号。','数据详细目录还列出表面、四面体、一般多面体交换和边界组等字段。哪些单元类型能实际支持仍按后端能力验证。','公共引用与内部数组下标分别解释；数组读取期间禁止底层悄悄重排。'])
slide('interfaces','接口交付','这些数据，通过哪几组公共操作交给算法？','四组接口分别负责运行、计算、几何目标和网格状态；每组可展开查看具体输入输出。','all','api-summary',
 rows=[['运行支持 · L1','创建任务，取得资源，执行工作块，使用临时区和随机流，取消、诊断与清理。','算法知道怎样运行，以及何时真正完成。'],['公共计算 · L2','方向与圆球内外判断，三角形求交，索引与候选，最近点和分类。','算法拿到含义明确的几何答案。'],['几何适配 · L3','读入检查、有限修复、边面访问与求值、最近点、离散及三角模型登记。','不同模型成为可引用的查询目标。'],['共享网格 · L4','创建导入，读连接与邻接，维护属性和关联，修改候选，检查、发布或丢弃。','各算法共同读取并受控修改同一类数据。']],
 notes=['这里是平台要提供的服务，不是把四库函数直接拼成同名清单。','详细目录按组给出输入、输出、修改与错误规则；另一份原生接口目录解释库的真实入口与来源。','当前是接口草案。一个服务可能组合多个原生调用，也可以通过对象方法表达，不以函数数量衡量完整性。'])
slide('coverage','缺口与验证','本次补到哪一步，接下来用什么验证？','已补充接口与交接规则；它们能否组合工作，需要用同一个小模型逐步验证。','all','coverage',
 rows=[['本期补入草案','CAD 转换对应表；类型化修改补丁与标签继承；L1 执行和临时区；三角几何目标登记。','已有说明，尚未实现验收。'],['先验证三条通路','带孔 CAD → 共享表面；表面点查询 → 修改候选；批量查询 → 取消和资源清理。','逐步记录输入、调用、输出、失败及释放。'],['继续研究的覆盖','曲线参数和周期接缝的完整调用；体单元邻接对接；其他几何表示与隔离、缓存规则。','已有方向或部分入口，尚不能宣布完整。']],
 notes=['这页区分源码已有、公共接口设计、实际运行验证三个状态。','CAD 转共享网格要检查共享边、朝向和关联；候选修改要检查标签、编号和索引；运行支持要记录实际退出。','完整四面体闭环还需要生成方向参与，本期基础示例不替代四面体生成。','其他几何表示保留在 L3 范围中，具体实现等后续需求和资料验证。'])

step_ops={st['id']:set() for st in STAGES};step_ops['runtime']=set()
for s in SLIDES:
 if s['active'] in step_ops:step_ops[s['active']].update(s.get('apiNames',[]))
for a in catalog['interfaces']:
 a['flow_steps']=[k for k,v in step_ops.items() if a['name'] in v]
 if not a['flow_steps']:a['flow_steps']={'L1':['runtime'],'L2':['query'],'L3':['load','query'],'L4':['read','edit']}[a['group']]
for d in catalog['data']:
 d['flow_steps']=sorted({step for a in catalog['interfaces'] if d['id'] in a['data_ids'] for step in a['flow_steps']})
for n in native:
 n['flow_steps']=sorted({s['active'] for s in SLIDES if s['active'] in step_ops and n['name'] in s.get('nativeNames',[])})
 if not n['flow_steps']:n['flow_steps']={'L1':['runtime'],'L2':['query'],'L3':['load','surface','query'],'L4':['read','edit']}[n['layer']]
write(ASSETS/'foundation-catalog-20261208.json',catalog)

public_sources=[dict(id='R-'+s['id'],title=s['library']+' · '+s['path'],url=s['url']) for s in sources.values() if s['id'] not in ['c-orthtree','c-octree','c-treefaces']]
for s in SLIDES:
 ids={n['source'] for n in native if n['name'] in s.get('nativeNames',[])}
 s['refs']=['R-'+id for id in sorted(ids)]

reports=json.loads((RESEARCH/'report-manifest.json').read_text())
downloads=[dict(label='辅助讲解稿 · MD',url='downloads/workflow-guide-20261208.md'),dict(label='公共数据与接口草案 · JSON',url='downloads/foundation-catalog-20261208.json'),dict(label='公共接口 · CSV',url='downloads/foundation-interfaces-20261208.csv'),dict(label='公共数据 · CSV',url='downloads/foundation-data-20261208.csv'),dict(label='四份调研与附图 · ZIP',url='downloads/layer-research-20261206.zip')]
for r in reports:
 for ext in ['pdf','md']:
  downloads.append(dict(label=r['layer']+' 调研 · '+ext.upper(),url='downloads/research-20261206/'+r['title']+'.'+ext))

b=dict(id=DATE,date=DATE,kind='briefing',template='foundation',edition='workflow-interfaces-v3',shortTitle='流程与接口',title='从一次具体工作理解基础层数据与接口',summary='以 CAD 读入、共享三角网格、查询与修改为主线，展开数据、公共接口、原生入口及待验证规则。',guideURL='downloads/workflow-guide-20261208.md',catalogFile='foundation-catalog-20261208.json',slides=SLIDES,stages=STAGES,sources=public_sources,downloads=downloads,scopeNote=catalog['scope_note'],evidenceScope='源码与资料调研支持所列原生入口；公共接口及组合过程为设计草案，未完成库集成、示例执行和性能测量。')
write(ROOT/'content/briefings/2026-12-08.json',b)
guide=['# 从一次具体工作理解基础层数据与接口','',DATE+' · 王沈杰','', '本讲稿沿用同一带孔零件。先读总图，再逐步说明输入、操作、输出和使用者。公共接口为拟议设计，原生入口有固定源码依据；尚未完成集成运行。','']
for i,s in enumerate(SLIDES,1):
 guide += [f'## {i} {s["title"]}','',s['takeaway'],'']
 guide += [p+'\n' for p in s['notes']]
 if s.get('contract'):
  guide += [f'- {k}：{s["contract"][v]}' for k,v in [('输入','input'),('处理','operation'),('输出','output'),('使用者','consumer')]]+['']
 if s.get('apiNames'):guide += ['公共接口草案：'+ '、'.join(s['apiNames'])+'。','']
 if s.get('nativeNames'):guide += ['对应原生入口：'+ '、'.join(s['nativeNames'])+'。','']
(ASSETS/'workflow-guide-20261208.md').write_text('\n'.join(guide).rstrip()+'\n')
print(json.dumps(dict(slides=len(SLIDES),public_interfaces=len(catalog['interfaces']),data_groups=len(catalog['data']),native_entries=len(native)),ensure_ascii=False))
