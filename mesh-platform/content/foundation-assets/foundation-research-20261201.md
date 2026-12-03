# AI 原生网格平台：L1–L4 基础层架构与公共接口调研报告

**面向：王沈杰与网格平台项目组**  
**依据：2026 年 12 月 1 日会议纪要；资料核对日期：2026 年 12 月 1 日**  
**调研对象：CGAL、Geogram、OCCT、SMLib / USD BRep**  
**文档状态：架构调研与接口草案 v0.1，供讨论和实现验证使用**

## 阅读导航

这份报告回答三个问题：这些库内部怎样组织数据与功能；它们分别能支撑我们 L1–L4 的哪些部分；沈杰需要交付哪些数据和接口，才能让各网格生成方向开始工作。

- **先掌握结论：**阅读第 1–3 章，理解责任边界和四个项目的分工。
- **理解开源架构：**阅读第 4–7 章，结合四张架构图和真实 API 看设计依据。
- **准备定接口：**重点阅读第 8–11 章，其中列出数据契约、接口输入输出和三条协作流程。
- **准备下次汇报：**使用第 13 章的汇报提纲和待确认问题；第 12 章用于安排原型验证。

文中“**已核实**”指官方文档或固定版本源码支持的事实；“**建议**”指据此提出的平台设计；“**待验证**”指尚需编译、模型测试或团队确认的事项。接口章节中的平台函数名均为本报告提出的草案，不能当作第三方库已有 API。

## 1. 先明确这次调研要得出什么

### 1.1 最重要的结论

**基础层的交付物，应是一套可供算法直接使用的几何、网格与公共计算服务，加上清楚的数据生命周期约定。**“接入几个库”只是实现手段；真正需要解决的是：大家读写同一份什么数据、怎样查询几何、谁可以修改、结果如何传递、出错时如何定位。

四个项目提供的内容具有互补性。CGAL 重点参考几何谓词、求交与查询，以及表面半边结构；Geogram 重点参考共享网格与属性组织；OCCT 重点承担 CAD 读入、几何拓扑访问、修复和表面离散；SMLib 提供另一种 CAD 内核结构与 API 设计，可用于检验适配层是否过度绑定 OCCT。[C1][] [C5][] [G1][] [G3][] [O1][] [S1][]

**建议的第一轮组合是：OCCT 作为 CAD 主试验后端，Geogram 作为离散网格存储的重点候选，CGAL 按包验证谓词、求交和查询，SMLib 作为第二 CAD 后端对照。**这是一条原型验证路线，尚未完成四库集成，也没有足以作性能排名的实测数据。是否最终采用 Geogram 作为主存储，需要看稳定 ID、编辑操作、体网格与 P6 多面体需求的验证结果。

### 1.2 新会议明确了沈杰的职责

以下内容来自 [12-01 会议纪要][M1]，是本报告的任务依据。原有九层架构用于组织技术问题；会议没有逐项批准其所有实现细节。

| 会议中的要求 | 沈杰应形成的交付物 | 与其他人的边界 |
|---|---|---|
| 负责 BRep、半边、参数曲线等基础表示；调用已有 CAD 内核 | CAD 统一访问接口、离散网格数据结构、几何关联规则 | 不自行开发 CAD 建模内核 |
| 三角形求交要负责；曲线求交不负责 | 三角形相交契约、实现封装与退化案例验证 | 不研究新的 CAD 曲线求交算法 |
| 复用 AABB/BVH/KD 树与最近点投影 | 统一查询接口、索引构建与失效管理 | 不要求重写现有成熟索引算法 |
| 关注精确谓词、规模、鲁棒性与工程性 | 明确的数值语义、资源预算、错误与基准记录 | 算法方向仍负责其生成策略与质量提升 |
| 公用接口、八叉树等放在基础层 | 共享八叉树结构、查询与三角形关联基础设施 | 晋峰负责背景网格与几何的切割、转换和生成逻辑 |
| 与子晴搭建 CAD 到三角形基础 pipeline | CAD 表面离散、基础检查、数据交付 | 三角形重生成、细化和四面体生成由子晴推进 |

**最小闭环已经明确为：BRep 读入 → 简单几何修复 → 四面体生成。**因此，若旧材料将几何修复全部排除，或将网格结构全部归到其他方向，本轮应按新纪要调整：沈杰负责调用已有内核完成受控修复，以及共享网格结构和接口；仍然不承担从零开发 CAD 修复内核或全部生成算法。[M1]

### 1.3 第一阶段做什么，暂缓什么

当前对接 P1 三角形、P2 四边形、P3 四面体和提前进行的 P6 笛卡尔方向。共享接口应覆盖这些方向，但实现顺序以最小闭环优先。[M1]

| 近期必须明确 | 近期可先简化 | 按会议暂缓 |
|---|---|---|
| CAD 与网格的表示、单位、容差、边界关联 | 候选网格可先采用完整复制或检查点 | 边界层、各向异性、尺寸场 |
| 读入、查询、有限修复、三角形求交 | 空间索引可先整体重建 | 自适应增量动态网格完整框架 |
| 表面/四面体结构、半边视图、属性与版本 | CPU 优先，后端能力逐项声明 | 一般六面体生成 |
| P6 共用八叉树的数据契约 | P6 切割多面体先做最小交换样例 | 分布式网格和完整 GPU 执行并非本次会议要求 |

共享八叉树仍在近期范围内；会议暂缓的是完整的自适应动态网格方向。二者不能因都涉及八叉树而混为一谈。

## 2. 在比较架构前，需要分清的几种对象

### 2.1 CAD BRep、表面三角网格、体网格各保存什么

以一个带圆孔的实体零件为例：

| 表示 | 保存的内容 | 能回答的问题 |
|---|---|---|
| CAD BRep | 面、边、顶点及连接关系；面关联参数曲面，边关联曲线，裁剪环限定有效区域 | 圆孔属于哪个面？某个 UV 点对应哪里？该点是否在面的孔洞里？ |
| 表面离散网格 | 顶点坐标、三角形/四边形连接、面朝向、边界标签，以及到 CAD 的关联 | 这个三角形的邻居是谁？哪个 CAD 面约束它？是否出现裂缝？ |
| 体网格 | 四面体或其他单元的连接、单元邻接、边界面、区域标签 | 某单元有哪些邻居？体积是否为正？哪个边界面属于入口？ |

BRep 是一种边界表示方法，不能等同于某一种文件格式。STEP、OCCT 原生 `.brep`、SMLib 原生 `.smb` 的格式和读入接口不同；平台必须明确支持哪些格式。STL 这类离散表面输入通常也不会自动恢复原有精确曲面与 CAD 标签。[O2][] [O5][] [S13][]

**CAD 内核的表面三角化，首先给出 CAD 边界的离散近似。它没有因此生成体内的四面体。**OCCT 的 BRepMesh 和 SMLib 的 tessellation 可以服务于边界准备与显示，但输出是否满足后续生成算法的边界一致性、特征保护和质量要求，需要另做检查。[O4][] [O7][] [S17][]

### 2.2 CAD 使用关系、表面半边、体单元邻接不能共用一种简单结构

**CAD 使用关系：**一条 CAD 边可能被不同的面以不同方向使用，在各面的 UV 域中还存在对应的二维参数曲线。周期面上的接缝可能让同一条边在同一面出现不止一次。因此，仅返回“去重后的边列表”不足以表达一个面的有序边界。[O2][] [O10][] [S7][] [S8][]

**表面半边：**把一条无向网格边拆成有方向的使用关系，便于沿面的边界行走、查对边和邻面、做局部拓扑编辑。CGAL `Surface_mesh` 是这一类表面结构。[C5][]

**体网格邻接：**四面体需要顶点、局部面和相邻单元的关系；任意切割多面体还需要明确的面集合、面方向和单元对面的使用关系。单独一套表面半边结构不能自动覆盖它们。CGAL 的 TDS_3 和 Geogram 的 cells 是另外的体数据组织。[C9][] [G3][]

因此，建议 L4 提供**共同的网格标识和属性规则，配合不同拓扑视图**：表面视图、半边视图、四面体视图，以及后续 P6 所需的多面体交换表示。不要要求一个半边类包办全部数据。

### 2.3 “精确几何”至少有两种不同含义

CAD 中的“精确建模”通常强调保留参数曲线、曲面及 BRep 拓扑，而不是只保留三角片。这并不表示所有 NURBS 求交、投影和修复都使用任意精度精确算术。CAD 内核仍大量依赖浮点计算与容差。[O2][] [O3][]

计算几何中的“精确谓词”，强调对输入数值表示对应的几何作出可靠的符号判断。例如 `orient3d` 判断四点的有向体积符号。CGAL EPICK 的谓词精确，但构造出的交点等一般不保证精确；EPECK 同时提供精确谓词与精确构造。这种精确性也不会恢复已在导入或测量中丢失的真实几何。[C2][] [C3][] [C4][]

平台应分别声明：判断是否精确、交点如何表示、CAD 的几何容差是多少、网格允许偏离 CAD 多远。**一个全局 `epsilon` 不能替代这些约定。**

### 2.4 三类“树”分别解决什么问题

| 类型 | 典型用途 | 需要避免的误解 |
|---|---|---|
| AABB/BVH | 缩小与三角形、面等图元相交或最近点查询的候选范围 | 包围盒相交不代表实际三角形相交 |
| KD 树 | 点集的最近邻和范围搜索 | 最近顶点一般不是三角形表面的最近点 |
| P6 背景八叉树 | 将空间递归分为立方单元，表达层级、叶子、邻居与几何关联 | 有了八叉树还需要切割、分类、转换和质量处理，才形成可用笛卡尔网格 |

前两者有直接的现成库支持。[C6][] [C7][] [G7][] 第三者是本轮共用数据结构的责任；完整动态 AMR 另按会议安排推进。[M1]

## 3. 调研基线与四个项目的总体对应

### 3.1 本报告实际查了哪些版本

| 项目 | 固定版本与提交前缀 | 本轮核对重点 |
|---|---|---|
| CGAL | `v6.2.1` / `28811b671a12` | Kernel、Surface_mesh、AABB/KD、TDS_3 与逐包许可 |
| Geogram | `v1.10.2` / `4a80bf36d5c0` | Mesh、Attributes、PCK、运行时、AABB 实现 |
| OCCT | `V8_0_2` / `83f9abe9477a` | 模块结构、读入、TopoDS/BRep、修复、投影、三角化 |
| SMLib / USD BRep | `v1.0.2` / `9701dd0cf4b8` | 内核结构、SM_API、上下文、并发、修复与输入输出 |

