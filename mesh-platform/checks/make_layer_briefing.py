"""Build four layer briefings around two figures and the original delivery table."""
from pathlib import Path
from html import escape
import csv, hashlib, json, shutil
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent.parent
ASSETS=ROOT/'content/foundation-assets'
RESEARCH=ROOT.parents[1]/'网格/分层调研报告-通俗重写版-20261206'
FIGURES=ROOT/'src/report-assets/2026-12-08-layers'
FIGURES.mkdir(parents=True,exist_ok=True)
BP=ROOT/'content/briefings/2026-12-08.json'
B=json.loads(BP.read_text())
C=json.loads((ASSETS/'foundation-catalog-20261208.json').read_text())
APIS={a['name']:a for a in C['interfaces']}
DATA={d['id']:d for d in C['data']}

# Clarify existing contracts; these are still platform drafts, not new native APIs.
APIS['release'].update(
 signature='(object_ref_or_ViewToken_or_ExecutionLease) → Result<ReleaseStatus>',
 inputs='对象引用、数组读取凭据，或本次取得的执行额度。',
 effects='结束本次持有；最后使用者离开后回收存储。执行额度必须等待所属计算块退出才能重新授予；也可由 end_job 统一归还。',
 failures='重复释放有确定行为；仍有活动计算时不能提前复用执行额度；禁止悬空访问。')
APIS['release']['reader'].update(input='调用方提供不再使用的对象、数组读取凭据或执行额度。',output='平台结束这次持有；正在使用的数据和执行额度，要等实际使用结束后才允许回收或重新授予。')
APIS['get_random_stream'].update(outputs='D30：随机流及状态。流对象提供 export_state() / restore_state(state)，记录生成方式与版本；这两个方法属于待验证草案。',acceptance='改变执行线程数后同一块取得相同序列；导出状态后继续取样，再恢复该状态，应能在约定环境中重现后续序列。')
APIS['get_random_stream']['reader']['output']='平台返回该块的随机流，并允许按约定导出和恢复状态；更换执行线程不应改变该块对应的序列。'
APIS['acquire_execution_resources']['effects']='额度绑定任务；不得任意改动共享进程配置。使用结束后通过 release 归还，或由 end_job 在活动计算退出后统一回收。'
DATA['D28']['rules']=list(dict.fromkeys(DATA['D28']['rules']+['执行额度通过 release 或 end_job 归还；所属计算尚未退出时不得重新分配。']))
DATA['D30']['rules']=list(dict.fromkeys(DATA['D30']['rules']+['流对象的状态导出和恢复必须核对生成方式与版本；重放还要固定分块和结果合并顺序。']))
for field in DATA['D02']['fields']:
 if field['name']=='PrecisionPolicy':field['meaning']='predicate_mode、construction_mode、degenerate_policy、SOS_policy、坐标标量类型、local_frame_policy、construction_recheck'
DATA['D02']['rules']=list(dict.fromkeys(DATA['D02']['rules']+['坐标局部化要保留局部到原坐标的对应；新构造结果是否复检、使用什么判断及未执行的检查均需说明。']))
for field in DATA['D27']['fields']:
 if field['name']=='numeric_state':field['meaning']='输入/构造精度、误差或残差状态、退化诊断；复检是否执行、使用的判断及结论'
for option in C['options']:
 if option['name']=='PrecisionPolicy / IntersectionOptions':option['fields']='predicate_mode、construction_mode、SOS_policy、degenerate_policy、intersection_output_mode、local_frame_policy、construction_recheck'
APIS['intersect_triangles']['inputs']='配对三角形批次、构造精度、退化政策、局部坐标与构造后复检规则。'
APIS['intersect_triangles']['outputs']='D27：空、点、线段或共面多边形，附来源与精度状态；明确约定的构造复检是否执行及结论。'
C['documentation_edition']='两图一表：按交付内容组织说明，接口详情由对应句子进入。'
C['scope_note']='本期核对 12.01 会议分工、四份分层调研及当前接口草案。主讲按 L1–L4 各两张图和一张交付表展开；公共接口与数据定义供点击查阅。现有材料不等于已完成库集成或工程验收。'

def point(id,text,apis,data):return dict(id=id,text=text,apis=apis.split(),data_ids=data.split())
def row(id,name,value,*points):return dict(id=id,name=name,value=value,points=list(points))
def figure(name,title,guide,reading,reuse):
 target=FIGURES/name
 if reuse:shutil.copy2(RESEARCH/'figures'/name,target)
 digest=hashlib.sha256(target.read_bytes()).hexdigest()
 viewbox=ET.parse(target).getroot().attrib['viewBox'].split()
 return dict(width=int(float(viewbox[2])),height=int(float(viewbox[3])),name=name,title=title,guide=guide,reading=reading,asset='assets/reports/2026-12-08-layers/'+name+'?v='+digest[:12],reused=reuse,sha256=digest)

# L2 needs a view of the whole layer in addition to the existing intersection flow.
def text_lines(x,y,lines,size=22,color='#244653',weight='400'):
 return ''.join(f'<text x="{x}" y="{y+i*(size+14)}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(line)}</text>' for i,line in enumerate(lines))
