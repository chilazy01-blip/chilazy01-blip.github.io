# 当前交付范围与完整性复核

在本轮已调研且未暂缓的范围内，已列 56 项公共接口和 30 组数据全部对应到交付说明，会议要求的当前基础能力没有发现未归类的交付项。完整平台职责仍有明确待研究部分，不能据此声称接口永久无遗漏或已经实现。

核对依据：12.01 会议纪要、四份 12.06 分层调研正文、图示与交付表、AI 原生网格生成架构第 2.1–2.4 节、现有公共接口和数据草案。

## 线程与执行额度、临时内存、随机复现、进度取消、诊断和清理。

依据：L1 报告第 2–6 节；原架构 2.1

对应交付行：l1-run-settings、l1-capabilities、l1-execution、l1-memory、l1-random、l1-end。

已列入交付与接口约定；执行额度归还及随机状态恢复补充为明确契约。

## 方向与圆球判断、精度和容差、退化、局部坐标与构造后复检。

依据：12.01 纪要：精确几何谓词与鲁棒性；L2 报告第 2、6 节

对应交付行：l2-predicates、l2-numeric。

纳入现有判断和求交的数值政策，不另造重复函数。

## 三角形真实交集、候选、点集与表面最近查询、分类前提和索引有效期。

依据：12.01 纪要：三角形求交、空间索引和最近点；L2 报告第 3–6 节

对应交付行：l2-intersection、l2-index、l2-nearest-surface、l2-nearest-points、l2-classification。

已列入本层交付；输入失败与合法空结果分别说明。

## 模型、面、环、边的引用关系，边界顺序方向、面内参数及查询对象生命周期。

依据：12.01 纪要：BRep、参数曲线；L3 报告第 3–4 节

对应交付行：l3-references、l3-boundary、l3-evaluation。

复用已有内核；稳定编号、关系转换和有效期由平台约定。

## 读入、检查与有限修复、真实面/有限边查询、边界离散、CAD 到公共数据的交接及保存。

依据：12.01 纪要：复用 OCC，BRep 读入—简单修复—四面体最小闭环；L3 报告第 4–6、8 节

对应交付行：l3-references、l3-nearest、l3-healing、l3-tessellation、l3-save。

基础层交付与生成方向衔接；不将边界三角化等同于体网格生成。

## 三角模型适配、其他表示的能力边界，以及隔离、缓存与失败说明。

依据：原架构 2.3；L3 报告第 7–8 节

对应交付行：l3-triangle、l3-other。

三角模型目标已有草案；隐式、距离场、查询缓存及降级仍需进一步设计。

## 坐标、表面和体连接、半边、属性分组、几何关联、编号宽度与交换表达。

依据：12.01 纪要：共享网格、半边及共同接口；L4 报告第 2–7 节

对应交付行：l4-basics、l4-connectivity、l4-attributes、l4-association、l4-exchange。

已列入当前交付；尺寸值可以存属性，尺寸生成策略仍按会议暂缓。

## 独立候选、类型化修改、身份和标签继承、失效管理、结构检查、验收发布与读写。

依据：原架构 2.4 与层间契约；L4 报告第 5、7–8 节

对应交付行：l4-editing、l4-acceptance、l4-io。

已列入当前交付；原报告表中未单列的读写完整性补成明确行。

## 本轮补明的内容

- 交付表补明实际执行与分块结果、随机状态、三角模型目标、网格读写和编号/失效规则。
- 执行额度归还通过现有 release/end_job 表达；随机状态导出恢复通过返回对象方法表达，不新增独立顶层函数。
- 数值局部化和构造复检、版本失效、标签继承等属于调用约定，按相关接口说明，不为每条规则另造接口。

## 暂缓或仍待研究

- 共享空间树按用户既有范围暂不展开。
- GPU、尺寸生成、自适应动态网格按会议或当前范围暂缓。
- 隐式/距离场、特征简化、几何缓存及失败降级保留待研究；不伪装成已选定和可运行接口。
- 写时复制、块布局、性能及硬件上的复现程度仍需原型与测量。
- 本轮执行接口支持独立计算块；跨任务依赖调度与 L7 的衔接还需通过原型明确。