固定提交的完整地址见第 14 章和随附 `repositories.json`。官方在线手册可能随 `latest` 更新；涉及具体签名、默认行为或许可标签时，优先采用固定提交源码。Geogram 在线文档存在不同版本标识，本报告以固定的 1.10.2 头文件及实现为接口依据。

本轮完成了官方资料和源码的静态核查，**没有宣称已编译并跑通四个库，没有提供性能实测排名**。第 12 章是下一步的验证方案，不能作为已经通过的测试结果。

### 3.2 为什么这四个样本适合这次任务

Gmsh、SMESH 适合观察完整网格软件怎样组织工作流与算法插件；本轮四个样本更靠近导师要求的共享基础能力。它们并不是四套都能直接对应 L1–L9 的完整平台，比较重点应放在具体数据结构和服务契约。

| 层次 | CGAL | Geogram | OCCT | SMLib |
|---|---|---|---|---|
| L1 运行与资源 | 基础支持、包级线程约束 | Process/ThreadManager | 分配器、句柄、并行工具 | SmContext、对象生命周期；通用 API 进程级并发 |
| L2 计算与索引 | 精确谓词、相交、AABB/KD 重点参考 | PCK、Mesh AABB 重点参考 | CAD 距离、投影等服务的底层实现 | CAD 分类、最近点等服务 |
| L3 几何适配 | 不能替代通用 CAD BRep 内核 | 主要处理离散几何 | CAD 主后端候选 | 第二 CAD 后端候选 |
| L4 共享网格 | Surface_mesh；TDS_3 等不同结构 | Mesh + 属性是重点候选 | Poly_Triangulation 是 CAD 离散附属数据 | SmPolyBrep 是表面离散结果 |
| 平台仍需自己补 | 统一标识、版本、单位、所有权、候选发布、后端能力和跨库转换 | 同左 | 同左 | 同左 |

以上是本报告的对应分析，依据各库官方结构整理，并非这些项目自称采用我们的四层架构。[C1][] [C5][] [C9][] [G3][] [G6][] [O1][] [O9][] [S1][] [S10][]

## 4. CGAL：从几何语义与可组合结构学习 L2/L4

### 4.1 它怎样组织架构

CGAL 是一组计算几何算法、数据结构和数值支持组件。许多算法通过模板参数、Traits 和 Concepts 指明需要什么几何类型与操作，再由具体 Kernel 或数据模型提供这些能力。这使算法与某一种物理数据布局保持一定分离。[C1][] [C2][]

![CGAL 架构关系](foundation-figures/cgal.svg)

**读图重点：**上方算法依赖两类东西：右边给出几何对象和判断/构造操作；左边给出连接关系与查询组织。我们可以借鉴这种分离，让算法面向清楚的数据视图与几何能力，而不是直接依赖平台全部内部类。

### 4.2 已核实的结构与接口

| 组件或真实入口 | 已核实的作用 | 对我们设计的直接影响 |
|---|---|---|
| `Exact_predicates_inexact_constructions_kernel` | 精确谓词、一般非精确构造 | `predicate` 与 `intersection construction` 分开声明精度语义 [C3][] [C12][] |
| `Exact_predicates_exact_constructions_kernel` | 精确谓词与精确构造 | 用于需要可靠交点构造的对照实现；代价需测量 [C4][] |
| `Surface_mesh` 与 property maps | 索引式半边表面结构，支持实体属性 | 可借鉴表面拓扑视图、属性挂接和生命周期 [C5][] [C11][] |
| `AABB_tree` | 根据图元及标识组织相交、距离查询 | 统一图元 ID、版本和最近点结果；先处理退化输入 [C6][] [C13][] |
| `Kd_tree` | 点集空间搜索 | 与三角网格最近点接口区分 [C7][] [C14][] |
| `Triangulation_data_structure_3` | 三维三角剖分的顶点、单元及邻接关系 | 参考四面体邻接；导出有限物理单元时处理无限对象 [C9][] |
| `CGAL::intersection` | 返回值类型随图元组合变化 | 平台三角形求交必须约定空集/点/线段/共面多边形等结果 [C8][] |

### 4.3 最值得借鉴的三件事

**第一，把“判定”与“求出几何结果”分开。**算法可能只需要判断两三角形是否相交，也可能需要交线用于切割。后者还涉及交点数值表示、共享点去重和退化处理；不能因判定精确就声称整条切割链精确。[C3][] [C4][] [C8][]

**第二，把稳定的业务标识与内部描述符分开。**`Surface_mesh` 支持标记删除，`collect_garbage()` 会压缩存储并影响元素索引。平台不能把某次压缩前的内部索引长期暴露为稳定 ID。[C5][] 建议输出稳定 ID 映射；若数据重新编号，则更新布局版本并使旧视图失效。

**第三，数据结构的适用拓扑要明确。**`Surface_mesh` 服务表面半边关系；四面体体网格另用体结构。对非流形输入也需要显式诊断，不能为了塞入一个半边视图而悄悄删除多余面。[C5][] [C9][]

### 4.4 L1、许可与采用边界

官方总体线程说明强调：不同对象的并发与共享同一对象的并发不是一回事；共享访问是否安全要看具体组件约定，构建中的线程选项也需要记录。[C1][] 因此，不应把一个共享 `AABB_tree` 或网格对象默认标为所有操作都可并发。

本轮固定头文件中，EPICK 标注 `LGPL-3.0-or-later OR LicenseRef-Commercial`；`Surface_mesh`、`AABB_tree`、`Kd_tree` 标注 `GPL-3.0-or-later OR LicenseRef-Commercial`。[C11][] [C12][] [C13][] [C14][] **CGAL 不能笼统登记成“全部 LGPL”。**依赖清单应按实际使用包与依赖闭包登记；本报告记录许可事实，不推导未经核对的分发结论。[C10][]

**采用建议：**首先验证 L2 的谓词与三角形求交契约；AABB、KD、表面结构作为候选和对照。它不能替代 OCCT/SMLib 来负责通用 CAD BRep 读入、参数面修复和裁剪语义。

## 5. Geogram：从统一 Mesh 与属性组织学习 L4

### 5.1 它怎样组织架构

Geogram 的显著特点是几何处理算法围绕 `GEO::Mesh` 组织。Mesh 持有顶点、边、表面和体单元的连接关系，各类实体及角点可以附着属性；数值谓词、运行时和空间查询作为公共支持。[G1][] [G3][] [G4][]

![Geogram 架构关系](foundation-figures/geogram.svg)

**读图重点：**Mesh 是算法之间共享数据的中心，属性与连接关系一起维护。这与我们 L4 的目标很接近。但它提供的是可修改网格结构，平台的版本、候选结果、发布和回退规则仍需另外设计。

### 5.2 真实数据模型能覆盖什么

| 已核实组件 | 结构特征 | 可以借鉴或复用的方向 |
|---|---|---|
| `Mesh::vertices / edges / facets` | 索引式实体与多边形表面 | 三角形/四边形的共同基础表示 [G3][] |
| `facet_corners` | 面的局部顶点及邻接相关存储 | UV、面局部法向等属性应能挂在角点 [G3][] [G4][] |
| `cells / cell_corners / cell_facets` | 体单元、局部顶点与单元面相关结构 | 四面体与常见混合单元组织 [G3][] |
| `AttributesManager / Attribute<T>` | 各实体域的带类型属性 | 标签、区域、CAD 关联、临时算法字段 [G4][] |
| `mesh_load / mesh_save` 所在 I/O 层 | 按格式及属性策略进行读写 | 导入导出需约定哪些属性能保留 [G9][] |

1.10.2 的 `MeshCellType` 明确列出 `MESH_TET`、`MESH_HEX`、`MESH_PRISM`、`MESH_PYRAMID`、`MESH_CONNECTOR`。[G3][] **这不等于已提供任意面数切割多面体的通用存储。**P6 若输出一般多面体，必须单独验证表示能力，并准备面到单元的交换结构。

Mesh 默认构造采用三维、非单精度坐标，亦可选择其他维度或单精度；适配时应显式记录维度、标量与索引类型，而不是依赖默认值。[G3][] 本报告没有验证平台和 Geogram 之间能够全面零复制，也不将其简单概括为所有数据统一采用某一种数组布局。

### 5.3 三项会改变接口设计的源码细节

**属性必须随拓扑变化维护。**平台不仅要能添加坐标和连接，还要约定删面、压缩、重排后，CAD 标签、边界组和稳定 ID 如何随实体迁移。属性有存储位置，不代表自动具备正确的物理或业务语义。[G3][] [G4][]

**构建索引是否修改网格，要落实到版本。**1.10.2 的 AABB 接口有 `AABB_INDIRECT`、`AABB_INPLACE` 和 `AABB_NOREORDER`。固定实现中，INDIRECT 计算单独的空间排列，INPLACE 调用网格重排；const 构造入口选择 INDIRECT。[G7][] [G11][] 某些头部说明仍提到历史性的改网格或三角化行为，不能只读一句注释就给平台保证。建议第一版仅对已验证的三角网格建立间接索引，并对构建前后的连接与 ID 做一致性验证。

**SOS 不是“没有退化”的证明。**`GEO::PCK` 提供 `orient_2d`、`orient_3d` 等谓词，也提供带符号扰动的接口；`SOS_ADDRESS` 依赖地址对应关系，`SOS_LEXICO` 使用字典序。[G5][] 平台必须区分“原输入真实为零”与“算法用扰动选择一侧”。选用字典序可减少地址依赖，但不能据此宣称整个算法完全可复现。

### 5.4 L1、L2 与采用建议

Geogram 的 Process/ThreadManager 已有线程组执行、最大并发线程数以及单线程回退机制。[G6][] 平台应为后端分配线程预算，避免外层任务并行与内部并行无限叠加。其 Mesh AABB 可以提供最近面、最近点与包围盒候选等能力；包围盒候选仍需精确图元判断。[G7][]

固定版本根许可证是 BSD 三条款形式，随附组件与依赖仍需逐项保留自身说明。[G10][] **采用建议：**把 Geogram 作为 L4 主存储候选做原型，先测表面/四面体、属性、重排和候选复制；不要在验证前把 Geogram 对象直接定为所有算法和智能体必须理解的公共类型。