def box(x,y,w,h,title,lines):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#f6fafc" stroke="#95b8c8" stroke-width="2"/>'+text_lines(x+24,y+40,title,24,'#123d50','700')+text_lines(x+24,y+40+len(title)*38+18,lines,22)
svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" role="img" aria-labelledby="title desc"><title id="title">L2 把不同几何问题接成共同计算服务</title><desc id="desc">输入点、三角形和来源版本，按问题选择可靠判断、真实求交或空间查找。CGAL 与 Geogram 提供不同组件，平台统一结果含义与有效期。</desc><rect width="1000" height="1000" fill="white"/><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#7694a2"/></marker></defs><g font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif">'
svg+=text_lines(45,44,['L2 根据具体问题，提供判断、求交和查找。'],30,'#123d50','700')
svg+=box(75,78,850,136,['调用者提供点或三角形，并说明它们来自哪次数据。'],['坐标单位、数值规则和允许处理的退化输入，都属于调用约定。'])
svg+='<path d="M500 214V244M174 244H826" fill="none" stroke="#7694a2" stroke-width="2.5"/><path d="M174 244V277" fill="none" stroke="#7694a2" stroke-width="2.5" marker-end="url(#arrow)"/><path d="M500 244V277" fill="none" stroke="#7694a2" stroke-width="2.5" marker-end="url(#arrow)"/><path d="M826 244V277" fill="none" stroke="#7694a2" stroke-width="2.5" marker-end="url(#arrow)"/>'
svg+=box(25,282,298,325,['算法需要判断点之间','的位置关系。'],['CGAL、Geogram 提供','配套的点类型和几何判断。','平台保留输入顺序，','解释方向、零和退化，','并说明采用的数值规则。'])
svg+=box(351,282,298,325,['算法需要知道两个','三角形怎样相交。'],['CGAL 可计算真实交集。','平台区分空、点、线段','和共面重合区域，','并将调用失败单独报告，','供算法继续作出决定。'])
svg+=box(677,282,298,325,['算法需要快速查找','相关或最近的对象。'],['CGAL、Geogram 提供','空间查找结构与查询。','平台区分候选与真实交集，','也区分已有点最近邻','和整个三角表面的最近点。'])
svg+='<path d="M174 607V638H826V607" fill="none" stroke="#7694a2" stroke-width="2.5"/><path d="M500 607V671" fill="none" stroke="#7694a2" stroke-width="2.5" marker-end="url(#arrow)"/>'
svg+=box(75,677,850,136,['公共接口返回有来源、含义和有效状态的结果。'],['平台保留实体编号与数据版本；距离和距离平方必须分别解释。'])
svg+='<path d="M500 813V849" fill="none" stroke="#7694a2" stroke-width="2.5" marker-end="url(#arrow)"/>'
svg+=box(75,855,850,111,['调用算法决定怎样生成或修改网格，实际写入交给 L4。'],['源坐标或连接改变后，相关查找结构必须更新、重建或作废。'])
svg+='</g></svg>'
(FIGURES/'l2-services.svg').write_text(svg)

SL=[]
def layer(id,label,title,takeaway,intro,figures,rows,reuse_note,status):
 native=[n for n in C['native'] if n['layer']==label]
 refs=sorted({'R-'+n['source'] for n in native})
 SL.append(dict(id=id,label=label,title=title,takeaway=takeaway,intro=intro,figures=figures,deliveries=rows,reuseNote=reuse_note,statusNote=status,refs=refs,kind='layer-delivery',subtitle='基础层分层调研 · '+label,evidenceNote='图中平台流程与公共接口属于设计方案。原生入口有固定版本资料与源码依据，组合通路尚未完成集成运行。',notes=['先沿两张图解释本层怎样组织与处理，再用交付表回答下游能够取得什么。按需要点击某段交付说明查看接口；无需逐项念接口名称。']))