## 逐项交付、数据与接口对应

### L1

- 本次运行条件：接口 `create_job`、`get_job_status`；数据 D02、D04、D05。
- 后端能力说明：接口 `get_backend_capabilities`；数据 D03。
- 实际执行额度与分块结果：接口 `acquire_execution_resources`、`end_job`、`parallel_for_blocks`、`release`；数据 D01、D04、D05、D28。
- 临时内存及对象的使用期限：接口 `create_scratch`、`end_job`、`release`；数据 D01、D05、D29。
- 怎样重现随机取样和并行计算结果：接口 `create_job`、`get_random_stream`、`parallel_for_blocks`；数据 D02、D04、D30。
- 取消结果、运行诊断与结束记录：接口 `end_job`、`get_diagnostics`、`get_job_status`、`request_cancel`；数据 D04、D05、D28。

### L2

- 定向、圆内与球内判断：接口 `incircle`、`insphere`、`orient2d`、`orient3d`；数据 D02、D27。
- 三角形的真实交集：接口 `intersect_triangles`；数据 D02、D05、D27。
- 可复用的空间查找结构：接口 `build_spatial_index`、`intersect_triangles`、`query_candidates`、`release`；数据 D01、D24、D27。
- 整个三角表面的最近位置：接口 `nearest_on_surface`；数据 D02、D09、D24。
- 离散点集的最近邻：接口 `knn_points`；数据 D02、D24。
- 封闭三角边界的内外分类：接口 `classify_points`；数据 D05、D10。
- 数值保证、容差与构造结果的说明：接口 `incircle`、`insphere`、`intersect_triangles`、`orient2d`、`orient3d`；数据 D02、D27。

### L3

- 模型与实体引用：接口 `get_geometry_metadata`、`get_topology`、`heal_geometry`、`load_geometry`；数据 D01、D06、D07、D11、D13。
- 边界访问：接口 `evaluate_edge`、`get_topology`；数据 D07、D08、D22。
- 几何求值：接口 `classify_uv`、`evaluate_edge`、`evaluate_face`；数据 D02、D07、D08、D10。
- 最近点与分类：接口 `classify_solid`、`classify_uv`、`closest_on_edge`、`project_on_face`；数据 D05、D09、D10、D31。
- 检查与有限修复：接口 `heal_geometry`、`inspect_geometry`；数据 D01、D05、D12、D13。
- 离散结果与 L4 的交接：接口 `tessellate_boundary`；数据 D05、D14、D15、D16、D22。
- 模型保存：接口 `get_backend_capabilities`、`save_geometry`；数据 D03、D06、D26。
- 三角模型的查询目标：接口 `nearest_on_geometry`、`register_triangle_geometry`；数据 D05、D09、D15、D16、D31。
- 其他表示与后端运行规则：接口 `create_job`、`get_backend_capabilities`、`get_diagnostics`、`heal_geometry`、`request_cancel`；数据 D03、D04、D05、D13、D31。

### L4

- 网格基本信息与坐标：接口 `create_mesh`、`read_surface_view`、`release`；数据 D01、D02、D15、D16。
- 表面、半边与四面体连接：接口 `build_halfedge_view`、`read_surface_view`、`read_tet_view`；数据 D15、D16、D17、D18、D21。
- 属性与实体分组：接口 `create_entity_set`、`define_attribute`、`read_attribute`、`read_entity_sets`、`set_attribute`；数据 D20、D21。
- 网格与原几何的关联：接口 `get_geometry_association`、`set_geometry_association`；数据 D01、D07、D22。
- 修改内容与版本记录：接口 `apply_patch`、`begin_edit`、`finish_candidate`；数据 D01、D20、D21、D22、D23、D24。
- 结构检查与发布依据：接口 `discard_candidate`、`publish_candidate`、`validate_mesh_structure`；数据 D01、D23、D26。
- 一般多面体的交换表达：接口 `read_polyhedron_view`；数据 D19、D21。
- 网格读入、导出与完整性报告：接口 `create_mesh`、`export_mesh`、`load_mesh`；数据 D15、D16、D18、D20、D21、D22、D26。

条目覆盖只证明当前文档中的交付有对应，不代替真实模型的实现、验收或性能验证。