## 6. OCCT：L3 的 CAD 主后端候选

### 6.1 它怎样组织架构

OCCT 的基础支持提供句柄、容器、分配和并行工具；Modeling Data 区分几何对象与拓扑对象；Modeling Algorithms 在这些对象上提供检查、修复、距离和离散等运算；Data Exchange 负责 STEP 等格式读入。可视化和完整应用文档框架不必在第一阶段全部引入。[O1][] [O2][]

![OCCT 架构关系](foundation-figures/occt.svg)

**读图重点：**曲面说明“面长什么样”，拓扑说明“哪些边围成哪个有效面”。L3 的工作是把这些细节封装成后续算法能够正确使用的查询，不只是传递一串坐标。

### 6.2 BRep 的哪些细节需要适配器处理

`TopoDS_Shape` 的表示包含共享的底层 TShape、位置和朝向。**复制一个 `TopoDS_Shape` 包装对象不会自动深复制所有底层几何拓扑。**[O16][] 若平台承诺“修复只修改候选，不影响旧版本”，就必须落实到深复制或隔离工作区策略，不能只复制包装对象。

面关联一个支撑曲面，wire 和 pcurve 等描述其裁剪边界；边在不同面的参数域可能有不同表示，朝向和位置也要一起解释。[O2][] [O10][] 因此 L3 应提供有序的面边界使用关系、裁剪分类、参数求值和实体关联，而不是仅暴露无序边列表。

### 6.3 从真实 API 提炼公共能力

| 能力 | OCCT 真实组件或入口 | 平台适配要求 |
|---|---|---|
| STEP 读入 | `STEPControl_Reader::ReadFile / TransferRoots / OneShape` | 检查每步状态、转换单位、登记来源 [O5][] |
| 装配与名称等信息 | `STEPCAFControl_Reader` | 需要这些信息时采用 XDE 路线；用户边界语义另行映射 [O6][] |
| CAD 检查 | `BRepCheck_Analyzer` | 报告 CAD 有效性，和最终网格验收分开 [O12][] |
| 简单几何修复 | `ShapeFix_Shape` | 限制修复类型与容差，保存前后报告 [O3][] [O11][] |
| 支撑曲面投影 | `GeomAPI_ProjectPointOnSurf` | 支撑曲面上的投影解不一定落在有效裁剪面内 [O15][] |
| UV 裁剪分类 | `BRepClass_FaceClassifier` | 区分内部、边界、外部及失败 [O13][] |
| 到形状距离 | `BRepExtrema_DistShapeShape` | 可作为裁剪面最近点封装候选，需验证边/顶点解 [O14][] |
| 表面三角化 | `BRepMesh_IncrementalMesh`、`IMeshTools_Parameters` | 返回表面网格及诊断；不标为体网格生成 [O7][] [O8][] |
| 取三角化及关联 | `BRep_Tool::Triangulation / CurveOnSurface / PolygonOnTriangulation` | 应用位置和朝向，建立 CAD 面、边与离散实体关联 [O10][] |
| 修复后的替换关系 | `ShapeBuild_ReShape` | 可辅助实体变更追踪；不假定所有旧标签都一对一保留 [O19][] |

### 6.4 一个具体例子：带孔平面的最近点

假设面是带圆孔的平面，查询点在孔洞上方。投影到无限支撑平面得到的点，可能正好在孔中，它不属于这个裁剪面。若后续算法将它当成有效面内点，就会把节点放进孔洞。

因此建议提供两个明确的模式：`SupportSurfaceProjection` 返回支撑曲面的投影解；`TrimmedFaceClosestPoint` 返回裁剪面及其边界上的最近点。后者可能位于孔边或顶点，结果需要包含命中的子实体、参数、距离和状态。OCCT 适配器可以组合投影、裁剪分类、边界距离等已有能力，但整体正确性仍需针对模型验证。[O13][] [O14][] [O15][]

### 6.5 CAD 三角化到 L4 的转换不是简单复制数组

每个面的 `Poly_Triangulation` 可以包含节点、三角形及 UV 等信息。[O9][] 适配器还需要处理：

1. 面实例的位置变换与朝向；面法向和三角形绕序要一致。
2. 不同 CAD 面共享边的离散一致性。仅用坐标距离合并顶点可能误合并邻近但不相连的零件。
3. 周期接缝、退化边与多次边使用；同一个空间点可对应不同 UV。
4. 输出三角形到 CAD 面的标识，边界离散点到 CAD 边及参数的关联。
5. 失败面、部分输出与容差信息；不能漏面后仍报告完整水密边界。

以上是依据 OCCT 表示提出的适配工作，不是宣称某个单一导出函数自动完成这些业务约定。[O2][] [O9][] [O10][]

`Deflection`、`Angle`、`Relative`、`MinSize` 等是表面近似控制参数，不能直接等同于有限元/流体体网格中的目标尺寸场。[O8][] 三角化还会写入或更新 CAD 对象上的离散数据；“几何形状不变”不等于“对象内部完全只读”。共享同一 CAD 对象并发离散应由后端策略管理。[O4][] [O7][] [O10][]

### 6.6 采用结论

OCCT 与会议“复用现有 CAD 内核”的要求最直接对应。建议首先打通读入、检查、受控修复、几何查询、表面离散和关联导出。并行工具和分配器可参考其 Foundation Classes，但平台资源管理不能因此完全交由 OCCT。[O17][] [O18][]

固定版本包含 LGPL 2.1 文本和 OCCT 附加例外，按实际依赖与分发方式登记。[O20][] [O21][] 采用进程隔离可以管理故障和并发边界，但不能据此自动推导许可结论。

## 7. SMLib / USD BRep：第二 CAD 后端与接口设计参照

### 7.1 本轮需要更新的认识

本报告分析的是 NVIDIA 官方公开的 `NVIDIA-Omniverse/usd-brep` 仓库中的 SMLib，固定版本为 1.0.2；仓库公开内核、C++/Python API、修复、三角化与 USD 集成，根许可证为 Apache 2.0。[S1][] [S2][] 因而，**不能沿用“SMLib 只能作为闭源商业样本”的旧结论**。历史产品或其他发行版的能力与条款，不自动适用于本报告的固定公开版本。

![SMLib 架构关系](foundation-figures/smlib.svg)

**读图重点：**内核管理几何和 BRep，SM_API 提供高层操作；USD 是场景交换与集成入口。我们的第一条 CAD 到网格闭环可以只研究内核和必要 API，不必先采用整个 USD 工作流。

### 7.2 数据结构与真实接口

| 已核实组件 | 结构或能力 | 对我们接口的启发 |
|---|---|---|
| `SmBrep`、Region/Shell/Face/Loop/Edge/Vertex | BRep 拓扑组织 | 统一几何访问不能只考虑 OCCT 的类名 [S6][] |
| `SmFace`、Faceuse/Loopuse/Edgeuse | 几何对象与有方向的使用关系 | 边界接口必须保留顺序、方向与重复使用 [S7][] [S8][] |
| `SmApiReadBrepFromFile` | 读取原生 BRep，返回由调用者负责的对象 | 输入格式、返回对象所有权和销毁路径显式化 [S13][] |
| `SmApiHealBrep` | 修改输入 BRep 的修复操作 | 平台要在候选副本中执行，另作后验检查 [S12][] |
| `SmApiFaceClosestPoint` | 到裁剪面的最近点 | 这是与支撑曲面投影不同的语义 [S11][] |
| `SmApiFaceClassifyUV` | UV 点分类 | 各后端状态值必须按具体函数语义映射 [S11][] |
| `SmApiBrepCopy` | 在 SM_API context 中创建深复制 | 后端复制机制不同，不能统一用浅复制假装快照 [S11][] |
| `SmApiTessellate` | 输出 `SmPolyBrep`，可报告失败面和拓扑诊断 | 平台输出要明确完整/部分结果、原始面关联与所有权 [S17][] [S14][] |

SM_API 尽管采用较直接的函数风格，签名中仍有 C++ 引用、重载和原生类。**它不是可以无条件当作纯 C ABI 使用的接口。**跨语言或跨进程服务应由我们另外定义句柄和序列化边界。[S9][] [S10][] [S11][]

### 7.3 两项对 L1/L3 极有价值的已核实事实

**通用 API 的并发单位是进程。**固定头文件和官方并发说明明确：许多 `SmApi*` 操作使用进程级默认 `SmContext`，其中有未加锁的遍历状态；通用调用不能因显式 context 或线程局部存储类的存在就被认为可随意多线程并发。公开构建中的通用操作为单线程，官方建议每个并发任务一个 worker 进程，在启动时创建并复用默认 context。[S10][] [S15][] [S18][]

官方列有特定 USD 入口的例外，这不改变通用 SM_API 的上述默认策略。[S18][] 对平台而言，`BackendCapabilities` 必须能表达“进程内串行，任务间多进程”，不能仅有一个笼统的 `supports_parallel=true`。

**修复返回成功与模型达到后置条件，是两回事。**固定版本的已知问题说明 `SmApiHealBrep` / `heal_brep` 可能在部分修复阶段失败后仍返回成功，并列出周期面接缝相关问题。[S3][] 平台应保留原模型，在修复后检查有效性、流形实体状态与预期修复效果；报告应分开记录调用状态、实际改动和后验检查结果。

### 7.4 两项容易忽略的适配细节

在 `SmApiFaceClassifyUV` 的文档中，成功返回时 `SM_PC_FACE` 表示内部，`SM_PC_UNKNOWN` 被约定为外部，EDGE/VERTEX 表示边界。[S11][] 适配器不能看到名字包含 UNKNOWN 就一律映射为平台的“计算不确定”；必须结合函数调用状态和具体枚举语义。

公开版本含原生 SMLib 读写和 OCCT 原生 `.brep` ↔ USD 转换工具。后者是独立解析与转换路线，工具有自己的支持范围及构建要求。[S13][] [S19][] **本轮没有核实到可直接等价替代 OCCT STEP 入口的公开 SMLib STEP 读入 API**，不能把历史商业格式列表写成该版本现成能力。近期 STEP 入口仍建议先由 OCCT 验证。

### 7.5 采用结论

SMLib 值得用于检验 L3 接口是否覆盖第二种 CAD 内核，以及 L1 是否能表达不同的 context、并发和对象所有权规则。其公开 Python 包在已核对 README 中面向 CPython 3.12 等平台；本环境为 Python 3.10，本轮未安装并运行该包。[S1][] [S16][] 不应将静态源码分析包装成已经完成的兼容性验证。