layer('l1','L1','一次计算怎样取得资源、执行并正确结束？',
 'L1 交付可控的运行条件和可复查的结束结果，让计算知道实际能用多少资源、临时数据何时失效，以及哪些输出仍然有效。',
 '以一批表面距离查询为例：L2 负责算出几何答案，L1 负责让它在允许的线程、内存和停止条件下运行。',[
 figure('l1-run.svg','一次批量计算怎样经过 L1？','沿图从上到下看资源申请、运行方式、分块计算和资源归还；两侧同时说明资源不足与失败时怎样交代。',[
 '图中的“运行方式”由具体后端能力决定。Geogram 提供并行循环和进程级运行配置，OCCT 提供线程池与临时分配器；它们本身没有替平台完成统一的任务额度管理。',
 '平台要把“申请了多少”与“实际取得多少”分开，固定每个工作块的输入输出范围。SMLib 的独立进程通路是本轮考虑的接入方案，具体操作的并发能力仍需验证。'],True),
 figure('l1-cancel.svg','提出停止之后，什么时候才算真正结束？','图中的“已请求停止”和“已取消”是两个不同状态。只有计算退出并完成约定清理后，平台才可以给出最终结论。',[
 'OCCT 的进度回调和 Geogram 的部分进度机制可用于协作检查取消，实际算法仍须经过这些检查点。不能因为平台保存了一个取消标志，就报告后端已经停止。',
 '结束任务时先确认输出的有效范围，再归还本任务资源。已经移交给下游的网格继续有效；同进程里其他任务仍在使用的服务也不能被一并清理。'],True)],
 [row('l1-run-settings','本次运行条件','算法和后续诊断能够知道这次计算按什么条件执行，复查时有明确依据。',
  point('settings','每次工作有自己的任务编号，并记录线程需求、停止时间、内存目标和随机种子。平台还要说明哪些限制能严格执行，哪些只能观测或尽力满足。','create_job','D02 D04'),
  point('state','任务状态要说明当前阶段、是否还在运行以及是否已经真正结束；无法估计进度时直接说明未知。','get_job_status','D04 D05')),
 row('l1-capabilities','后端能力说明','调用方能够选择实际支持的执行方式，并在不支持时及时停止或调整要求。',
  point('capabilities','每个后端分别说明支持的操作、配置是否影响整个进程、能否并发、报告进度或响应取消；未经验证的能力不能被写成已经支持。','get_backend_capabilities','D03')),
 row('l1-execution','实际执行额度与分块结果','多个算法能够共同使用机器资源，每块结果也能正确对应到原输入。',
  point('grant','算法提出线程需求后，取得的是这次实际授予的额度。请求 4 个线程但只授予 2 个时，两者都要记录，算法按实际额度运行。','acquire_execution_resources','D28 D04'),
  point('blocks','互不冲突的计算按固定编号分块；每块只写自己的输出范围。结果要说明逐块成功或失败、整批是否完整以及怎样合并。','parallel_for_blocks','D28 D05'),
  point('return','执行额度在所属计算真正退出后才能归还或重新分配；调用方可结束本次持有，任务结束时也要统一检查仍未归还的资源。','release end_job','D28 D04 D01')),
 row('l1-memory','临时内存及对象的使用期限','算法能够复用临时容量，同时避免读取已经重置或释放的数据。',
  point('scratch','临时区要说明归哪个任务使用、怎样申请空间、何时整批重置以及是否保留容量。重置以后，原来的临时引用不再有效。','create_scratch','D29'),
  point('ownership','读取数组或持有模型时，要明确结束本次使用。仍有其他使用者的数据继续有效；任务结束也不能误删已经移交的输出。','release end_job','D01 D29 D05')),
 row('l1-random','怎样重现随机取样和并行计算结果','更换执行线程以后仍能复查同一工作块的取样过程，并清楚复现保证的范围。',
  point('streams','随机序列跟随固定工作块而不是执行线程。需要复查时保存种子、生成方式、版本和状态，并约定怎样导出、恢复状态。','get_random_stream','D30'),
  point('reduction','固定随机种子之外，还要约定分块和结果合并顺序。跨硬件或版本是否逐位一致，需要单独声明和验证。','create_job parallel_for_blocks','D02 D04 D30')),
 row('l1-end','取消结果、运行诊断与结束记录','调用方能够判断哪些结果可以继续使用，并定位失败原因或重新执行。',
  point('cancel','用户提出停止时先报告请求已收到；计算退出后再报告实际终态。100 项中只有 97 项有效时，要指出成功和失败的具体输入范围。','request_cancel get_job_status','D04 D05 D28'),
  point('diagnostics','最终记录包含实际退出原因、后端原始状态、问题位置，以及耗时和内存统计能覆盖的范围；清理失败或未知项也要保留。','get_diagnostics end_job','D04 D05'))],
 '复用 Geogram 的并行、进度与日志设施，OCCT 的线程池和临时分配器，以及 CGAL 的独立随机状态作为参照；统一任务额度、拥有关系和结束规则由平台补齐。',
 '这些是运行服务的接口草案。GPU 执行尚未纳入本轮；并发、硬限制、取消和状态恢复需要通过小样例确认。')

