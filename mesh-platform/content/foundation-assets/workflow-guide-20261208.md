# L1–L4 两图一表汇报

每层依次阅读两张图和一张交付表。交付表保留“数据或服务—要说清楚的内容—对下游的价值”；点击说明查对应公共接口，接口名称不替代交付说明。

图示和复用判断来自固定版本资料与源码。公共接口、组合通路和执行规则属于设计草案，尚未完成后端集成运行与工程验收。

## L1 一次计算怎样取得资源、执行并正确结束？

L1 交付可控的运行条件和可复查的结束结果，让计算知道实际能用多少资源、临时数据何时失效，以及哪些输出仍然有效。

以一批表面距离查询为例：L2 负责算出几何答案，L1 负责让它在允许的线程、内存和停止条件下运行。

### 一次批量计算怎样经过 L1？

![一次批量计算怎样经过 L1？](https://chilazy01-blip.github.io/mesh-platform/assets/reports/2026-12-08-layers/l1-run.svg?v=3126822949e3)

沿图从上到下看资源申请、运行方式、分块计算和资源归还；两侧同时说明资源不足与失败时怎样交代。

图中的“运行方式”由具体后端能力决定。Geogram 提供并行循环和进程级运行配置，OCCT 提供线程池与临时分配器；它们本身没有替平台完成统一的任务额度管理。

平台要把“申请了多少”与“实际取得多少”分开，固定每个工作块的输入输出范围。SMLib 的独立进程通路是本轮考虑的接入方案，具体操作的并发能力仍需验证。

### 提出停止之后，什么时候才算真正结束？

![提出停止之后，什么时候才算真正结束？](https://chilazy01-blip.github.io/mesh-platform/assets/reports/2026-12-08-layers/l1-cancel.svg?v=b605a9f5bcb5)

图中的“已请求停止”和“已取消”是两个不同状态。只有计算退出并完成约定清理后，平台才可以给出最终结论。

OCCT 的进度回调和 Geogram 的部分进度机制可用于协作检查取消，实际算法仍须经过这些检查点。不能因为平台保存了一个取消标志，就报告后端已经停止。

结束任务时先确认输出的有效范围，再归还本任务资源。已经移交给下游的网格继续有效；同进程里其他任务仍在使用的服务也不能被一并清理。

### 我们需要交付什么

| 数据或服务 | 要说清楚的内容 | 对下游的价值 |
|---|---|---|
| 本次运行条件 | [每次工作有自己的任务编号，并记录线程需求、停止时间、内存目标和随机种子。平台还要说明哪些限制能严格执行，哪些只能观测或尽力满足。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-run-settings&point=settings)<br><br>[任务状态要说明当前阶段、是否还在运行以及是否已经真正结束；无法估计进度时直接说明未知。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-run-settings&point=state) | 算法和后续诊断能够知道这次计算按什么条件执行，复查时有明确依据。 |
| 后端能力说明 | [每个后端分别说明支持的操作、配置是否影响整个进程、能否并发、报告进度或响应取消；未经验证的能力不能被写成已经支持。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-capabilities&point=capabilities) | 调用方能够选择实际支持的执行方式，并在不支持时及时停止或调整要求。 |
| 实际执行额度与分块结果 | [算法提出线程需求后，取得的是这次实际授予的额度。请求 4 个线程但只授予 2 个时，两者都要记录，算法按实际额度运行。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-execution&point=grant)<br><br>[互不冲突的计算按固定编号分块；每块只写自己的输出范围。结果要说明逐块成功或失败、整批是否完整以及怎样合并。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-execution&point=blocks)<br><br>[执行额度在所属计算真正退出后才能归还或重新分配；调用方可结束本次持有，任务结束时也要统一检查仍未归还的资源。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-execution&point=return) | 多个算法能够共同使用机器资源，每块结果也能正确对应到原输入。 |
| 临时内存及对象的使用期限 | [临时区要说明归哪个任务使用、怎样申请空间、何时整批重置以及是否保留容量。重置以后，原来的临时引用不再有效。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-memory&point=scratch)<br><br>[读取数组或持有模型时，要明确结束本次使用。仍有其他使用者的数据继续有效；任务结束也不能误删已经移交的输出。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-memory&point=ownership) | 算法能够复用临时容量，同时避免读取已经重置或释放的数据。 |
| 怎样重现随机取样和并行计算结果 | [随机序列跟随固定工作块而不是执行线程。需要复查时保存种子、生成方式、版本和状态，并约定怎样导出、恢复状态。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-random&point=streams)<br><br>[固定随机种子之外，还要约定分块和结果合并顺序。跨硬件或版本是否逐位一致，需要单独声明和验证。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-random&point=reduction) | 更换执行线程以后仍能复查同一工作块的取样过程，并清楚复现保证的范围。 |
| 取消结果、运行诊断与结束记录 | [用户提出停止时先报告请求已收到；计算退出后再报告实际终态。100 项中只有 97 项有效时，要指出成功和失败的具体输入范围。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-end&point=cancel)<br><br>[最终记录包含实际退出原因、后端原始状态、问题位置，以及耗时和内存统计能覆盖的范围；清理失败或未知项也要保留。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l1-end&point=diagnostics) | 调用方能够判断哪些结果可以继续使用，并定位失败原因或重新执行。 |

复用 Geogram 的并行、进度与日志设施，OCCT 的线程池和临时分配器，以及 CGAL 的独立随机状态作为参照；统一任务额度、拥有关系和结束规则由平台补齐。

这些是运行服务的接口草案。GPU 执行尚未纳入本轮；并发、硬限制、取消和状态恢复需要通过小样例确认。

## L2 算法提出一个几何问题，基础层怎样给出可靠答案？

L2 提供共同的几何判断、三角形求交和空间查询，并把结果的含义、来源版本及失败原因一起交给调用算法。

例如算法准备改动几块三角形，需要先判断位置关系，再检查交集。空间查找可以减少计算量，最终怎样切割或修改仍由算法决定。

### L2 怎样组织判断、求交和查找这些能力？

![L2 怎样组织判断、求交和查找这些能力？](https://chilazy01-blip.github.io/mesh-platform/assets/reports/2026-12-08-layers/l2-services.svg?v=cb415fec21b0)

先看共同输入，再按具体问题进入相应计算。三条分支可以组合使用，但每种结果的含义都要分别说明。

CGAL 通过配套的几何类型、数值计算组合及各类计算组件提供能力；Geogram 的谓词和表面查找工具可以围绕其 Mesh 数据工作。平台需要选择和适配这些组件，并不是直接接入一个已经统一好的基础层。

有顺序的点用于方向或圆球内外判断；三角形求交返回真实几何；空间结构用于筛选或相应的最近点查询。点集查询和三角表面查询采用不同目标。

### 一次三角形相交检查怎样完成？

![一次三角形相交检查怎样完成？](https://chilazy01-blip.github.io/mesh-platform/assets/reports/2026-12-08-layers/l2-intersect.svg?v=918a37b97734)

沿图区分输入检查、候选筛选和真实求交，最后看调用算法究竟能拿到什么答案。

包围盒重叠只能形成候选。Geogram 有返回盒候选的入口；CGAL 的 all_intersected_primitives 已经返回真实相交的图元编号，不能按名称把它误写成仅检测包围盒。

真实交集可能为空、点、线段或共面重合区域。正常共边接触是否构成冲突由调用算法结合网格关系决定；无效输入和求解失败要与空交集分开。

### 我们需要交付什么

| 数据或服务 | 要说清楚的内容 | 对下游的价值 |
|---|---|---|
| 定向、圆内与球内判断 | [说明点必须按什么顺序提供，以及返回的正、零、负分别表示哪一侧或共线共面。交换基准点可能改变符号，因此顺序属于约定。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-predicates&point=orientation)<br><br>[判断点相对圆或球的位置时，也要保留基准点的顺序，并解释圆球内部、边界和外部怎样对应返回结果。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-predicates&point=circle-sphere) | 生成算法能够依据一致的方向和边界含义作出选择。 |
| 三角形的真实交集 | [结果要区分没有交集、点、线段和重合区域，并保留对应的三角形编号、来源版本及可用的交集坐标。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-intersection&point=geometry)<br><br>[退化三角形、无效坐标和过期引用应给出输入问题。是否允许降维求交要明确约定，不能把计算失败当成不相交。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-intersection&point=invalid) | 切割或冲突判断能够根据具体接触形状继续处理。 |
| 可复用的空间查找结构 | [建立查找结构时，记录来源点集或三角表面的版本、支持的查询类型和编号关系；不得悄悄重排公共编号或破坏属性对应。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-index&point=build)<br><br>[候选查询要说明返回的是可能相关的面，还是已完成真实求交的命中。若只是候选，调用方还需要继续计算真实交集。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-index&point=candidates)<br><br>[来源坐标或连接改变后，旧结构必须更新、重建或被明确拒绝使用；不再使用时，结束对查找结构及来源数据的持有。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-index&point=invalidation) | 大规模查询能够减少重复检查，同时保证查找的仍是正确版本的数据。 |
| 整个三角表面的最近位置 | [最近位置可以落在三角形内部或边的中间。结果要带所属三角形、距离和来源版本，并明确距离是否已经开平方。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-nearest-surface&point=nearest) | 算法移动点后能够找到表面上的位置，避免误用最近顶点。 |
| 离散点集的最近邻 | [明确搜索的是一组已有点，并说明要取多少个邻居。返回点编号和距离，这个结果不代表整个三角表面的最近位置。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-nearest-points&point=points) | 需要从已有点中选邻居的算法能够得到正确的点编号和距离。 |
| 封闭三角边界的内外分类 | [分类前说明边界必须满足的闭合等条件。结果包含内部、边界、外部，也允许明确报告前提不足或无法可靠判断。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-classification&point=inside) | 调用方能够依据可信的区域分类处理约束和材料区域。 |
| 数值保证、容差与构造结果的说明 | [精确判断、工程容差和退化时的约定分别说明；符号扰动可以为算法打破平局，但不能用来证明原几何没有共面。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-numeric&point=precision)<br><br>[使用精确判断不自动保证新交点坐标也精确。需要说明构造精度、局部坐标转换和必要的构造后复检，由约定的判断继续确认新结果。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l2-numeric&point=construction) | 算法能够知道答案可靠到什么程度，并按一致规则使用新构造的几何数据。 |

重点复用 CGAL 的几何计算组合、求交与空间查询，以及 Geogram 的谓词和表面查找。共同结果、实体来源、数值约定和索引失效规则由平台统一。

当前已列能力有资料与源码依据，结果类型、退化、索引有效性和工程规模仍需运行验证。原型实现和性能比较尚未完成。

## L3 不同表示的模型，怎样成为算法可以查询的几何对象？

L3 保留模型、真实边界和来源版本，把不同后端接成含义明确的几何查询服务；CAD 是当前重点通路。

算法移动一个表面点时，需要知道它原来受哪张面或哪条边约束，再请求有效位置。输入既可能是 CAD，也可能是三角表面。

### L3 按模型的表示选择查询通路

![L3 按模型的表示选择查询通路](https://chilazy01-blip.github.io/mesh-platform/assets/reports/2026-12-08-layers/l3-query.svg?v=f7a1c8427374)

从上方的同一个最近点需求进入，分别看 CAD 和三角表面怎样处理，再看两条通路共同交回什么。

CAD 面关联支撑曲面以及外轮廓、孔洞等真实边界。OCCT 的形状对象和几何访问工具、SMLib 的模型与面边界接口，都可用于保留这些关系。

三角表面由 L4 保存坐标与连接，L2 计算表面最近点。L3 还要登记查询目标、固定来源版本并解释返回结果；CAD 的曲面参数不能强行套到所有三角模型上。

### L3 怎样把一个 CAD 文件变成可查询的模型？

![L3 怎样把一个 CAD 文件变成可查询的模型？](https://chilazy01-blip.github.io/mesh-platform/assets/reports/2026-12-08-layers/l3-load.svg?v=4b2c28ed9a1a)

沿图依次看文件读取、几何对象、检查修复、平台编号以及对外查询；两侧表示不能继续当成有效模型的情况。

OCCT 的 STEP 读入还包括根对象转换，得到形状后才能继续检查与访问。TopoDS 一组形状对象保存面边等关系，BRep_Tool 用于访问相关曲线、曲面和参数；SMLib 提供另一套模型与边界访问形式。

修复需要受控副本、允许的改动范围、新旧实体对应和复查结果。后续离散时还要转换坐标、面方向及局部编号，保留共享边和原几何来源，才能交给 L4。

### 我们需要交付什么

| 数据或服务 | 要说清楚的内容 | 对下游的价值 |
|---|---|---|
| 模型与实体引用 | [文件读入后交出可以继续使用的模型编号与版本，同时说明单位、来源、读取和转换是否完整；部分失败要保留具体对象。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-references&point=load)<br><br>[面和边通过所属模型定位。修复改变实体后，给出能够确认的新旧对应；无法对应时标明旧引用失效，不能悄悄指向另一个对象。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-references&point=entities) | 查询目标明确；模型变更后不会把旧编号误当成新模型使用。 |
| 边界访问 | [需要区分一张面的外轮廓和孔洞，并按顺序读取组成每圈边界的边及其使用方向。一般的全部边枚举不能代替这种有顺序的访问。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-boundary&point=order)<br><br>[同一条空间边在不同面上可以有不同的二维参数曲线。共享边、周期接缝和面方向要保留各次使用关系，不能仅按坐标合并。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-boundary&point=parameters) | 沿边布点时有正确顺序；保护孔洞与接缝时知道不能跨过哪里。 |
| 几何求值 | [沿边布点时，根据有限参数范围取得三维位置，并按需要取得沿边前进的切向；参数范围不能默认都是 0 到 1。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-evaluation&point=edge)<br><br>[面上的 U、V 是二维参数地址。给定地址后取得位置，按需请求导数或垂直于面的法向，并说明真实边界、朝向和无效字段。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-evaluation&point=face) | 算法能够在原曲线或曲面上定位和取方向，避免只凭离散点猜测位置。 |
| 最近点与分类 | [明确查询的是整张支撑曲面还是带边界的真实面。带孔面上的答案必须按所选目标解释，并报告命中位置、距离和可取得的面边信息。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-nearest&point=face-nearest)<br><br>[受一条 CAD 边约束的点，要在有限边段上寻找最近位置。结果允许命中端点，不能落到曲线的延长线上。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-nearest&point=edge-nearest)<br><br>[判断 CAD 体内外时，声明目标体和分类前提，并返回逐点状态；这与三角边界分类是两种后端通路。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-nearest&point=solid) | 算法能够选择正确的几何约束，并区分面外、无解和计算失败。 |
| 检查与有限修复 | [检查报告列出实际检查了什么、哪些面边存在问题，以及哪些条件仍未满足。没有执行的检查不能标为通过。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-healing&point=inspect)<br><br>[只在允许范围内修复副本，保留原模型；记录启用的修复、改动实体、新旧对应和未解决问题，变化量未知时如实说明。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-healing&point=heal) | 后续算法知道拿到的模型是否适合使用，也能了解修复改变了什么。 |
| 离散结果与 L4 的交接 | [调用已有内核三角化后，转换出公共坐标、连接和原几何关联；核对位置变换、面方向、局部到公共编号，以及共享边和接缝参数。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-tessellation&point=mesh)<br><br>[转换报告说明离散误差参数、失败面、未解决的对应和输出完整程度。无法确认完整的结果不能被登记成已经完整的边界。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-tessellation&point=report) | 下游能够读取正确连接的初始三角边界，并能追查它来自哪张 CAD 面或边。 |
| 模型保存 | [只向已声明支持的格式保存，保留来源版本、单位和转换记录；是否能够无损写回，需要通过回读核对。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-save&point=save) | 接收方能够知道模型写成了什么格式，保留和丢失了哪些内容。 |
| 三角模型的查询目标 | [把确定版本的三角表面登记成几何目标，记录哪些面片属于查询范围；原网格产生新版本时，旧目标不能自动换绑。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-triangle&point=register)<br><br>[对登记的几何目标请求最近位置时，L3 选择适合的通路，并说明返回了哪些字段；没有曲面参数或稳定关联时，明确标记不可用。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-triangle&point=query) | 相同的上层查询能够指向正确模型，同时保留各类表示的能力差异。 |
| 其他表示与后端运行规则 | [隐式模型、距离场及更广的脏几何处理尚未确定完整后端和公共接口。现有服务先明确支持范围，不把 CAD 或三角通路当成所有表示都已覆盖。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-other&point=other)<br><br>[省略很小的几何特征，或在逻辑上把多张面看成一个区域等简化功能，本轮还没有确定完整通路。允许的简单修复范围需要先声明，不能因为有修复入口就声称这些能力全部可用。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-other&point=simplification)<br><br>[每种后端分别规定是否需要进程隔离、何时超时以及模型修改后哪些查询结果失效。缓存和降级规则仍需细化；改变表示继续计算时必须经过允许并留下记录。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l3-other&point=runtime) | 调用方能识别本轮能力边界，遇到不支持或失败时取得真实说明。 |

CAD 通路重点研究 OCCT 和 SMLib 的公开接口；三角通路衔接 L4 与 L2。平台补齐模型编号、边界解释、能力说明、版本和结果适配。

SMLib 本轮核对的原生文件入口读取 .smb，不能承诺与 OCCT STEP 格式等价。完整内核取得与授权条件仍需确认；隐式表示、查询缓存和失败降级仍有未完成设计。

## L4 各算法怎样共同读取网格，并保存可以检查的修改？

L4 交付共同使用的坐标、连接、属性和版本，让算法能找到局部对象，修改后仍能保留它们的身份与含义。

先看四个点怎样组成两个相邻三角形，再看一次修改怎样保留原版本、经过检查并成为新版本。

### 坐标、连接和相邻关系分别保存什么？

![坐标、连接和相邻关系分别保存什么？](https://chilazy01-blip.github.io/mesh-platform/assets/reports/2026-12-08-layers/l4-data.svg?v=39e15211f858)

左侧两个三角形对应右侧的坐标、连接和邻接说明。同一顶点编号被多张面引用，因此移动一个点可能同时影响多张面。

Geogram 的 Mesh 把顶点、面、面角点、体单元与属性分组组织在一起；算法围绕同一份网格读取。面角点指“某张面使用某个点”的一次关系，可保存这次使用对应的面内参数。

CGAL Surface_mesh 提供半边和属性访问参照：next 沿当前面走，opposite 查同一条边的另一方向。平台要统一遍历含义，同时明确边界和不支持的非流形情况。

### 一次网格修改怎样做到可检查和可回退？

![一次网格修改怎样做到可检查和可回退？](https://chilazy01-blip.github.io/mesh-platform/assets/reports/2026-12-08-layers/l4-edit.svg?v=680b2d857b0e)

图中原版本保持可读，修改先进入独立候选；结构检查与质量验收分别完成，最后才决定发布或保留原状态。

Geogram 的显式 Mesh::copy 可用于研究初版复制，但平台另存的编号、标签和 CAD 关联仍需一起处理。先验证完整复制的正确性，再决定是否优化为写时复制。

新增或删除实体后，要记录新旧编号和父子关系，按明确政策继承标签及几何来源，并使旧邻接或查找结构失效。质量判断与通过标准由约定的 L6 提供，L4 核对验收针对的就是准备发布的候选。

### 我们需要交付什么

| 数据或服务 | 要说清楚的内容 | 对下游的价值 |
|---|---|---|
| 网格基本信息与坐标 | [建立共同网格时，记录网格编号、版本、单位、坐标类型与连接采用的编号宽度；不能默认所有规模都适合同一种索引类型。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-basics&point=create)<br><br>[读取坐标和连接时，明确字段、范围、版本和使用期限；读取期间不能被另一项任务悄悄重排或释放。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-basics&point=read) | 多个算法能定位同一版本的数据，并按相同单位解释空间位置。 |
| 表面、半边与四面体连接 | [表面保存每个面使用的有序顶点，支持三角形或约定的四边形；邻接和半边访问要解释边界情况及跨到另一侧的含义。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-connectivity&point=surface)<br><br>[四面体保存四个顶点、四张面的邻居和区域。公共约定中局部面 i 是顶点 i 的对面；后端编号不同时必须转换并验证朝向。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-connectivity&point=tet) | 算法能够遍历局部区域、跨边或跨面寻找邻居，并按共同约定解释单元。 |
| 属性与实体分组 | [每列附加数据说明名字、类型、属于点面还是体，以及缺失值和修改后的继承方式。尺寸数值可以作为属性保存，尺寸生成策略留给后续工作。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-attributes&point=attributes)<br><br>[边界组和区域组记录具体包含哪些实体。调用方能够创建和读取这些分组，并在网格变化后保留其含义。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-attributes&point=sets) | 算法附加的数值和壁面、区域等含义能够在修改和导出后继续使用。 |
| 网格与原几何的关联 | [记录原几何版本、面边引用和必要参数；共享点在两张面上的参数可以不同，不能只留一套参数覆盖所有使用关系。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-association&point=association) | 移动网格点时能够找到正确的原模型、面或边，而不会约束到失效对象。 |
| 修改内容与版本记录 | [修改从指定原版本产生独立候选。算法完成写入后冻结候选，使后续检查针对一份确定的结果；初版可采用完整复制。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-editing&point=candidate)<br><br>[每次改动列出新增、删除和更新的实体；记录临时到正式编号、父子关系、标签继承和几何关联。无法确定的含义要列为未解决项，相关旧查询结构要失效。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-editing&point=patch) | 调用方能够知道改了什么，失败时保留原版本，并追溯新实体来自哪里。 |
| 结构检查与发布依据 | [结构检查核对坐标、索引范围、连接、邻接、属性和几何关联是否自洽；需要报告问题实体。它不能替代单元质量验收。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-acceptance&point=structure)<br><br>[发布时核对质量验收绑定的是这份准确候选、配置与版本；检查未通过时可以丢弃候选或留作诊断，已发布版本保持不变。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-acceptance&point=publish) | 下游只取得允许使用的新版本，原版本在仍被使用时继续有效。 |
| 一般多面体的交换表达 | [一般多面体要说明每个面使用哪些点、每个体引用哪些面及其朝向。只有双方用小样例确认支持后才进行交换，不能由常见单元类型列表推断已支持任意切割结果。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-exchange&point=polyhedron) | 需要交换特殊体单元的方向能够先约定格式，避免静默丢失面和方向。 |
| 网格读入、导出与完整性报告 | [外部网格转换为共同表示时，核对坐标、连接、单位和属性；报告不支持的单元及缺失数据，而不是只说明文件打开成功。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-io&point=load)<br><br>[导出时明确格式版本、单位、边界和区域标签及几何关联的保留范围。写出后需要回读核对，不能未经允许删除字段或改变单元含义。](https://chilazy01-blip.github.io/mesh-platform/#catalog/2026-12-08/interfaces?delivery=l4-io&point=export) | 接收方能够正确继续使用网格，并知道格式转换保留或丢失了什么。 |

重点研究 Geogram 的共同网格容器、显式复制和属性，以及 CGAL 的半边与属性访问。版本、稳定身份、标签传播和验收发布仍由平台补齐。

数据定义与后端读写仍需用三角形、四边形和四面体样例验证。一般多面体先约定交换表达；本轮按既有要求暂不展开共享空间树。