## 8. 我们的 L1–L4 应怎样组织

### 8.1 总体结构建议

![建议的基础层架构](foundation-figures/proposed-foundation.svg)

**读图重点：**后续算法既会读写 L4 的网格，也会查询 L3 的 CAD；L2 为它们提供判断与加速查询，L1 管理这些工作如何运行。四层不是用户模型依次通过的四道流水线。

| 层 | 用直白语言描述 | 需要向后提供的核心内容 |
|---|---|---|
| L1 | 让一次计算可控地运行、停止和清理 | 任务上下文、预算、所有权、后端能力、进度与错误 |
| L2 | 可靠判断几何关系，并快速找到相关对象 | 谓词、三角形求交、索引、最近点和分类结果 |
| L3 | 让算法正确访问不同来源的 CAD 几何 | 统一几何标识、拓扑遍历、求值、投影、修复和离散 |
| L4 | 保存共享网格和关联信息，并管理修改 | 网格视图、属性、半边/体拓扑、八叉树、版本与候选结果 |

**示例：**四边形算法要把一个移动后的节点拉回 CAD 面。它从 L4 读取节点的 CAD 面关联，经 L3 请求裁剪面最近点；若要找附近表面三角形，可调用 L2 的索引；整个过程使用 L1 的任务预算。移动后的坐标写入 L4 候选结果，检查通过后再发布。

### 8.2 哪些应统一，哪些保留后端原生表示

建议统一**逻辑数据契约与使用语义**，不急于把所有库强行转换成一个巨大的物理类。

- CAD 原生对象留在 OCCT/SMLib 适配器中，平台通过带版本的几何引用访问；无需重新实现一套 NURBS 内核。
- L4 定义权威网格的逻辑结构、ID 与属性规则。算法可通过只读数组视图或受控工作区访问；内部可先验证 Geogram 后端。
- CGAL 需要自己的 Kernel 类型或表面结构时，采用专用适配/工作区。必须记录复制、精度转换、ID 映射和回写成本。
- 八叉树与网格可共享 ID、版本、空间坐标和属性约定，但八叉树节点不必假装成三角形或四面体。

这样保留原架构“共享可信状态”的目标，又承认现有库的数据模型确有不同。原架构中“所有算子共用唯一表示”应在接口讨论中明确为：**只有一个权威状态来源，可以存在有生命周期的派生视图与后端工作副本。**这是本报告的建议解释，需团队确认。[M2]

### 8.3 第一版如何处理候选结果和回退

保留已发布版本，算法修改独立候选；候选检查通过后才成为新版本。这一规则可以先用完整复制、独立工作区或文件检查点实现。完整 COW、持久化拓扑和自动增量缓存不是第一版的先决条件。

建议生命周期为：`Published → begin_edit → Candidate → check → publish / discard`。算法失败时保留已发布版本和诊断；失败候选是否留存由任务配置决定。**发布只改变平台认可的状态，不等于证明结果具有所有物理适用性。**结构有效性由基础层保证，具体质量标准由算法/质量方向共同制定。

## 9. 公共数据契约：先规定对象是什么意思

本章全部是平台设计建议。它们比某一个函数名更优先，因为没有共同语义，即使双方函数能够连接，也可能在单位、朝向、所有权上产生错误。

### 9.1 引用、标识和版本

| 公共对象 | 建议最小字段 | 必须保证的语义 |
|---|---|---|
| `GeometryRef` | `model_id, geometry_revision, backend_id` | 指向一个确定的几何版本；不暴露原生指针 |
| `GeometryEntityRef` | `GeometryRef, entity_id, entity_kind` | 面/边/顶点 ID 只在对应模型版本中解释 |
| `MeshRef` | `mesh_id, mesh_revision` | 指向已发布的某版网格；包含来源几何引用 |
| `CandidateRef` | `candidate_id, base_mesh_revision` | 单个受控写工作区；未通过检查时不冒充已发布结果 |
| `EntityId` | 稳定标识、实体域 | 与连续数组下标分开；删除后不静默复用旧标识 |
| `ViewToken` | 对象引用、`layout_revision`、租约 | 数组重排、压缩或释放后，旧视图不可继续使用 |
| `IndexRef` | 源对象/版本、布局版本、图元种类、策略 | 索引不允许查询已经变化的数据 |
| `OctreeRef` | 树 ID、树版本、输入网格引用 | 与背景坐标、根区域、深度和三角形关联一起解释 |

稳定 ID 表示身份稳定，不表示修复前后任意实体天然相同。修复和重网格化可能发生一对多、多对一或删除，需用 `ChangeSet` 表达；无法可靠对应的标签应标为未解析，让用户或上层重新确认。

### 9.2 单位、坐标系、容差与朝向

建议平台内部使用统一长度单位（例如米，**最终由团队确认**），并保留源单位、源到平台的变换和源文件摘要。未知单位不得静默按米解释；可以要求调用方显式指定。

容差至少区分：CAD 原生实体容差、修复允许变化上限、表面离散误差、投影/残差验收阈值，以及算法的几何合并阈值。长度、角度和参数域容差的单位分别说明；UV 不必具有物理长度单位。

统一右手坐标系与单元局部顺序；表面组件是否具有确定的外法向需作为状态报告。对封闭体的外边界、内部孔洞边界和多区域交界，不能仅凭单个三角形坐标猜测业务语义。

### 9.3 网格与属性的最低共同结构

| 数据域 | 第一版建议 | 备注 |
|---|---|---|
| 顶点 | `positions[N,3]`，显式标量类型，稳定顶点 ID | 坐标变更也会使空间索引失效 |
| 表面 | 面偏移、顶点连接、面类型、稳定面 ID | 同时允许三角形和四边形；半边为派生视图 |
| 四面体 | 每单元四顶点、局部面约定、邻接或可构建邻接 | 校验朝向、重复单元、共享面一致性 |
| 属性 | 名称、实体域、类型、分量数、默认值和传播规则 | 域含 vertex/edge/face/cell/corner/use 等 |
| 几何关联 | CAD 面/边/顶点引用、UV/曲线参数、关联状态 | UV 挂在面角点/使用关系；接缝可多值 |
| 边界与区域 | 边界组、物理区域、特征边、材料等标签 | 名称/颜色不能自动等价为入口/出口边界条件 |
| P6 多面体交换 | 面的顶点环、单元的有向面引用、区域属性 | 需要晋峰提供最小样例后定稿；不以 Geogram 固定单元枚举替代 |

`SurfaceView` 和 `TetVolumeView` 是同一平台数据体系中的不同视图，不要求所有字段每次同时存在。半边视图应声明仅支持何种流形/朝向条件，遇到不支持输入时返回诊断，而不是丢弃面。

### 9.4 查询与操作结果需要携带什么

建议统一 `Result<T>`：包含状态、有效输出、诊断列表、后端原始错误码、输入引用、耗时与资源统计。成功但仅部分输出必须有独立状态及缺失实体列表，不能与完整成功混用。

`ClosestPointResult` 至少包含坐标、距离或距离平方的明确单位、命中实体、参数及其有效标志、残差/收敛状态。调用方要求法向时，奇异点或接缝处允许返回“法向不唯一/不可用”，不能补一个无依据的零向量。

`RepairReport` 至少包含启用的修复项、容差政策、调用状态、前后检查、变更实体映射和未修复问题。若无法给出可信的几何变化上界，就明确“未测得”，不能由修复成功状态推导一个变化量。

### 9.5 所有权、并发和错误

数组视图绑定明确租约；跨语言返回拥有者句柄或复制缓冲区。原生对象在后端内部按其匹配的析构与分配器释放，不能将任意后端指针交给调用者通用 `free`。Geogram Mesh 本身的复制语义、OCCT 的共享句柄与 SMLib 的分配包装也不同。[G3][] [O16][] [S5][]

建议并发能力至少区分：`process_serial`、`separate_objects_parallel`、`shared_read_parallel`、`internal_parallel`。其中 CAD 查询是否存在惰性缓存写入也由后端验证；声明只针对经过验证的具体操作，不对整库一概承诺。

建议公共错误包括 `InvalidInput`、`UnsupportedCapability`、`DegenerateInput`、`StaleReference`、`InvalidTopology`、`NoSolution`、`ResourceLimit`、`Cancelled`、`BackendFailure` 和 `ValidationFailed`。保留后端原始状态与问题实体。开放表面的体内外分类应返回无法满足前置条件，不能随意给出 Inside/Outside。

## 10. 基础层对外接口草案 v0.1

### 10.1 怎样阅读优先级与接口名

本章列的是**拟议的平台接口**；第 4–7 章才是已核实的上游类与函数。函数签名是语义草案，不承诺某种语言 ABI 已经实现。

- **A：**最小 CAD 到四面体闭环需要，优先定稿。
- **B：**P2/P6 共用，近期并行对齐；八叉树的接口设计仍应现在进行。
- **C：**留扩展点，暂不要求实现完整能力。

高频数据路径建议采用 C++ 批量接口。Python 可用于验证和脚本编排；智能体工具只暴露粗粒度任务与结果引用，例如“读入并检查模型”“执行受控修复”，不让智能体为每个点发一次投影调用。

### 10.2 L1：运行、资源与后端能力

| 草案接口 / 优先级 | 输入 → 输出 | 调用者与实现建议 |
|---|---|---|
| `capabilities(backend)` / A | 后端版本 → 支持的格式、操作、拓扑、精度、并发策略 | 执行器、算法；适配器静态能力加验证记录 |
| `create_job(config)` / A | 线程预算、内存目标、随机种子、容差政策 → `JobContext` | 执行器创建，L2–L5 透传 |
| `request_cancel(job)` / A | 任务引用 → 已受理状态 | 执行器；明确可协作取消或可终止 worker |
| `progress / diagnostics(job)` / A | 任务引用 → 阶段、进度、错误与资源记录 | 执行器和智能体；进度未知时不伪造百分比 |
| `release(ref_or_lease)` / A | 资源/租约引用 → 释放状态 | 各层调用；禁止释放仍被占用的视图 |

**重要契约：**线程预算对内部库如何生效需要分别适配。内存目标若只是记账或软限制，应明确标注；必须硬限制或强取消的操作可运行在 worker 进程中，不能声称可安全强杀任意进程内线程。种子和运行参数可记录，但并行浮点与地址相关扰动可能仍影响逐位可复现性。