layer('l2','L2','算法提出一个几何问题，基础层怎样给出可靠答案？',
 'L2 提供共同的几何判断、三角形求交和空间查询，并把结果的含义、来源版本及失败原因一起交给调用算法。',
 '例如算法准备改动几块三角形，需要先判断位置关系，再检查交集。空间查找可以减少计算量，最终怎样切割或修改仍由算法决定。',[
 figure('l2-services.svg','L2 怎样组织判断、求交和查找这些能力？','先看共同输入，再按具体问题进入相应计算。三条分支可以组合使用，但每种结果的含义都要分别说明。',[
 'CGAL 通过配套的几何类型、数值计算组合及各类计算组件提供能力；Geogram 的谓词和表面查找工具可以围绕其 Mesh 数据工作。平台需要选择和适配这些组件，并不是直接接入一个已经统一好的基础层。',
 '有顺序的点用于方向或圆球内外判断；三角形求交返回真实几何；空间结构用于筛选或相应的最近点查询。点集查询和三角表面查询采用不同目标。'],False),
 figure('l2-intersect.svg','一次三角形相交检查怎样完成？','沿图区分输入检查、候选筛选和真实求交，最后看调用算法究竟能拿到什么答案。',[
 '包围盒重叠只能形成候选。Geogram 有返回盒候选的入口；CGAL 的 all_intersected_primitives 已经返回真实相交的图元编号，不能按名称把它误写成仅检测包围盒。',
 '真实交集可能为空、点、线段或共面重合区域。正常共边接触是否构成冲突由调用算法结合网格关系决定；无效输入和求解失败要与空交集分开。'],True)],
 [row('l2-predicates','定向、圆内与球内判断','生成算法能够依据一致的方向和边界含义作出选择。',
  point('orientation','说明点必须按什么顺序提供，以及返回的正、零、负分别表示哪一侧或共线共面。交换基准点可能改变符号，因此顺序属于约定。','orient2d orient3d','D02 D27'),
  point('circle-sphere','判断点相对圆或球的位置时，也要保留基准点的顺序，并解释圆球内部、边界和外部怎样对应返回结果。','incircle insphere','D02 D27')),
 row('l2-intersection','三角形的真实交集','切割或冲突判断能够根据具体接触形状继续处理。',
  point('geometry','结果要区分没有交集、点、线段和重合区域，并保留对应的三角形编号、来源版本及可用的交集坐标。','intersect_triangles','D27 D02'),
  point('invalid','退化三角形、无效坐标和过期引用应给出输入问题。是否允许降维求交要明确约定，不能把计算失败当成不相交。','intersect_triangles','D05 D27')),
 row('l2-index','可复用的空间查找结构','大规模查询能够减少重复检查，同时保证查找的仍是正确版本的数据。',
  point('build','建立查找结构时，记录来源点集或三角表面的版本、支持的查询类型和编号关系；不得悄悄重排公共编号或破坏属性对应。','build_spatial_index','D01 D24'),
  point('candidates','候选查询要说明返回的是可能相关的面，还是已完成真实求交的命中。若只是候选，调用方还需要继续计算真实交集。','query_candidates intersect_triangles','D24 D27'),
  point('invalidation','来源坐标或连接改变后，旧结构必须更新、重建或被明确拒绝使用；不再使用时，结束对查找结构及来源数据的持有。','build_spatial_index release','D24 D01')),
 row('l2-nearest-surface','整个三角表面的最近位置','算法移动点后能够找到表面上的位置，避免误用最近顶点。',
  point('nearest','最近位置可以落在三角形内部或边的中间。结果要带所属三角形、距离和来源版本，并明确距离是否已经开平方。','nearest_on_surface','D09 D24 D02')),
 row('l2-nearest-points','离散点集的最近邻','需要从已有点中选邻居的算法能够得到正确的点编号和距离。',
  point('points','明确搜索的是一组已有点，并说明要取多少个邻居。返回点编号和距离，这个结果不代表整个三角表面的最近位置。','knn_points','D24 D02')),
 row('l2-classification','封闭三角边界的内外分类','调用方能够依据可信的区域分类处理约束和材料区域。',
  point('inside','分类前说明边界必须满足的闭合等条件。结果包含内部、边界、外部，也允许明确报告前提不足或无法可靠判断。','classify_points','D10 D05')),
 row('l2-numeric','数值保证、容差与构造结果的说明','算法能够知道答案可靠到什么程度，并按一致规则使用新构造的几何数据。',
  point('precision','精确判断、工程容差和退化时的约定分别说明；符号扰动可以为算法打破平局，但不能用来证明原几何没有共面。','orient2d orient3d incircle insphere','D02 D27'),
  point('construction','使用精确判断不自动保证新交点坐标也精确。需要说明构造精度、局部坐标转换和必要的构造后复检，由约定的判断继续确认新结果。','intersect_triangles orient3d','D02 D27'))],
 '重点复用 CGAL 的几何计算组合、求交与空间查询，以及 Geogram 的谓词和表面查找。共同结果、实体来源、数值约定和索引失效规则由平台统一。',
 '当前已列能力有资料与源码依据，结果类型、退化、索引有效性和工程规模仍需运行验证。原型实现和性能比较尚未完成。')