**资料支持：**Geogram 有公共线程执行机制；OCCT 有并行和分配工具；SMLib 通用 API 的进程级约束必须体现在能力声明中。[G6][] [O17][] [O18][] [S10][] [S18][]

### 10.3 L3：读入、检查与受控修复

| 草案接口 / 优先级 | 输入 → 输出 | 前置条件、修改与失效 |
|---|---|---|
| `load_geometry(source, options, job)` / A | 格式、文件/字节、单位策略 → `GeometryRef + ImportReport` | 检查格式能力和读入状态；报告缺失语义，不自动恢复 CAD |
| `inspect_geometry(g, checks)` / A | 几何引用、检查集合 → `GeometryReport` | 报告开放壳、无效面、容差等；不等同于最终网格质量报告 |
| `heal_geometry(g, policy, job)` / A | 原几何、允许修复项与容差上限 → 新引用、`RepairReport + ChangeSet` | 原版本保持可用；新几何使旧索引和离散缓存不能被误复用 |
| `get_topology(g, selection)` / A | 实体范围 → 体/壳/面/边/顶点及有序使用关系 | 包含方向、孔环、接缝和可用参数范围；大型模型支持分批 |

**后端落点：**OCCT 的 STEPControl/STEPCAF、ShapeFix、BRepCheck、BRep_Tool 等为主要候选；SMLib 的 ReadBrep、HealBrep、查询接口提供第二后端对照。[O5][] [O6][] [O10][] [O11][] [O12][] [S11][] [S12][] [S13][]

修复建议默认只执行团队认可的有限项目。不同内核修复项不能强行声称完全等价；通过能力查询列出支持项，不支持时明确拒绝或请求调用方选择替代策略。修复后不得只检查 API 返回码。[S3][]

### 10.4 L3：求值、最近点与 CAD 到边界网格

| 草案接口 / 优先级 | 输入 → 输出 | 消费者与核心约定 |
|---|---|---|
| `evaluate_face(g, face, uv_batch)` / A | 面与 UV → 坐标、导数、法向有效性 | P1/P2；返回是否位于有效裁剪域，法向按面使用方向解释 |
| `evaluate_edge(g, edge_use, t_batch)` / A | 边使用、参数 → 坐标/切向及面内参数关联 | 曲线离散、边界约束；保留参数范围和方向 |
| `closest_on_edge(g, edge_use, xyz_batch)` / A | 点批次 → 有限边段最近点、参数与距离 | P1/P2；与无限支撑曲线求解区分 |
| `project_on_face(g, face, points, mode)` / A | 点批次、支撑面/裁剪面模式 → 最近点/投影候选与状态 | P1/P2/优化；孔洞、边界、周期、多解和失败显式返回 |
| `classify_uv(g, face, uv_batch)` / A | UV 批次 → Inside/Boundary/Outside/Unknown | P1/P2；映射后端枚举并保留原状态 |
| `tessellate_boundary(g, policy, job)` / A | CAD、离散误差与特征政策 → `SurfaceMeshRef + TessellationReport` | 最小闭环；携带 CAD 关联，失败面与部分状态，缓存绑定几何版本 |

最近点和投影都不是保证对所有输入收敛的“无失败函数”；平台应明确候选选择规则、最大距离与无解返回。若调用方需要所有等距候选，应单独声明请求，不默认每个后端都能完整列出所有数学解。

OCCT 可用支撑面投影、裁剪分类和距离服务组合；SMLib 已有裁剪面最近点接口。[O13][] [O14][] [O15][] [S11][] 表面离散采用已有内核，L4 转换负责连接、实体映射与版本。[O7][] [O9][] [O10][] [S17][]

### 10.5 L2：谓词、三角形求交与空间索引

| 草案接口 / 优先级 | 输入 → 输出 | 必须写清的数学语义 |
|---|---|---|
| `orient2d / orient3d` / A | 点批次 → Negative/Zero/Positive | 点序、坐标系、非有限值拒绝；Zero 不能默认用容差抹掉 |
| `incircle / insphere` / A | 有序点集、退化策略 → 符号与退化标记 | 规定基准三角形/四面体朝向；SOS 结果与真实零分开 |
| `intersect_triangles(a, b, policy)` / A | 三角形对 → Empty/Point/Segment/Polygon、来源与精度状态 | 覆盖共面、接触、重合和退化策略；近似构造应报告其性质 |
| `build_spatial_index(ref, options)` / A | 网格/点集及策略 → `IndexRef` | 图元类型显式；不允许偷偷改变权威网格编号 |
| `query_candidates(index, region)` / A | 包围盒/射线等 → 图元 ID 候选 | 仅宽阶段候选，调用方随后做窄阶段判断 |
| `nearest_on_surface(index, points)` / A | 点批次 → 三角形 ID、最近点、重心坐标、距离 | 与最近顶点不同；索引源版本失配时拒绝 |
| `knn_points(index, points, k)` / B | 点集查询 → 点 ID 与距离 | KD 类点搜索，不命名成表面最近点 |
| `classify_points(ref, points, policy)` / B | 封闭边界或有效 CAD 体 → 内/外/边界/不确定 | 预先检查闭合、自交与朝向条件；不满足时返回诊断 |

**三角形求交的第一版建议：**非退化三角形支持所有相交维度；零面积输入先返回可定位的 `DegenerateInput`，是否降维为线段/点作为显式选项。共面交集可能是多边形，输出有序顶点，并明确顶点构造精度与来源特征。不要用一个 `bool` 接口承担后续切割所需的全部信息。

“三角形求交由沈杰负责”应落实为契约、适配、验证和必要的自研实现；会议并没有要求所有底层代码必须重写，现有 CGAL 可先作为候选实现或参考基准。[M1] [C8][] 精确谓词/构造的取舍需要用退化测试与代价测量决定。[C3][] [C4][] [G5][]

索引引用建议保存 `(geometry/mesh_revision, layout_revision, primitive_kind, build_policy)`。第一版坐标或连接变化后整体重建；增量更新只在明确实现且验证后开放。AABB 的候选与最近点能力可分别从 CGAL、Geogram 适配。[C6][] [C7][] [G7][] [G11][]

### 10.6 L4：共享网格、编辑和提交

| 草案接口 / 优先级 | 输入 → 输出 | 约束与消费者 |
|---|---|---|
| `create_mesh(schema, arrays, attributes)` / A | 表面/四面体数据及关联 → `MeshRef + ValidationReport` | 检查索引范围、有限坐标、连接及必要属性 |
| `read_surface_view / read_tet_view` / A | 网格引用、字段选择 → 带租约的只读视图 | P1/P2/P3、质量模块；明确布局、单位、索引类型 |
| `build_halfedge_view(mesh)` / B | 表面网格 → 半边/边界环/邻接视图 | P2 与局部编辑；非流形或不支持输入返回报告 |
| `begin_edit(base, edit_scope)` / A | 已发布引用、编辑范围 → `CandidateRef` | 单写者或明确冲突策略；初期可复制工作区 |
| `apply_patch(candidate, patch)` / A | 新增/删除/改坐标/改连接/属性变更 → `ChangeSet` | 包含稳定 ID 分配和属性传播；派生索引失效 |
| `finish_candidate(candidate)` / A | 候选 → 只读候选与结构报告 | 进入待验收状态，不能直接替换已发布版本 |
| `publish(candidate, acceptance)` / A | 候选、绑定版本的验收记录 → 新 `MeshRef` | 禁止将旧版本的验收报告套在新候选上 |
| `discard / export_mesh` / A | 候选/网格与格式政策 → 清理状态或文件及导出报告 | 说明标签/精度损失；不能只以文件写成功为交付成功 |

`acceptance` 是对准确候选版本执行检查后形成的记录。基础层检查结构一致性；质量模块或现阶段约定的验证器检查单元质量、几何误差、覆盖等规则。没有独立 L6 实现时也可以由明确的检查函数产生记录，不必先建设完整智能体系统。

**对属性修改再补一条：**任何拓扑编辑都必须说明新增点的 CAD 关联怎样获得、父子单元标签如何继承、删除的边界组如何处理。不确定的关联标为待重建；不能复制一个旧标签就当作语义已验证。

### 10.7 L4/L2：P6 共用八叉树与三角形关联

| 草案接口 / 优先级 | 输入 → 输出 | 基础层与晋峰的分工 |
|---|---|---|
| `create_octree(bounds, policy)` / B | 根区域、最小尺度/最大深度、坐标规则 → `OctreeRef` | 基础层管理节点、层级、坐标和限制 |
| `refine_leaves(tree, leaf_ids)` / B | 叶子选择 → 新树版本、父子映射 | 晋峰决定细分策略；基础层执行结构操作 |
| `query_leaf / neighbors` / B | 点或叶子、邻居类型 → 叶子及面/边/角邻居 | 明确域边界、多层邻居与悬挂关系 |
| `attach_triangles(tree, surface, policy)` / B | 三角网格及引用 → 叶子到三角形 ID 的关联 | 基础层提供保守候选和可选精确盒交；不等同于切割单元 |
| `read_octree_view(tree)` / B | 树引用 → 叶子几何、层级和关联视图 | 晋峰用于切割、分类、转换与导出 |
| `update_octree / coarsen` / C | 变化区域或合并选择 → 新版本与映射 | 第一版可重建；完整动态 AMR 暂缓 |

需要共同确定的政策包括：根区域如何包围模型、是否填充空白外域、最大深度、编码溢出、2:1 平衡、同层/跨层邻居、接触边界的保守判定。Morton 编码是候选实现，不是必须采用的公共身份；位数与深度必须检查。

**责任边界：**沈杰交付能被可靠查询和更新的树结构、三角形关联及基础几何判断；晋峰交付如何从几何构建所需背景网格、如何切割和组合可用单元等算法。关联过程的优化可与晋峰共同实现，但结构与调用约定由基础层统一。[M1]

### 10.8 对不同下游服务，接口粒度不同

| 下游 | 需要基础层交付什么 | 不应要求它知道什么 |
|---|---|---|
| P1/子晴 | CAD 拓扑、曲线/面求值、投影、边界离散、表面数据和谓词 | OCCT/SMLib 内部指针和分配器 |
| P2/文涛 | 半边/边界环、特征约束、CAD 关联、投影和候选编辑 | CAD 接缝的后端实现细节 |
| P3/子晴 | 合格边界输入、四面体读写、朝向/邻接、区域标签和求交 | 全部候选/发布存储机制的内部实现 |
| P6/晋峰 | 三角形数据、树结构、邻居、交候选和分类诊断 | 不相关的三角形/四边形生成策略 |
| 执行器 L7 | 能力、任务预算、取消、进度、结果引用和错误 | 每个数值调用的后端类 |
| 质量 L6 | 只读几何/网格视图、检查结果保存、版本绑定 | 可绕过候选流程任意改已发布状态的通道 |
| 智能体 L8 | 粗粒度工具说明、参数约束、结果句柄和可行动诊断 | 大数组、逐点投影 RPC 与原生对象内存 |

## 11. 用三条协作流程检查接口是否够用

### 11.1 首要流程：BRep 到四面体

![最小闭环与交付](foundation-figures/minimum-pipeline.svg)

1. 沈杰调用 `load_geometry`，得到几何引用、单位与读入报告。读入失败或单位未定时先返回明确问题。
2. 调用 `inspect_geometry`；必要时按受控政策调用 `heal_geometry`。保留原引用，新版本记录变更与后验检查。
3. 调用 CAD 内核表面离散，转换为 L4 表面网格；保存面/边关联并检查裂缝、朝向、退化和自交。子晴确认其生成算法还需要怎样的边界整理或重生成。
4. 子晴读取表面与几何查询接口，生成四面体候选。基础层提供结构读写和公共计算，算法团队负责生成、细化和优化策略。
5. 执行结构、边界一致性与质量检查；验收记录绑定候选版本，通过后发布并导出。失败则保留原状态、问题实体与重试依据。

**第一条演示的合格标准：**不是“成功显示了一个三角模型”，而是能追踪从源 CAD 到边界再到四面体的引用、标签和检查结果，并能定位一次失败。[M1]

### 11.2 四边形流程：为什么需要半边与几何关联

文涛可能从三角形重组得到四边形，再做节点移动与拓扑优化。基础层应让他获得有序邻域、孔环与特征边，修改节点后能按所属 CAD 面/边重新约束，并在候选中检查倒置、自交和标签变化。

需要对齐的关键点：是否允许三角形/四边形混合；奇异点需要哪些属性；局部重组需要何种编辑操作；节点位于接缝时用哪条 CAD 使用关系。方法选择、奇异点控制策略和有限元接受标准由相关方向调研，基础层提供表达和访问能力。[M1]

### 11.3 笛卡尔流程：为什么八叉树只是其中一部分

晋峰读取表面三角形与版本，选择背景根域和细分策略；基础层建立或细分树，返回邻居及每个叶子的三角形候选。晋峰在这些数据上进行几何切割、内外分类策略和单元转换，必要时请求公共三角形/盒交与体分类服务。

切割后若出现任意多面体，双方先用一个最小“有向面—单元”样例验证交换，而不是勉强把它编码成固定四面体类型。几何移动时，第一版可重建关联或树；增量性能和完整动态网格后续再验证。会议提到动态几何场景值得考虑，并未要求本轮交付完整 AMR。[M1]

### 11.4 一段接口调用示意

以下是平台草案的伪代码，用于检查数据交接，不是已经可以运行的 SDK。`generate_tetrahedra` 是子晴提供的算法入口，`validate_candidate` 是项目共同约定的检查入口。

```text
job = create_job(thread_budget, tolerance_policy)
g0, import_report = load_geometry(source, unit_policy, job)
g1, repair_report = heal_geometry(g0, allowed_repairs, job)
require(repair_report.postchecks_accepted)
surface, tess_report = tessellate_boundary(g1, tess_policy, job)
require(tess_report.complete && boundary_checks(surface).accepted)
tet_base = create_mesh(empty_tet_schema, source_geometry=g1)
candidate = begin_edit(tet_base, volume_scope)
generate_tetrahedra(surface, geometry_queries(g1), candidate, job)
candidate, structure_report = finish_candidate(candidate)
acceptance = validate_candidate(candidate, surface, g1)
mesh = publish(candidate, acceptance)  // 未通过则拒绝发布
export_mesh(mesh, format_policy)
```

一条流程如果只能画出来，却无法写出这些引用和检查如何传递，接口就还没有定到能协作的程度。具体 SDK 可采用异常或 `Result<T>`，但状态检查、版本绑定和原始诊断不能省略。

## 12. 选型、验证与实施顺序

### 12.1 有条件的选型建议

| 领域 | 首轮验证路线 | 达到什么条件才能定下来 |
|---|---|---|
| CAD 主后端 | OCCT 8.0.2 | 读入、受控修复、裁剪面查询和带关联离散通过样例 |
| CAD 第二后端 | SMLib / USD BRep 1.0.2 | 同一契约可适配；进程策略和格式边界清楚 |
| 网格主存储 | Geogram 1.10.2 + 平台逻辑 schema | 表面/体、属性、重排、复制和编辑成本满足需求 |
| 精确谓词与交构造 | CGAL/Geogram 按操作验证 | 符号语义、SOS、交点精度与许可依赖清楚 |
| 空间查询 | Geogram/CGAL 分别测构建与查询 | 查询正确、版本失效可靠、规模和内存可接受 |
| 半边视图 | 先定公共拓扑访问，再选择具体实现 | 能表达 P2 操作；非流形诊断和 ID 映射可靠 |
| 八叉树 | 公共结构 + 晋峰算法对接 | 一个三角形到叶子关联与切割交换样例跑通 |

这里的“主”指第一轮投入顺序。源码可获得、功能列表较多或许可证较宽松，都不足以单独证明工程适用性。

### 12.2 必须覆盖的验证案例（本轮尚未执行）

| 案例 | 要检验的问题 | 通过标准/记录 |
|---|---|---|
| 毫米 STEP 与米制同形模型 | 单位和变换 | 统一单位后的尺寸/查询一致，来源可追踪 |
| 带孔平面最近点 | 支撑面与裁剪面区别 | 孔洞中投影不得被当成面内点；裁剪最近点落边界 |
| 圆柱/球/环面与接缝 | 周期、多 UV、退化边 | 拓扑使用不丢失，离散与几何关联可解释 |
| 相邻但不接触的两片薄壁 | 顶点合并政策 | 不因距离近就错误合并不相连对象 |
| 破损壳体的有限修复 | 修复政策与误报 | 保留原模型，独立后验检查，记录未修复项 |
| 共面、共边、点接触三角形 | 交集分类 | Empty/Point/Segment/Polygon 与参考结果一致 |
| 零面积与近退化图元 | 鲁棒性和错误 | 无崩溃；显式拒绝或按已声明降维处理 |
| 近共圆/共球点 | 精确谓词与 SOS | 真零、符号和扰动模式可区分且一致 |
| 网格删除、压缩和重排 | 稳定 ID、属性与视图 | 外部 ID 不错位，旧视图失效、标签随实体迁移 |
| 改坐标后复用旧 BVH | 索引版本 | 返回 StaleReference 或显式重建，不静默用旧树 |
| 含孔边界到四面体 | 几何/拓扑/标签传递 | 边界一致、无漏面，区域与边界组可回查 |
| 四面体共享面与负体积 | 局部顺序和邻接 | 共享面关系一致；倒置有明确诊断 |
| 八叉树跨层邻居和极限深度 | 结构与编码限制 | 邻域可核对；越界/溢出被拒绝 |
| 三角形仅接触叶子边界 | 保守关联 | 不漏掉潜在交图元；可区分候选与真实相交 |
| 后端并发、取消和清理 | L1 实际能力 | 无共享状态破坏；释放和取消行为符合声明 |
| 读写往返与导出属性 | 格式损失 | 数值、连接和可支持标签一致；丢失项有报告 |

建议几何查询使用解析形体作为可计算真值，三角形交使用精确参考结果，版本/ID 使用前后映射核对。性能测试与正确性测试分开；不能用“几次运行没崩溃”证明线程安全，也不能用两个库结果一致代替退化问题的参考真值。

### 12.3 怎样做有意义的规模测试

每次记录固定提交、编译器与编译选项、精度、线程数、硬件、数据摘要、模型尺度和容差。按顶点数/三角形数/单元数逐级增加，并包含高长宽比、密集接近和退化比例等困难输入。

分别测量：读入与修复、CAD 表面离散、后端数据转换、索引构建、批量查询、候选复制/编辑、导出。记录总耗时、峰值内存、复制字节数、失败率和准确性；查询注明数量、分布和是否预热。别把索引预处理时间从一边排除、另一边计入，然后宣称速度更优。

本轮没有这些实测值，也没有据此断言哪一个库最快。这里给出的是实验口径，避免后续选型只比较不一致的示例程序。

### 12.4 对应会议三到四周的工作建议

| 阶段 | 主要工作 | 可评审交付物 |
|---|---|---|
| 第 1 周：先定语义 | 与三方向收集最小输入输出；定单位、ID、视图、错误、修复边界 | 接口 v0.1、责任表、各方向一个样例；先试少量接口 |
| 第 2 周：主 CAD 纵向原型 | OCCT 读入→检查→有限修复→边界离散；保存 CAD 关联 | 可复现样例、报告、表面网格；与子晴完成首次对接 |
| 第 3 周：共享数据与计算 | 网格属性/候选机制、谓词/求交/索引；P2 半边与 P6 树对接 | 退化测试、失效验证、一个四面体和一个八叉树样例 |
| 第 4 周：收敛而非扩张 | 第二 CAD 后端试配、复制与规模测量，修改契约 | 接口 v0.2、采用/暂缓结论、最小闭环状态和问题清单 |

这是对会议节奏的实施建议，不是会议已批准的逐日排期。若工作量超出，先保证主闭环与语义正确，第二后端不阻塞全部设计，但其已知约束应提前纳入接口。[M1]

## 13. 下次汇报可以怎样讲，哪些需要团队拍板

### 13.1 15 分钟内的建议讲法

| 时间 | 讲什么 | 听众应带走的结论 |
|---|---|---|
| 0–2 分钟 | 新会议责任与最小闭环 | 沈杰交付共用结构和接口，复用 CAD 内核 |
| 2–6 分钟 | 四项目架构，每个约一分钟 | CGAL 管几何计算；Geogram 借鉴 Mesh；OCCT/SMLib 提供 CAD 能力 |
| 6–10 分钟 | 我们的基础层图与关键接口 | 数据、查询、编辑、版本怎样连接后续算法 |
| 10–13 分钟 | BRep 到四面体的一条流程 | 每步谁负责、拿到什么输出、怎样判断成功 |
| 13–15 分钟 | 待确认项与下一步原型 | 哪些可先实施，哪些需要算法负责人给出样例 |