layer('l3','L3','不同表示的模型，怎样成为算法可以查询的几何对象？',
 'L3 保留模型、真实边界和来源版本，把不同后端接成含义明确的几何查询服务；CAD 是当前重点通路。',
 '算法移动一个表面点时，需要知道它原来受哪张面或哪条边约束，再请求有效位置。输入既可能是 CAD，也可能是三角表面。',[
 figure('l3-query.svg','L3 按模型的表示选择查询通路','从上方的同一个最近点需求进入，分别看 CAD 和三角表面怎样处理，再看两条通路共同交回什么。',[
 'CAD 面关联支撑曲面以及外轮廓、孔洞等真实边界。OCCT 的形状对象和几何访问工具、SMLib 的模型与面边界接口，都可用于保留这些关系。',
 '三角表面由 L4 保存坐标与连接，L2 计算表面最近点。L3 还要登记查询目标、固定来源版本并解释返回结果；CAD 的曲面参数不能强行套到所有三角模型上。'],True),
 figure('l3-load.svg','L3 怎样把一个 CAD 文件变成可查询的模型？','沿图依次看文件读取、几何对象、检查修复、平台编号以及对外查询；两侧表示不能继续当成有效模型的情况。',[
 'OCCT 的 STEP 读入还包括根对象转换，得到形状后才能继续检查与访问。TopoDS 一组形状对象保存面边等关系，BRep_Tool 用于访问相关曲线、曲面和参数；SMLib 提供另一套模型与边界访问形式。',
 '修复需要受控副本、允许的改动范围、新旧实体对应和复查结果。后续离散时还要转换坐标、面方向及局部编号，保留共享边和原几何来源，才能交给 L4。'],True)],
 [row('l3-references','模型与实体引用','查询目标明确；模型变更后不会把旧编号误当成新模型使用。',
  point('load','文件读入后交出可以继续使用的模型编号与版本，同时说明单位、来源、读取和转换是否完整；部分失败要保留具体对象。','load_geometry get_geometry_metadata','D01 D06 D11'),
  point('entities','面和边通过所属模型定位。修复改变实体后，给出能够确认的新旧对应；无法对应时标明旧引用失效，不能悄悄指向另一个对象。','get_topology heal_geometry','D01 D07 D13')),
 row('l3-boundary','边界访问','沿边布点时有正确顺序；保护孔洞与接缝时知道不能跨过哪里。',
  point('order','需要区分一张面的外轮廓和孔洞，并按顺序读取组成每圈边界的边及其使用方向。一般的全部边枚举不能代替这种有顺序的访问。','get_topology','D07'),
  point('parameters','同一条空间边在不同面上可以有不同的二维参数曲线。共享边、周期接缝和面方向要保留各次使用关系，不能仅按坐标合并。','get_topology evaluate_edge','D07 D08 D22')),
 row('l3-evaluation','几何求值','算法能够在原曲线或曲面上定位和取方向，避免只凭离散点猜测位置。',
  point('edge','沿边布点时，根据有限参数范围取得三维位置，并按需要取得沿边前进的切向；参数范围不能默认都是 0 到 1。','evaluate_edge','D08 D07'),
  point('face','面上的 U、V 是二维参数地址。给定地址后取得位置，按需请求导数或垂直于面的法向，并说明真实边界、朝向和无效字段。','evaluate_face classify_uv','D08 D10 D02')),
 row('l3-nearest','最近点与分类','算法能够选择正确的几何约束，并区分面外、无解和计算失败。',
  point('face-nearest','明确查询的是整张支撑曲面还是带边界的真实面。带孔面上的答案必须按所选目标解释，并报告命中位置、距离和可取得的面边信息。','project_on_face classify_uv','D09 D10 D31'),
  point('edge-nearest','受一条 CAD 边约束的点，要在有限边段上寻找最近位置。结果允许命中端点，不能落到曲线的延长线上。','closest_on_edge','D09 D31'),
  point('solid','判断 CAD 体内外时，声明目标体和分类前提，并返回逐点状态；这与三角边界分类是两种后端通路。','classify_solid','D10 D05')),
 row('l3-healing','检查与有限修复','后续算法知道拿到的模型是否适合使用，也能了解修复改变了什么。',
  point('inspect','检查报告列出实际检查了什么、哪些面边存在问题，以及哪些条件仍未满足。没有执行的检查不能标为通过。','inspect_geometry','D12 D05'),
  point('heal','只在允许范围内修复副本，保留原模型；记录启用的修复、改动实体、新旧对应和未解决问题，变化量未知时如实说明。','heal_geometry inspect_geometry','D13 D12 D01')),
 row('l3-tessellation','离散结果与 L4 的交接','下游能够读取正确连接的初始三角边界，并能追查它来自哪张 CAD 面或边。',
  point('mesh','调用已有内核三角化后，转换出公共坐标、连接和原几何关联；核对位置变换、面方向、局部到公共编号，以及共享边和接缝参数。','tessellate_boundary','D14 D15 D16 D22'),
  point('report','转换报告说明离散误差参数、失败面、未解决的对应和输出完整程度。无法确认完整的结果不能被登记成已经完整的边界。','tessellate_boundary','D14 D05')),
 row('l3-save','模型保存','接收方能够知道模型写成了什么格式，保留和丢失了哪些内容。',
  point('save','只向已声明支持的格式保存，保留来源版本、单位和转换记录；是否能够无损写回，需要通过回读核对。','save_geometry get_backend_capabilities','D26 D06 D03')),
 row('l3-triangle','三角模型的查询目标','相同的上层查询能够指向正确模型，同时保留各类表示的能力差异。',
  point('register','把确定版本的三角表面登记成几何目标，记录哪些面片属于查询范围；原网格产生新版本时，旧目标不能自动换绑。','register_triangle_geometry','D31 D15 D16'),
  point('query','对登记的几何目标请求最近位置时，L3 选择适合的通路，并说明返回了哪些字段；没有曲面参数或稳定关联时，明确标记不可用。','nearest_on_geometry','D31 D09 D05')),
 row('l3-other','其他表示与后端运行规则','调用方能识别本轮能力边界，遇到不支持或失败时取得真实说明。',
  point('other','隐式模型、距离场及更广的脏几何处理尚未确定完整后端和公共接口。现有服务先明确支持范围，不把 CAD 或三角通路当成所有表示都已覆盖。','get_backend_capabilities','D03 D31'),
  point('simplification','省略很小的几何特征，或在逻辑上把多张面看成一个区域等简化功能，本轮还没有确定完整通路。允许的简单修复范围需要先声明，不能因为有修复入口就声称这些能力全部可用。','get_backend_capabilities heal_geometry','D03 D13'),
  point('runtime','每种后端分别规定是否需要进程隔离、何时超时以及模型修改后哪些查询结果失效。缓存和降级规则仍需细化；改变表示继续计算时必须经过允许并留下记录。','get_backend_capabilities create_job request_cancel get_diagnostics','D03 D04 D05 D31'))],
 'CAD 通路重点研究 OCCT 和 SMLib 的公开接口；三角通路衔接 L4 与 L2。平台补齐模型编号、边界解释、能力说明、版本和结果适配。',
 'SMLib 本轮核对的原生文件入口读取 .smb，不能承诺与 OCCT STEP 格式等价。完整内核取得与授权条件仍需确认；隐式表示、查询缓存和失败降级仍有未完成设计。')