不要逐条念所有 API。重点讲清三个具体问题：**算法如何知道节点属于哪个 CAD 面；改完网格后旧索引为何不能继续用；CAD 三角化之后谁负责生成四面体。**这些问题能把架构模块与实际协作联系起来。

### 13.2 需要确认的六个决定

1. **权威数据与工作区：**是否认可“统一逻辑契约 + 一个权威状态 + 可转换的后端工作区”，第一版用复制候选实现回退？
2. **P1/P3 输入条件：**子晴需要三角边界达到哪些水密、流形、特征与区域条件？CAD 自带三角化不满足时，整理/重新生成的接口如何分工？
3. **P2 操作需求：**文涛需要哪些半边编辑操作，是否接收混合三角/四边形，奇异点如何表达？
4. **P6 结构需求：**晋峰需要什么邻居关系、平衡条件、最大深度，以及一个切割多面体交换样例？
5. **修复与验收边界：**允许修复哪些问题、最大容差多少、谁决定接受修复后的几何变化与标签映射？
6. **格式与首批模型：**先支持 STEP、OCCT 原生 BRep 和哪一种网格格式；内部长度单位、边界组与区域字段采用什么约定？

这些是定接口所需的技术决定，不应阻止基础层先实现可撤销的读入、查询和数据视图原型。

### 13.3 沈杰最终需要交付的基础层清单

- 一份版本化公共接口与数据 schema：ID、单位、容差、所有权、错误、版本失效、后端能力。
- 一条复用 CAD 内核的读入—检查—有限修复—表面离散通路，以及带 CAD 关联的网格输出。
- 可被 P1/P2/P3 使用的表面/体数据与属性、半边/邻接视图和候选修改机制。
- 精确谓词、三角形求交、空间索引、最近点等公共计算接口及退化验证。
- 可被 P6 使用的八叉树数据、邻居与三角形关联，附清楚的转换算法边界。
- 一套可复现的小模型和规模验证记录，说明能力已经验证到什么程度、哪些仍未覆盖。

## 14. 术语、证据与复现资料

### 14.1 常用术语

| 术语 | 本报告中的含义 |
|---|---|
| BRep | 用边界的几何和拓扑描述形体；并非单一文件格式 |
| 支撑曲面 / 裁剪面 | 数学曲面本体 / 由边界环限定的有效面区域 |
| pcurve / UV | CAD 边在某个面参数域中的曲线 / 参数坐标 |
| use | 某个几何拓扑实体在特定面、环或壳中的一次有方向使用 |
| 半边 | 表面网格边的有向使用关系，支持邻域与边界遍历 |
| 谓词 / 构造 | 判断几何关系的符号或真假 / 计算交点等新几何对象 |
| SOS | 符号扰动，用一致规则打破部分退化，不等于原输入本身非退化 |
| BVH / AABB | 包围体层次 / 轴对齐包围盒，可加速图元查询 |
| 水密性 | 边界没有裂缝或缺口；实际验收还需检查流形、朝向、自交等条件 |
| candidate | 尚未作为认可状态发布的修改结果 |
| revision / layout | 对象内容版本 / 内部数组排列与视图版本 |
| tessellation | 将 CAD 边界等连续对象离散为面片，不等于生成体网格 |

### 14.2 本地任务依据与资料目录

- [12-01 网格会议纪要][M1]：责任、近期范围、最小闭环和时间安排的来源。
- [AI 原生网格生成架构][M2]：L1–L9 分层与共享状态设想的来源。本报告没有直接改写该原文件。
- [`foundation-source-index-20261204.json`](foundation-source-index-20261204.json)：所有外部资料的 URL、固定提交及可用的本地摘录说明。
- [`repositories.json`](foundation-repositories.json)：本轮仓库与版本基线；不是依赖锁文件或已编译清单。
- `sources/`：已存档的官方文档文本或固定源码摘录。大文件摘录保留上游行号，完整内容以固定提交链接为准；归档哈希仅验证本地归档内容。
- `figures/`：六幅本报告重绘的 SVG 图；`report.html` 与构建脚本用于复现 PDF。

### 14.3 引用方法与研究限制

正文方括号编号链接到官方文档或固定提交源码。以下索引给出编号与标题；对外部项目结构的事实判断均应沿编号核查。全文架构图为本报告按资料重新绘制，不是项目官方原图。

本报告覆盖接口设计所需的关键对象和行为，不是四个库的完整 API 手册。未执行全库构建、跨后端一致性测试、性能基准或模型集成验收。版本升级后尤其需要重查线程规则、返回状态、许可与已知问题。本文中的采用路线、平台接口、验收案例与排期均为设计建议。

<!-- SOURCE_INDEX -->

#### CGAL 官方资料

| 编号 | 官方文档 / 固定版本源码 |
|---|---|
| C1 | [CGAL 总体设计与线程约束](https://doc.cgal.org/latest/Manual/preliminaries.html) |
| C2 | [CGAL 几何 Kernel](https://doc.cgal.org/latest/Kernel_23/index.html) |
| C3 | [CGAL EPICK](https://doc.cgal.org/latest/Kernel_23/classCGAL_1_1Exact__predicates__inexact__constructions__kernel.html) |
| C4 | [CGAL EPECK](https://doc.cgal.org/latest/Kernel_23/classCGAL_1_1Exact__predicates__exact__constructions__kernel.html) |
| C5 | [CGAL Surface_mesh](https://doc.cgal.org/latest/Surface_mesh/index.html) |
| C6 | [CGAL AABB tree](https://doc.cgal.org/latest/AABB_tree/index.html) |
| C7 | [CGAL Spatial searching](https://doc.cgal.org/latest/Spatial_searching/index.html) |
| C8 | [CGAL intersection 返回类型](https://doc.cgal.org/latest/Kernel_23/group__intersection__linear__grp.html) |
| C9 | [CGAL 三维三角剖分数据结构](https://doc.cgal.org/latest/TDS_3/index.html) |
| C10 | [CGAL 逐包许可说明](https://www.cgal.org/license.html) |
| C11 | [CGAL Surface_mesh 固定头文件](https://github.com/CGAL/cgal/blob/28811b671a12b5caa9e3688569dadbc6b3728fe6/Surface_mesh/include/CGAL/Surface_mesh/Surface_mesh.h) |
| C12 | [CGAL EPICK 固定头文件](https://github.com/CGAL/cgal/blob/28811b671a12b5caa9e3688569dadbc6b3728fe6/Kernel_23/include/CGAL/Exact_predicates_inexact_constructions_kernel.h) |
| C13 | [CGAL AABB_tree 固定头文件](https://github.com/CGAL/cgal/blob/28811b671a12b5caa9e3688569dadbc6b3728fe6/AABB_tree/include/CGAL/AABB_tree.h) |
| C14 | [CGAL Spatial_searching 固定头文件](https://github.com/CGAL/cgal/blob/28811b671a12b5caa9e3688569dadbc6b3728fe6/Spatial_searching/include/CGAL/Kd_tree.h) |

#### Geogram 官方资料

| 编号 | 官方文档 / 固定版本源码 |
|---|---|
| G1 | [Geogram 架构与模块](https://brunolevy.github.io/geogram/index.html) |
| G2 | [Geogram Mesh 数据结构说明](https://github.com/BrunoLevy/geogram/wiki/Mesh) |
| G3 | [Geogram Mesh 结构](https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh.h) |
| G4 | [Geogram 属性系统](https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/basic/attributes.h) |
| G5 | [Geogram 鲁棒谓词与 SOS](https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/numerics/predicates.h) |
| G6 | [Geogram 运行时与 parallel_for](https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/basic/process.h) |
| G7 | [Geogram AABB 数据与重排策略](https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh_AABB.h) |
| G8 | [Geogram 网格修复接口](https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh_repair.h) |
| G9 | [Geogram 文件接口](https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh_io.h) |
| G10 | [Geogram 固定版本许可](https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/LICENSE) |
| G11 | [Geogram AABB 初始化实现](https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh_AABB.cpp) |

#### OCCT 官方资料

| 编号 | 官方文档 / 固定版本源码 |
|---|---|
| O1 | [OCCT 8.0.2 模块总览](https://occt3d.com/dev/doc/overview/html/index.html) |
| O2 | [OCCT Modeling Data](https://occt3d.com/dev/doc/overview/html/occt_user_guides__modeling_data.html) |
| O3 | [OCCT Shape Healing](https://occt3d.com/dev/doc/overview/html/occt_user_guides__shape_healing.html) |
| O4 | [OCCT 表面三角化说明](https://occt3d.com/dev/doc/overview/html/occt_user_guides__mesh.html) |
| O5 | [OCCT STEP 读入](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/DataExchange/TKDESTEP/STEPControl/STEPControl_Reader.hxx) |
| O6 | [OCCT XDE 语义读入](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/DataExchange/TKDESTEP/STEPCAFControl/STEPCAFControl_Reader.hxx) |
| O7 | [OCCT BRepMesh 表面三角化](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKMesh/BRepMesh/BRepMesh_IncrementalMesh.hxx) |
| O8 | [OCCT BRepMesh 参数](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKMesh/IMeshTools/IMeshTools_Parameters.hxx) |
| O9 | [OCCT 三角化存储](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/FoundationClasses/TKMath/Poly/Poly_Triangulation.hxx) |
| O10 | [OCCT 几何与网格关联访问](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingData/TKBRep/BRep/BRep_Tool.hxx) |
| O11 | [OCCT CAD 修复](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKShHealing/ShapeFix/ShapeFix_Shape.hxx) |
| O12 | [OCCT CAD 有效性检查](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKTopAlgo/BRepCheck/BRepCheck_Analyzer.hxx) |
| O13 | [OCCT 裁剪面分类](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKTopAlgo/BRepClass/BRepClass_FaceClassifier.hxx) |
| O14 | [OCCT 面到形状最近距离](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKTopAlgo/BRepExtrema/BRepExtrema_DistShapeShape.hxx) |
| O15 | [OCCT 曲面投影](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKGeomAlgo/GeomAPI/GeomAPI_ProjectPointOnSurf.hxx) |
| O16 | [OCCT TopoDS 对象共享与朝向](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingData/TKBRep/TopoDS/TopoDS_Shape.hxx) |
| O17 | [OCCT 并行执行](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/FoundationClasses/TKernel/OSD/OSD_Parallel.hxx) |
| O18 | [OCCT 内存分配](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/FoundationClasses/TKernel/NCollection/NCollection_BaseAllocator.hxx) |
| O19 | [OCCT 修复重替换映射](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKShHealing/ShapeBuild/ShapeBuild_ReShape.hxx) |
| O20 | [OCCT LGPL 文本](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/LICENSE_LGPL_21.txt) |
| O21 | [OCCT 附加例外](https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/OCCT_LGPL_EXCEPTION.txt) |

#### SMLib / USD BRep 官方资料

| 编号 | 官方文档 / 固定版本源码 |
|---|---|
| S1 | [SMLib USD BRep 1.0.2 功能与示例](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/README.md) |
| S2 | [SMLib USD BRep 1.0.2 许可证](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/LICENSE) |
| S3 | [SMLib USD BRep 已知问题](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/KNOWN_ISSUES.md) |
| S4 | [SMLib SMLib Context](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmContext.h) |
| S5 | [SMLib SMLib 内存管理](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmMemory.h) |
| S6 | [SMLib SMLib BRep](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmBrep.h) |
| S7 | [SMLib SMLib Face](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmFace.h) |
| S8 | [SMLib SMLib Edgeuse](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmEdgeuse.h) |
| S9 | [SMLib 高层公共类型](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiTypes.h) |
| S10 | [SMLib 高层 C++ 函数接口 通用入口](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiGeneral.h) |
| S11 | [SMLib 高层 C++ 函数接口 几何查询](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiQueries.h) |
| S12 | [SMLib 高层 C++ 函数接口 修复](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiHeal.h) |
| S13 | [SMLib 高层 C++ 函数接口 导入导出](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiImportExport.h) |
| S14 | [SMLib 高层 C++ 函数接口 Tessellation 参数](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiTessellationParams.h) |
| S15 | [SMLib SMLib 线程局部存储](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmThreadLocalStorage.h) |
| S16 | [SMLib USD BRep 构建要求](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/BUILDING.md) |
| S17 | [SMLib 高层 BRep 与三角化接口](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiBrep.h) |
| S18 | [SMLib 官方并发约束说明](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/.agents/operations/concurrency.md) |
| S19 | [USD BRep OCCT BRep 格式转换说明](https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/tools/occt_to_usd/README.md) |

[M1]: meeting-foundation-scope-20261201.md "2026-12-01 会议纪要"
[M2]: ../index.html#plan "现有九层架构"
[C1]: https://doc.cgal.org/latest/Manual/preliminaries.html "CGAL 总体设计与线程约束"
[C2]: https://doc.cgal.org/latest/Kernel_23/index.html "CGAL 几何 Kernel"
[C3]: https://doc.cgal.org/latest/Kernel_23/classCGAL_1_1Exact__predicates__inexact__constructions__kernel.html "CGAL EPICK"
[C4]: https://doc.cgal.org/latest/Kernel_23/classCGAL_1_1Exact__predicates__exact__constructions__kernel.html "CGAL EPECK"
[C5]: https://doc.cgal.org/latest/Surface_mesh/index.html "CGAL Surface_mesh"
[C6]: https://doc.cgal.org/latest/AABB_tree/index.html "CGAL AABB tree"
[C7]: https://doc.cgal.org/latest/Spatial_searching/index.html "CGAL Spatial searching"
[C8]: https://doc.cgal.org/latest/Kernel_23/group__intersection__linear__grp.html "CGAL intersection 返回类型"
[C9]: https://doc.cgal.org/latest/TDS_3/index.html "CGAL 三维三角剖分数据结构"
[C10]: https://www.cgal.org/license.html "CGAL 逐包许可说明"
[C11]: https://github.com/CGAL/cgal/blob/28811b671a12b5caa9e3688569dadbc6b3728fe6/Surface_mesh/include/CGAL/Surface_mesh/Surface_mesh.h "CGAL Surface_mesh 固定头文件"
[C12]: https://github.com/CGAL/cgal/blob/28811b671a12b5caa9e3688569dadbc6b3728fe6/Kernel_23/include/CGAL/Exact_predicates_inexact_constructions_kernel.h "CGAL EPICK 固定头文件"
[C13]: https://github.com/CGAL/cgal/blob/28811b671a12b5caa9e3688569dadbc6b3728fe6/AABB_tree/include/CGAL/AABB_tree.h "CGAL AABB_tree 固定头文件"
[C14]: https://github.com/CGAL/cgal/blob/28811b671a12b5caa9e3688569dadbc6b3728fe6/Spatial_searching/include/CGAL/Kd_tree.h "CGAL Spatial_searching 固定头文件"
[G1]: https://brunolevy.github.io/geogram/index.html "Geogram 架构与模块"
[G2]: https://github.com/BrunoLevy/geogram/wiki/Mesh "Geogram Mesh 数据结构说明"
[G3]: https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh.h "Geogram Mesh 结构"
[G4]: https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/basic/attributes.h "Geogram 属性系统"
[G5]: https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/numerics/predicates.h "Geogram 鲁棒谓词与 SOS"
[G6]: https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/basic/process.h "Geogram 运行时与 parallel_for"
[G7]: https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh_AABB.h "Geogram AABB 数据与重排策略"
[G8]: https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh_repair.h "Geogram 网格修复接口"
[G9]: https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh_io.h "Geogram 文件接口"
[G10]: https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/LICENSE "Geogram 固定版本许可"
[O1]: https://occt3d.com/dev/doc/overview/html/index.html "OCCT 8.0.2 模块总览"
[O2]: https://occt3d.com/dev/doc/overview/html/occt_user_guides__modeling_data.html "OCCT Modeling Data"
[O3]: https://occt3d.com/dev/doc/overview/html/occt_user_guides__shape_healing.html "OCCT Shape Healing"
[O4]: https://occt3d.com/dev/doc/overview/html/occt_user_guides__mesh.html "OCCT 表面三角化说明"
[O5]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/DataExchange/TKDESTEP/STEPControl/STEPControl_Reader.hxx "OCCT STEP 读入"
[O6]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/DataExchange/TKDESTEP/STEPCAFControl/STEPCAFControl_Reader.hxx "OCCT XDE 语义读入"
[O7]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKMesh/BRepMesh/BRepMesh_IncrementalMesh.hxx "OCCT BRepMesh 表面三角化"
[O8]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKMesh/IMeshTools/IMeshTools_Parameters.hxx "OCCT BRepMesh 参数"
[O9]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/FoundationClasses/TKMath/Poly/Poly_Triangulation.hxx "OCCT 三角化存储"
[O10]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingData/TKBRep/BRep/BRep_Tool.hxx "OCCT 几何与网格关联访问"
[O11]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKShHealing/ShapeFix/ShapeFix_Shape.hxx "OCCT CAD 修复"
[O12]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKTopAlgo/BRepCheck/BRepCheck_Analyzer.hxx "OCCT CAD 有效性检查"
[O13]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKTopAlgo/BRepClass/BRepClass_FaceClassifier.hxx "OCCT 裁剪面分类"
[O14]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKTopAlgo/BRepExtrema/BRepExtrema_DistShapeShape.hxx "OCCT 面到形状最近距离"
[O15]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKGeomAlgo/GeomAPI/GeomAPI_ProjectPointOnSurf.hxx "OCCT 曲面投影"
[O16]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingData/TKBRep/TopoDS/TopoDS_Shape.hxx "OCCT TopoDS 对象共享与朝向"
[O17]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/FoundationClasses/TKernel/OSD/OSD_Parallel.hxx "OCCT 并行执行"
[O18]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/FoundationClasses/TKernel/NCollection/NCollection_BaseAllocator.hxx "OCCT 内存分配"
[O19]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/src/ModelingAlgorithms/TKShHealing/ShapeBuild/ShapeBuild_ReShape.hxx "OCCT 修复重替换映射"
[O20]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/LICENSE_LGPL_21.txt "OCCT LGPL 文本"
[O21]: https://github.com/Open-Cascade-SAS/OCCT/blob/83f9abe9477af36e4ca218e1468068aed052779f/OCCT_LGPL_EXCEPTION.txt "OCCT 附加例外"
[S1]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/README.md "SMLib USD BRep 1.0.2 功能与示例"
[S2]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/LICENSE "SMLib USD BRep 1.0.2 许可证"
[S3]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/KNOWN_ISSUES.md "SMLib USD BRep 已知问题"
[S4]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmContext.h "SMLib SMLib Context"
[S5]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmMemory.h "SMLib SMLib 内存管理"
[S6]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmBrep.h "SMLib SMLib BRep"
[S7]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmFace.h "SMLib SMLib Face"
[S8]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmEdgeuse.h "SMLib SMLib Edgeuse"
[S9]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiTypes.h "SMLib 高层公共类型"
[S10]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiGeneral.h "SMLib 高层 C++ 函数接口 通用入口"
[S11]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiQueries.h "SMLib 高层 C++ 函数接口 几何查询"
[S12]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiHeal.h "SMLib 高层 C++ 函数接口 修复"
[S13]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiImportExport.h "SMLib 高层 C++ 函数接口 导入导出"
[S14]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiTessellationParams.h "SMLib 高层 C++ 函数接口 Tessellation 参数"
[S15]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SMLib/inc/SmThreadLocalStorage.h "SMLib SMLib 线程局部存储"
[S16]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/BUILDING.md "SMLib USD BRep 构建要求"
[G11]: https://github.com/BrunoLevy/geogram/blob/4a80bf36d5c0662931c95c69b787868d5c419138/src/lib/geogram/mesh/mesh_AABB.cpp "Geogram AABB 初始化实现"
[S17]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/source/SM_API/inc/SmApiBrep.h "SMLib 高层 BRep 与三角化接口"
[S19]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/tools/occt_to_usd/README.md "USD BRep OCCT BRep 格式转换说明"
[S18]: https://github.com/NVIDIA-Omniverse/usd-brep/blob/9701dd0cf4b8f4fe379290b3032e9407deb220df/.agents/operations/concurrency.md "SMLib 官方并发约束说明"