layer('l4','L4','各算法怎样共同读取网格，并保存可以检查的修改？',
 'L4 交付共同使用的坐标、连接、属性和版本，让算法能找到局部对象，修改后仍能保留它们的身份与含义。',
 '先看四个点怎样组成两个相邻三角形，再看一次修改怎样保留原版本、经过检查并成为新版本。',[
 figure('l4-data.svg','坐标、连接和相邻关系分别保存什么？','左侧两个三角形对应右侧的坐标、连接和邻接说明。同一顶点编号被多张面引用，因此移动一个点可能同时影响多张面。',[
 'Geogram 的 Mesh 把顶点、面、面角点、体单元与属性分组组织在一起；算法围绕同一份网格读取。面角点指“某张面使用某个点”的一次关系，可保存这次使用对应的面内参数。',
 'CGAL Surface_mesh 提供半边和属性访问参照：next 沿当前面走，opposite 查同一条边的另一方向。平台要统一遍历含义，同时明确边界和不支持的非流形情况。'],True),
 figure('l4-edit.svg','一次网格修改怎样做到可检查和可回退？','图中原版本保持可读，修改先进入独立候选；结构检查与质量验收分别完成，最后才决定发布或保留原状态。',[
 'Geogram 的显式 Mesh::copy 可用于研究初版复制，但平台另存的编号、标签和 CAD 关联仍需一起处理。先验证完整复制的正确性，再决定是否优化为写时复制。',
 '新增或删除实体后，要记录新旧编号和父子关系，按明确政策继承标签及几何来源，并使旧邻接或查找结构失效。质量判断与通过标准由约定的 L6 提供，L4 核对验收针对的就是准备发布的候选。'],True)],
 [row('l4-basics','网格基本信息与坐标','多个算法能定位同一版本的数据，并按相同单位解释空间位置。',
  point('create','建立共同网格时，记录网格编号、版本、单位、坐标类型与连接采用的编号宽度；不能默认所有规模都适合同一种索引类型。','create_mesh','D15 D02'),
  point('read','读取坐标和连接时，明确字段、范围、版本和使用期限；读取期间不能被另一项任务悄悄重排或释放。','read_surface_view release','D01 D15 D16')),
 row('l4-connectivity','表面、半边与四面体连接','算法能够遍历局部区域、跨边或跨面寻找邻居，并按共同约定解释单元。',
  point('surface','表面保存每个面使用的有序顶点，支持三角形或约定的四边形；邻接和半边访问要解释边界情况及跨到另一侧的含义。','read_surface_view build_halfedge_view','D16 D17'),
  point('tet','四面体保存四个顶点、四张面的邻居和区域。公共约定中局部面 i 是顶点 i 的对面；后端编号不同时必须转换并验证朝向。','read_tet_view','D18 D15 D21')),
 row('l4-attributes','属性与实体分组','算法附加的数值和壁面、区域等含义能够在修改和导出后继续使用。',
  point('attributes','每列附加数据说明名字、类型、属于点面还是体，以及缺失值和修改后的继承方式。尺寸数值可以作为属性保存，尺寸生成策略留给后续工作。','define_attribute read_attribute set_attribute','D20'),
  point('sets','边界组和区域组记录具体包含哪些实体。调用方能够创建和读取这些分组，并在网格变化后保留其含义。','create_entity_set read_entity_sets','D21 D20')),
 row('l4-association','网格与原几何的关联','移动网格点时能够找到正确的原模型、面或边，而不会约束到失效对象。',
  point('association','记录原几何版本、面边引用和必要参数；共享点在两张面上的参数可以不同，不能只留一套参数覆盖所有使用关系。','set_geometry_association get_geometry_association','D22 D07 D01')),
 row('l4-editing','修改内容与版本记录','调用方能够知道改了什么，失败时保留原版本，并追溯新实体来自哪里。',
  point('candidate','修改从指定原版本产生独立候选。算法完成写入后冻结候选，使后续检查针对一份确定的结果；初版可采用完整复制。','begin_edit finish_candidate','D23 D01'),
  point('patch','每次改动列出新增、删除和更新的实体；记录临时到正式编号、父子关系、标签继承和几何关联。无法确定的含义要列为未解决项，相关旧查询结构要失效。','apply_patch','D23 D20 D21 D22 D24')),
 row('l4-acceptance','结构检查与发布依据','下游只取得允许使用的新版本，原版本在仍被使用时继续有效。',
  point('structure','结构检查核对坐标、索引范围、连接、邻接、属性和几何关联是否自洽；需要报告问题实体。它不能替代单元质量验收。','validate_mesh_structure','D26 D23'),
  point('publish','发布时核对质量验收绑定的是这份准确候选、配置与版本；检查未通过时可以丢弃候选或留作诊断，已发布版本保持不变。','publish_candidate discard_candidate','D26 D23 D01')),
 row('l4-exchange','一般多面体的交换表达','需要交换特殊体单元的方向能够先约定格式，避免静默丢失面和方向。',
  point('polyhedron','一般多面体要说明每个面使用哪些点、每个体引用哪些面及其朝向。只有双方用小样例确认支持后才进行交换，不能由常见单元类型列表推断已支持任意切割结果。','read_polyhedron_view','D19 D21')),
 row('l4-io','网格读入、导出与完整性报告','接收方能够正确继续使用网格，并知道格式转换保留或丢失了什么。',
  point('load','外部网格转换为共同表示时，核对坐标、连接、单位和属性；报告不支持的单元及缺失数据，而不是只说明文件打开成功。','load_mesh create_mesh','D15 D16 D18 D20 D21 D22 D26'),
  point('export','导出时明确格式版本、单位、边界和区域标签及几何关联的保留范围。写出后需要回读核对，不能未经允许删除字段或改变单元含义。','export_mesh','D26 D15 D20 D21 D22'))],
 '重点研究 Geogram 的共同网格容器、显式复制和属性，以及 CGAL 的半边与属性访问。版本、稳定身份、标签传播和验收发布仍由平台补齐。',
 '数据定义与后端读写仍需用三角形、四边形和四面体样例验证。一般多面体先约定交换表达；本轮按既有要求暂不展开共享空间树。')

all_points=[p for s in SL for r in s['deliveries'] for p in r['points']]
mentioned={name for p in all_points for name in p['apis']}
data_mentioned={id for p in all_points for id in p['data_ids']}
assert mentioned==set(APIS),(set(APIS)-mentioned,mentioned-set(APIS))
assert data_mentioned==set(DATA),(set(DATA)-data_mentioned,data_mentioned-set(DATA))
for s in SL:
 s['apiNames']=sorted({a for r in s['deliveries'] for p in r['points'] for a in p['apis']})
 s['dataIds']=sorted({d for r in s['deliveries'] for p in r['points'] for d in p['data_ids']})
 assert len(s['figures'])==2
 assert set(s['refs'])<={r['id'] for r in B['sources']}
 assert all(len(p['text'])>=30 for r in s['deliveries'] for p in r['points'])

REQUIREMENTS=[
 dict(id='runtime',source='L1 报告第 2–6 节；原架构 2.1',requirement='线程与执行额度、临时内存、随机复现、进度取消、诊断和清理。',rows=['l1-run-settings','l1-capabilities','l1-execution','l1-memory','l1-random','l1-end'],status='已列入交付与接口约定；执行额度归还及随机状态恢复补充为明确契约。'),
 dict(id='numeric',source='12.01 纪要：精确几何谓词与鲁棒性；L2 报告第 2、6 节',requirement='方向与圆球判断、精度和容差、退化、局部坐标与构造后复检。',rows=['l2-predicates','l2-numeric'],status='纳入现有判断和求交的数值政策，不另造重复函数。'),
 dict(id='queries',source='12.01 纪要：三角形求交、空间索引和最近点；L2 报告第 3–6 节',requirement='三角形真实交集、候选、点集与表面最近查询、分类前提和索引有效期。',rows=['l2-intersection','l2-index','l2-nearest-surface','l2-nearest-points','l2-classification'],status='已列入本层交付；输入失败与合法空结果分别说明。'),
 dict(id='cad-structure',source='12.01 纪要：BRep、参数曲线；L3 报告第 3–4 节',requirement='模型、面、环、边的引用关系，边界顺序方向、面内参数及查询对象生命周期。',rows=['l3-references','l3-boundary','l3-evaluation'],status='复用已有内核；稳定编号、关系转换和有效期由平台约定。'),
 dict(id='cad-loop',source='12.01 纪要：复用 OCC，BRep 读入—简单修复—四面体最小闭环；L3 报告第 4–6、8 节',requirement='读入、检查与有限修复、真实面/有限边查询、边界离散、CAD 到公共数据的交接及保存。',rows=['l3-references','l3-nearest','l3-healing','l3-tessellation','l3-save'],status='基础层交付与生成方向衔接；不将边界三角化等同于体网格生成。'),
 dict(id='other-geometry',source='原架构 2.3；L3 报告第 7–8 节',requirement='三角模型适配、其他表示的能力边界，以及隔离、缓存与失败说明。',rows=['l3-triangle','l3-other'],status='三角模型目标已有草案；隐式、距离场、查询缓存及降级仍需进一步设计。'),
 dict(id='mesh',source='12.01 纪要：共享网格、半边及共同接口；L4 报告第 2–7 节',requirement='坐标、表面和体连接、半边、属性分组、几何关联、编号宽度与交换表达。',rows=['l4-basics','l4-connectivity','l4-attributes','l4-association','l4-exchange'],status='已列入当前交付；尺寸值可以存属性，尺寸生成策略仍按会议暂缓。'),
 dict(id='versions',source='原架构 2.4 与层间契约；L4 报告第 5、7–8 节',requirement='独立候选、类型化修改、身份和标签继承、失效管理、结构检查、验收发布与读写。',rows=['l4-editing','l4-acceptance','l4-io'],status='已列入当前交付；原报告表中未单列的读写完整性补成明确行。')]
AUDIT=dict(date='2026-12-08',basis=['12.01 会议纪要','四份 12.06 分层调研正文、图示与交付表','AI 原生网格生成架构第 2.1–2.4 节','现有公共接口和数据草案'],conclusion='在本轮已调研且未暂缓的范围内，已列 56 项公共接口和 30 组数据全部对应到交付说明，会议要求的当前基础能力没有发现未归类的交付项。完整平台职责仍有明确待研究部分，不能据此声称接口永久无遗漏或已经实现。',requirements=REQUIREMENTS,clarifications=['交付表补明实际执行与分块结果、随机状态、三角模型目标、网格读写和编号/失效规则。','执行额度归还通过现有 release/end_job 表达；随机状态导出恢复通过返回对象方法表达，不新增独立顶层函数。','数值局部化和构造复检、版本失效、标签继承等属于调用约定，按相关接口说明，不为每条规则另造接口。'],deferred=['共享空间树按用户既有范围暂不展开。','GPU、尺寸生成、自适应动态网格按会议或当前范围暂缓。','隐式/距离场、特征简化、几何缓存及失败降级保留待研究；不伪装成已选定和可运行接口。','写时复制、块布局、性能及硬件上的复现程度仍需原型与测量。','本轮执行接口支持独立计算块；跨任务依赖调度与 L7 的衔接还需通过原型明确。'],counts=dict(layers=len(SL),figures=sum(len(s['figures']) for s in SL),reused_figures=sum(f['reused'] for s in SL for f in s['figures']),delivery_rows=sum(len(s['deliveries']) for s in SL),explanation_points=len(all_points),public_interfaces=len(mentioned),data_groups=len(data_mentioned)),runtime_integration_completed=False)

B.update(edition='two-figures-one-table-v5',shortTitle='四层交付调研',title='L1–L4：怎样复用现有库，交付共同数据与服务',summary='每层用两张图和一张交付表说明组织、工作过程与交付要求；点击具体说明查看对应公共接口。',slides=SL,scopeNote=C['scope_note'],evidenceScope='图示和复用判断来自固定版本资料与源码。公共接口、组合通路和执行规则属于设计草案，尚未完成后端集成运行与工程验收。',audit=AUDIT)
B['pageAliases']={**{k:'l3' for k in ['load','parameters','surface','query','l3-scope','geometry-interfaces']},**{k:'l4' for k in ['read','halfedges','edit','attributes','volume','data','data-delivery','mesh-interfaces']},**{k:'l2' for k in ['intersections','precision']},**{k:'l1' for k in ['overview','runtime','cancel','coverage']}}
for item in B['downloads']:
 if item['url'].split('?')[0]=='downloads/workflow-guide-20261208.md':item['label']='两图一表正文与讲解稿 · MD'
if not any(d['url'].split('?')[0]=='downloads/delivery-review-20261208.md' for d in B['downloads']):B['downloads'].insert(1,dict(label='交付范围与完整性复核 · MD',url='downloads/delivery-review-20261208.md'))

def dump(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
dump(BP,B);dump(ASSETS/'foundation-catalog-20261208.json',C);dump(ASSETS/'delivery-review-20261208.json',AUDIT)
with (ASSETS/'foundation-interfaces-20261208.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['编号','公共接口草案','为什么调用','传入什么','得到什么','语义签名','修改与释放规则','错误规则','当前状态'])
 for a in C['interfaces']:w.writerow([a['id'],a['name'],a['reader']['purpose'],a['reader']['input'],a['reader']['output'],a['signature'],a['effects'],a['failures'],a['status']])

with (ASSETS/'foundation-data-20261208.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['编号','数据名称','保存了什么','下游怎样使用','字段定义','使用规则'])
 for d in C['data']:w.writerow([d['id'],d['name'],d['reader']['description'],d['reader']['usage'],'；'.join(x['name']+': '+x['meaning'] for x in d['fields']),'；'.join(d['rules'])])

base='https://chilazy01-blip.github.io/mesh-platform/'
guide=['# L1–L4 两图一表汇报','','每层依次阅读两张图和一张交付表。交付表保留“数据或服务—要说清楚的内容—对下游的价值”；点击说明查对应公共接口，接口名称不替代交付说明。','',B['evidenceScope'],'']
for s in SL:
 guide+=['## '+s['label']+' '+s['title'],'',s['takeaway'],'',s['intro'],'']
 for f in s['figures']:guide+=['### '+f['title'],'','!['+f['title']+']('+base+f['asset']+')','',f['guide'],'']+sum(([p,''] for p in f['reading']),[])
 guide+=['### 我们需要交付什么','','| 数据或服务 | 要说清楚的内容 | 对下游的价值 |','|---|---|---|']
 for r in s['deliveries']:
  texts=['['+p['text']+']('+base+'#catalog/'+B['id']+'/interfaces?delivery='+r['id']+'&point='+p['id']+')' for p in r['points']]
  guide+=['| '+r['name']+' | '+'<br><br>'.join(texts)+' | '+r['value']+' |']
 guide+=['',s['reuseNote'],'',s['statusNote'],'']
(ASSETS/'workflow-guide-20261208.md').write_text('\n'.join(guide).rstrip()+'\n')
review=['# 当前交付范围与完整性复核','',AUDIT['conclusion'],'','核对依据：'+'、'.join(AUDIT['basis'])+'。','']
for r in REQUIREMENTS:review+=['## '+r['requirement'],'','依据：'+r['source'],'','对应交付行：'+'、'.join(r['rows'])+'。','',r['status'],'']
review+=['## 本轮补明的内容','']+['- '+v for v in AUDIT['clarifications']]+['','## 暂缓或仍待研究','']+['- '+v for v in AUDIT['deferred']]+['','## 逐项交付、数据与接口对应','']
for s in SL:
 review+=['### '+s['label'],'']
 for r in s['deliveries']:
  apis=sorted({a for p in r['points'] for a in p['apis']});data=sorted({d for p in r['points'] for d in p['data_ids']})
  review+=['- '+r['name']+'：接口 '+ '、'.join('`'+a+'`' for a in apis)+'；数据 '+ '、'.join(data)+'。']
 review+=['']
review+=['条目覆盖只证明当前文档中的交付有对应，不代替真实模型的实现、验收或性能验证。','']
(ASSETS/'delivery-review-20261208.md').write_text('\n'.join(review))
print(json.dumps(AUDIT['counts'],ensure_ascii=False))
