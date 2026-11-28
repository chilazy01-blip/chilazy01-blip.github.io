# 开源网格项目架构与本平台方案对照

日期：2026 年 11 月 28 日。

本文比较 MeshKit、SALOME/SMESH、Gmsh、Foam-Agent 和 MADA 的模块组织、数据表示、执行流程、质量检查与失败恢复，并对照[本平台九层架构](../index.html#plan)和[执行计划](../index.html#plan)。

核心判断：MeshKit 与 SALOME 更适合对照我们的网格数据和算子基础设施，Foam-Agent 与 MADA 更适合对照智能规划和工具编排，Gmsh 则适合对照一个几何与网格引擎内部怎样组织。我们的方案试图把这些职责放在一组统一契约之下，尤其强调候选网格经过质量门后才能成为已接受版本。这个约束组合仍是设计目标，不能与其他项目已有实现直接作性能或可靠性高低的比较。

对照依据是固定提交的关键源码与官方文档，未进行构建、运行或性能测量。“不同”指所检查的核心接口和执行路径不同，不表示对方无法通过扩展实现同样机制。完整文件与版本记录见[来源索引](source-index.json)。

## 1 比较范围与我们的基准架构

### 1.1 选择这些项目的原因

| 对象 | 软件主要围绕什么组织 | 适合比较的部分 |
| --- | --- | --- |
| MeshKit | 网格操作 MeshOp 及其依赖图 | 算子接口、算子 DAG、共享数据接口 |
| SALOME/SMESH | 几何实体、子网格、算法和参数假设 | 多引擎集成、几何与网格关联、计算状态传播 |
| Gmsh | 几何模型 GModel 与其所属网格 | 几何适配、引擎内部数据模型、生成与优化 API |
| Foam-Agent | CFD 工作流状态、文件、脚本和外部程序 | 意图解析、规划、纠错、运行记录、恢复 |
| MADA 及 MADA Tools | 智能体、工具服务和会话 | 通用智能编排、MCP 接入、会话与任务管理 |

PAMF 的公开材料包括论文摘要、PyMAPDL 建模与网格代码、提示词，适合参考生成与误差预测的反馈思路；不足以据此恢复一个完整通用平台的内部架构。因此放在第 8 节补充说明。MeshExpert 本轮只具备摘要级依据，不纳入源码架构矩阵。上一轮提到的商业产品也不进入本轮源码对照。

### 1.2 我们方案的核心对象与责任

九层的比较基准可以压缩为三部分：

- 数据面 L1 至 L6：运行时、精确谓词、几何适配、网格数据库、算子、质量门。
- 控制面 L7 至 L8：执行编排与智能规划。
- 接入面 L9：对话、工作台、API、SDK 和求解器格式。

```mermaid
flowchart LR
  U["用户或 API"] --> P["L8 智能规划"]
  P --> S["MeshSpec 与算子 DAG"]
  S --> E["L7 执行编排"]
  E --> O["L5 算子"]
  V["L4 已接受快照 Vn"] --> O
  O --> C["候选快照"]
  C --> Q["L6 独立质量门"]
  Q -->|通过| N["提交 Vn+1"]
  Q -->|失败证据| P
  N --> X["L9 导出"]
```

图中 L1 至 L3 为底层支撑，省略了具体连线。四个主要契约分别约束：

| 契约 | 在我们的设计中约束什么 |
| --- | --- |
| MeshSpec | 用户究竟要求怎样的网格，采用领域语言，避免直接暴露引擎选项 |
| 算子接口 | 操作名称和版本、输入输出快照、参数与预算 |
| QualityReport | 独立核验的逐项结论、适用性、失败定位与证据 |
| RunRecord | 输入、规格、引擎和规则版本，以及执行与报告引用 |

这里需要特别区分两个意思：统一“算子边界上的网格表示”，以及要求外部引擎内部也直接使用我们的数据库。前者可以通过适配器实现；后者通常需要改造引擎。第一阶段进程外调用 Gmsh 时，其内部仍会有自己的模型和内存布局。

## 2 MeshKit 的算子图架构

### 2.1 模块与数据怎样连接

MeshKit 最接近我们的“算子库加执行图”。MeshOp 继承 GraphNode，主要执行入口是 setup_this 和 execute_this；ModelEnt 关联几何实体、网格实体集合、网格状态与尺寸函数。几何、网格及两者关联通过 iGeom、iMesh/MOAB、iRel 等接口访问。[MeshOp][MK_op]、[GraphNode][MK_node]、[ModelEnt][MK_ent]、[数据接口][MK_interfaces]

```mermaid
flowchart TD
  A["应用程序与网格要求"] --> K["MKCore 与 MKGraph"]
  K --> S["setup 阶段补齐前置操作"]
  S --> D["MeshOp 依赖 DAG"]
  D --> E["execute 按拓扑顺序调用"]
  E --> O["具体网格或处理算子"]
  O <--> M["ModelEnt"]
  M --> G["iGeom 几何"]
  M --> B["MOAB 与 iMesh 网格"]
  M --> R["iRel 关联"]
```

一次体网格请求可以在准备阶段补出面网格、边网格等前置节点；执行阶段再按依赖顺序运行。MeshKit 的图节点可以代表生成、优化或细化等操作，并不局限于 B-Rep 实体本身。源码中的 execute 使用拓扑排序后依次调用 execute_this；这说明图表达了依赖，但不能把它直接解读为已具备我们的任务并行调度器。[图构造与执行][MK_graph]

### 2.2 与我们方案的主要区别

| 方面 | MeshKit | 我们的设计目标 |
| --- | --- | --- |
| 谁补齐操作图 | 应用程序和各 MeshOp 的 setup 逻辑 | L8 根据 MeshSpec 与能力档案规划，L7 执行 |
| 数据共享 | 多个算子操作共享的几何与网格数据库 | 算子只读已接受快照，写候选快照 |
| 算子契约 | 以 C++ 对象、实体选择、setup/execute 为中心 | 另要求算子版本、预算、快照类型与质量验收 |
| 结果接受 | 操作更新数据库与实体状态 | 独立质量门决定是否接受候选版本 |
| 局部变化 | 图依赖有助于确定哪些操作需要重执行 | 除重执行外，还要求保留可回退的已接受版本 |

**同名的 commit 需要按实现理解。** ModelEnt::commit_mesh 把输入网格实体加入对应 MOAB 集合，再更新 meshedState；该函数没有质量报告或版本快照参数。它与我们的“全部适用必检项通过后提交候选版本”具有不同语义。[commit_mesh 实现][MK_commit]

可借鉴的是 MeshOp 的粒度、自动补齐前置依赖的方式，以及几何和网格关联接口。DAG 和共享网格数据本身已有明确技术前身；我们的新增约束需要体现在快照、版本与验收协议里。

## 3 SALOME 和 SMESH 的插件与子网格架构

### 3.1 平台接口与网格核心分开

SALOME 提供交互与平台集成，SMESH 提供网格能力。GUI 和 Python API 经接口层访问 SMESH；经典接口包括 CORBA/IDL 包装，同时代码中也存在会话与无会话等路径。算法插件由算法对象和参数假设 Hypothesis 构成，通常还包含接口包装、工厂和界面资源。[插件开发说明][SM_plugins]、[SMESH 接口层][SM_interfaces]

```mermaid
flowchart TD
  U["GUI 与 smeshBuilder Python API"] --> I["接口层与 Study 管理"]
  I --> G["SMESH_Gen 计算入口"]
  G --> M["SMESH_Mesh 与 SMESH_subMesh"]
  H["算法与 Hypothesis 参数"] --> M
  M --> A["标准算法或插件算法"]
  A --> D["SMESHDS_Mesh"]
  D --> B["SMDS_Mesh 与网格存储"]
  D --> C["TopoDS_Shape 及几何关联"]
  D --> Q["Controls 质量度量与筛选"]
```

三层名称容易混淆，但职责不同：

| 类型 | 主要职责 |
| --- | --- |
| SMDS_Mesh | 节点、单元和连接等网格数据；本次版本的头文件明确说明实际坐标、单元定义和反向连接存于 vtkUnstructuredGrid |
| SMESHDS_Mesh | 在基础网格之上增加待网格化几何、子形状关联、假设、分组等信息 |
| SMESH_Mesh 与 SMESH_subMesh | 管理算法、子网格、计算状态与依赖 |
| SMESH_Gen | 协调计算、检查算法状态、取消等操作 |

这些职责可以在[SMDS_Mesh][SM_smds]、[SMESHDS_Mesh][SM_data]和[计算入口][SM_gen]中直接对应。

### 3.2 执行主要围绕几何和子网格依赖

用户或脚本把算法与参数假设分配到整体几何或子形状。算法通过 CheckHypothesis 检查适用参数，通过 Compute 生成网格。子网格维护 NO_ALGO、MISSING_HYP、HYP_OK 等算法状态，以及 NOT_READY、READY_TO_COMPUTE、COMPUTE_OK、FAILED_TO_COMPUTE 等计算状态；参数变化或清理会沿相关子网格传播。[算法接口][SM_algo]、[状态定义][SM_state]、[依赖更新][SM_state_impl]

不能把这种过程一概写成“点到边到面到体”的固定流水线。SMESH_Gen 还专门处理不需要先离散边界的多维算法，以及是否支持子网格等情况。它的执行顺序受到几何、算法能力和局部设置共同影响。[Compute 实现][SM_gen]

### 3.3 与我们方案的主要区别

| 方面 | SALOME/SMESH | 我们的设计目标 |
| --- | --- | --- |
| 参数表达 | 绑定到几何和算法的 Hypothesis，允许插件专有参数 | 引擎中立的 MeshSpec，再翻译成后端参数 |
| 依赖组织 | 几何子形状、子网格状态及算法特性 | 显式的通用算子 DAG |
| 数据更新 | 算法通过网格对象增删节点、单元及关联 | 在候选快照上更新，通过质量门后接受 |
| 质量能力 | Controls 数值度量、谓词和筛选，可用于检查和分组 | 同时要求任务适用规则、逐项证据及提交权限 |
| 平台保存 | Study、网格导出、Python 过程记录等 | 另要求每次运行与规则、算子、数据版本对应 |

SMESH 已有独立于具体生成算法的质量度量模块，包括体积、长宽比、扭曲、scaled Jacobian 等。因此不能把它描述为“没有独立质量检查”。差别在于，现有算法 Compute 状态和 Controls 接口，并未直接等同于我们规定的“统一任务验收报告决定版本提交”。[Controls 定义][SM_controls]

它最值得参考的是多引擎怎样接入同一套几何与网格对象，以及子网格变化如何影响依赖对象。插件接口相同也不代表参数含义已经跨引擎统一。

## 4 Gmsh 的几何模型与网格引擎架构

### 4.1 模型对象连接几何和网格

Gmsh 的官方开发说明把核心代码分为几何、网格、求解器连接、后处理及公共数值支撑，并单列 API、脚本解析和图形界面。几何侧以 GModel 和 GEntity 派生类组织点、曲线、曲面与体；网格单元由 MElement 派生类型表示，节点由 MVertex 表示。[开发说明][G_guide]、[GModel][G_model]、[MElement][G_element]

```mermaid
flowchart TD
  U["GUI 或脚本或 API"] --> C["命令与参数"]
  C --> K["内置几何或 OpenCASCADE 等表示"]
  K -->|synchronize| M["GModel 与 GEntity"]
  M --> A["网格生成与优化算法"]
  A --> N["实体所属的节点与单元"]
  N --> Q["质量查询与后处理"]
  N --> X["文件输出"]
```

GEntity 持有所属模型、网格顶点和 Physical Groups 等信息。这个结构把网格与几何分类紧密关联，便于表面、体和边界分组的处理。[GEntity 数据成员][G_entity]

### 4.2 与我们方案的主要区别

Gmsh 的 generate、optimize、refine 等 API 作用于当前模型；getElementQualities 查询单元质量。它们提供生成、修改和评价能力，但这些调用的参数和生命周期，并不是我们的“快照输入—候选输出—独立报告—提交”协议。[生成与优化 API][G_generate]、[质量查询 API][G_quality]

另一个容易混淆的名称是 synchronize。它把内置或 OCCT 几何表示中的实体同步到 Gmsh 模型，使其他模块可见；这不表示几何已经通过任务质量验收，也不表示创建了不可变的网格版本。[OCCT synchronize API][G_sync]

对第一阶段集成而言，Gmsh 可以承接一个较粗的网格生成算子。平台在进程边界翻译 MeshSpec、传入几何、读取网格与标签，再独立检查结果。后续如果要替换其内部某一步，就需要进一步处理该算法与 GModel、GEntity、尺寸场及已有网格之间的依赖；它不是天然可拔出的平台算子。

## 5 Foam-Agent 的工作流与文件架构

### 5.1 当前源码的流程图是预先定义的

本次源码中，create_foam_agent_graph 使用 LangGraph StateGraph 注册准备、网格规划、三类网格执行、求解规划、文件写入、静态审查、运行、纠错和可视化节点，再通过条件路由连接它们。外层流程可以回跳，所以它不是一张始终无环的图。[工作流构造][F_graph]、[路由][F_router]

```mermaid
flowchart TD
  U["自然语言或已有算例"] --> P["Preparation"]
  P --> MP["Meshing Planner"]
  MP --> MB["Standard 或 Gmsh 或 Custom"]
  MB -->|网格错误| MR["Mesh Reviewer"]
  MR --> MP
  MB -->|交接成功| SP["Solver Planner"]
  SP --> W["Input Writer"]
  W --> SR["初次执行前 Static Review"]
  SR --> R["Local 或 HPC Runner"]
  R -->|运行错误| RV["Solver Reviewer"]
  RV -->|求解修复| W
  RV -->|需要修网格| MP
  R -->|成功| V["可选 Visualization"]
```

图省略了预算耗尽、停止条件以及静态修复回路。核心区别是：**工作流节点与路由由程序定义，LLM 在这些位置生成规划、文件和修复决定。** 我们则还要求 L8 产出可检查的网格算子 DAG，再由 L7 调度具体操作。二者都可以动态决策，但动态发生的层次不同。

### 5.2 状态和实际网格分开存储

GraphState 是工作流状态字典，包含用户要求、算例目录、计划、命令、错误、修复历史、网格摘要和作业信息。真正的网格主要在 .msh 或 OpenFOAM polyMesh 文件中；它没有把节点与单元数组作为统一网格数据库放入 GraphState。[GraphState][F_state]

MeshingPlan 使用 Pydantic 描述 standard_mesh、gmsh_mesh、custom_mesh、边界计划和操作列表。StageOperation 明确区分 mesh/solver 阶段、script/backend 执行方式，并保留 command、输入依赖等字段。[网格计划][F_plan]、[阶段操作契约][F_ops]

这已经具有结构化规划，不能笼统说成“让模型自由写脚本”。但其规格直接面向 OpenFOAM 工作流、后端类别和命令，与我们的引擎中立 MeshSpec、注册算子和类型化快照契约不同。

### 5.3 检查和修复分为多种机制

Foam-Agent 在 Gmsh 网格转入 OpenFOAM 的路径上，调用 gmshToFoam 和 checkMesh，并检查命令退出结果及失败信息；这部分判断来自实际工具运行。它也有 LLM 执行前静态审查，以及运行失败后的 Mesh/Solver Reviewer。[原生检查路径][F_native]、[静态审查实现][F_static]

因此，比较时应把“工具给出的检查结果”“LLM 对输入的审查”“后续物理验证”分开。我们的 L6 要求统一、带版本的规则表覆盖任务必检项；L8 只读取报告并提出修复。Foam-Agent 当前静态审查在修复次数耗尽时可以结束审查并进入原生执行路径，所表达的策略也不同于“所有适用必检项未通过就不能接受候选网格”。这一差异只针对该静态审查路径，不表示它会忽略原生执行失败。[静态审查预算分支][F_static]

### 5.4 它已有快照和提交机制

CaseWorkspace 分开维护可编辑输入与执行目录。capture_inputs 先复制到临时位置再替换；restore_inputs 为后续尝试恢复输入；commit_mesh 会成组暂存活跃网格及区域声明，检查网格文件是否齐全，并在安装失败时恢复先前文件。[工作空间][F_snap]、[网格文件交接][F_commit]

这与我们的设计存在实际重合。区别在于，该机制以文件复制和一份规范输入工作空间为中心，并未在这个接口中定义“每个网格算子产生一个长期保留、可共享块的不可变快照版本”。我们的写时复制数据库和逐算子提交，是更细粒度的目标，也会产生额外内存与接口成本。

WorkflowReport 还会观察节点执行并生成离线过程报告，所以“有运行轨迹、有失败历史、有报告”同样不是我们独有的能力。[过程报告实现][F_report]

### 5.5 可借鉴的部分

网格与求解修复分流、显式停止原因、后端选择、边界来源记录、实际命令结果、输入恢复以及过程报告，都可以参考。需要自行补齐的是跨引擎规格语义、统一网格状态、我们的逐项任务验收和算子版本契约。把现有工作流换成 MeshSpec 名称，不会自动完成这几项。

## 6 MADA 的智能体与工具服务架构

### 6.1 编排器与工程工具分开发布

当前公共实现分成 mada 和 mada-tools 两个仓库。前者管理智能体、模型客户端、工具连接、编排策略、会话和入口；后者提供调度、工作流、仿真、监控等 MCP 服务，并管理服务的发现与生命周期。[编排器结构][M_arch]、[运行时][M_orch]、[工具仓库结构][MT_arch]

```mermaid
flowchart TD
  U["CLI 或 Web 或 HTTP API"] --> O["MADAOrchestrator"]
  O --> S["编排策略"]
  S --> P["Planning Agent 或隐藏 Manager"]
  P --> A["各领域 Specialist Agents"]
  A --> T["MCP 工具服务"]
  T --> E["调度器与工程软件"]
  O --> D["会话数据库与执行记录"]
  T --> J["外部文件和网格状态"]
```

本次版本有两种策略：agent-as-tool 把专业智能体包装为规划智能体的工具；magentic 由隐藏管理者协调所选专业智能体。源码把公共运行时与这些具体策略分开，当前导入使用 Agent Framework。不能仅用论文中的较早实现描述覆盖当前仓库。[模式配置][M_mode]、[agent-as-tool 实现][M_agenttool]、[magentic 构造][M_magentic]

### 6.2 论文的几何能力与公共工具范围要分开

MADA 论文中的 Geometry Agent 可调用 Cubit、PMesh，结合文档检索、模型拓扑信息和执行反馈生成网格；Job Management Agent 管理 HPC 作业，Inverse Design Agent 根据结果迭代设计。[论文系统与几何代理章节][M_paper]

但本次固定版本的 mada-tools 文档中，Geometry MCP Servers 仍标为 Coming soon；内置注册清单列出 Flux、Slurm、Vertex-CFD、Professor、Job Monitor 和 Maestro 命令执行服务，没有内置几何服务。因此能确认公开的是通用编排和这些服务，不能据论文直接承诺下载公共仓库即可得到完整 Cubit/PMesh 网格链路。外部扩展可另行提供几何服务。[几何服务状态][MT_geometry]、[内置服务注册][MT_manifest]

### 6.3 与我们方案的主要区别

| 方面 | 当前 MADA 核心 | 我们的设计目标 |
| --- | --- | --- |
| 调度单位 | 智能体及其工具调用，可连接外部工作流 | 类型与版本明确的网格算子 |
| 规划方式 | 规划代理委派，或管理者动态协调 | 在检查点生成结构化规格、算子 DAG 和修补计划 |
| 数据拥有者 | 工程软件或工具服务拥有网格状态 | 平台 L4 定义被接受的统一快照 |
| 持久化 | 会话、消息和相关任务记录 | 网格、规格、算子、核验规则与证据相互关联 |
| 验收语义 | 由接入工具和具体工作流提供 | 平台独立 QualityReport 与接受规则 |
| 扩展方式 | 新增智能体配置、MCP 服务或扩展包 | 新增满足能力档案和准入要求的算子或适配器 |

MADA 的 SQLite/PostgreSQL 支持属于会话持久化，ChatSessionManager 的主要对象是 session 和 message；它不是我们的 L4 网格数据库。工具侧可以另有模型存储，但不能把二者混为一层。[会话管理代码][M_db]

可借鉴的是编排策略与运行时分离、工具服务的统一接入以及多种入口复用核心。MCP 解决工具怎样连接和调用，仍需我们定义网格规格、候选结果与验收报告的领域含义。

## 7 与九层架构的对应

下面表示职责由哪里承担，不表示不同实现具有相同语义或成熟度。我们的列均为方案目标。

| 我们的层 | MeshKit | SALOME/SMESH | Gmsh | Foam-Agent | MADA |
| --- | --- | --- | --- | --- | --- |
| L1 运行时 | C++ 图执行及底层库 | 平台运行时、网格计算与并行路径 | C++ 引擎与算法运行时 | Python 编排、进程或 HPC 调用 | 异步编排、工具连接和作业服务 |
| L2 谓词与索引 | 由几何及算法组件承担 | 由 OCCT 和算法组件承担 | 内部数值与几何算法 | 主要委托网格后端 | 主要委托工具后端 |
| L3 几何适配 | iGeom 与几何网格关联 | GEOM/TopoDS_Shape 及关联 | 各几何内核对应统一实体抽象 | 脚本、几何文件及后端适配 | 论文中由 Geometry Agent 加工具承担 |
| L4 网格数据库 | MOAB/iMesh | SMDS 与 SMESHDS | GModel 及实体所属网格 | 文件网格加工作流状态摘要 | 外部工具持有网格，会话库另存 |
| L5 算子库 | MeshOp | 标准算法与插件 | 内部生成、优化等算法和 API | 服务、后端执行器及脚本 | 专业智能体调用工具服务 |
| L6 质量门 | 可组织检查或优化操作，核心提交语义不同 | Controls 与算法计算检查 | 质量查询及算法检查 | 原生检查、静态审查、运行纠错等 | 具体工具或工作流提供 |
| L7 执行编排 | 显式操作 DAG | 子网格依赖与状态传播 | 引擎内部调用及外部脚本 | 预定义 StateGraph 与条件回路 | 通用智能体编排策略与外部作业服务 |
| L8 智能规划 | 核心接口不含 LLM 规划 | 核心流程由用户、脚本和规则配置 | 核心 API 由调用者驱动 | LLM 规划、RAG 与修复 | LLM 委派或管理专业智能体 |
| L9 接入集成 | 应用与语言绑定 | GUI、Python 与格式接口 | GUI、CLI、脚本与多语言 API | CLI、MCP 等 | CLI、Web、HTTP API 等 |

L2 的对应仅说明职责位置，未逐个审计算法的谓词精度、退化处理或线程确定性。分层不同不能直接推出数值正确性或性能高低。

### 7.1 最需要避免混淆的五个概念

| 看起来相同的名称 | 实际要区分的内容 |
| --- | --- |
| 图 | B-Rep 拓扑图、MeshKit 算子 DAG、Foam-Agent 可回跳的控制流图、MADA 智能体协作流程 |
| 数据库 | 共享网格数据库、几何实体所属网格、工作流状态、会话消息数据库 |
| Schema | 结构化输出合法、操作依赖可执行，以及结果符合几何和物理要求，是不同检查 |
| 提交与快照 | 加入网格集合、同步几何、成组安装网格文件，以及不可变版本链，语义不同 |
| 成功 | 算法完成、程序退出正常、工具检查通过，以及全部任务必检项通过，判定范围不同 |

### 7.2 我们方案与这些实现之间的实质差异

**第一，平台要求拥有怎样的状态。** MeshKit 和 SMESH 已有共享数据表示，Gmsh 有内部统一模型；Foam-Agent 和 MADA 则主要协调文件与工具。我们的 L4 进一步把“已接受版本”设为平台对象，这使质量门和回退可以围绕同一版本语义工作，但要实际实现外部引擎与平台状态之间的转换。

**第二，模型能决定到什么粒度。** Foam-Agent 生成后端选择、命令、文件及修复决定；MADA 协调专业智能体和工具。我们的目标是生成受注册算子、类型和预算约束的 DAG。其代价是必须预先定义并维护足够完整的算子目录。

**第三，谁有权宣布结果可交付。** 现有项目已有丰富的数值检查和运行反馈。我们额外规定 L6 统一执行适用必检项，L8 只读报告，未通过的候选不能成为已接受版本。差异在验收协议和执行权限，而非是否有质量函数。

**第四，变化怎样被局部处理。** MeshKit 的依赖重执行、SMESH 的子网格失效传播、Foam-Agent 的输入恢复都具有参考价值。我们的目标还包括快照与改动块驱动的增量检查；增量范围、全量复核时机与内存成本需要实现后测量。

**第五，经验怎样复用。** 文档检索、算例检索、会话历史和技能库已被不同项目采用。我们的配方库要求把几何特征、MeshSpec、算子 DAG、版本和验收结果关联，并在算子替换后回归。这需要专门的数据模型，单纯保存聊天记录不能替代。

## 8 其他项目的适用位置

PAMF 的已发表摘要描述两个微调 LLM 分别进行先验网格生成与误差预测，并通过反馈细化网格；公开数据项包含 PyMAPDL 建模、网格代码和提示词。它更适合参考 L8 怎样利用误差信号影响网格配置。仅凭这些公开材料，不宜断言它已经具有通用算子框架、平台网格数据库或与我们相同的快照事务。[论文][P_paper]、[公开代码与提示词][P_code]

执行计划中的 OCCT、CGAL、精确谓词、Netgen、MMG、MFEM 等，分别偏重几何、数值、生成、优化、自适应或数据结构。评价它们时应讨论对应算子和支撑层，而不能要求每个组件都具有 L7 至 L9 的完整平台能力。本轮用 Gmsh 作为引擎架构的代表，没有展开这些库各自的源码架构。

## 9 对后续架构讨论的用途

| 待明确的边界 | 这轮比较提供的依据 |
| --- | --- |
| 算子粒度 | MeshKit 提供细操作图的实例；Gmsh 与 SMESH 展示成熟引擎内部的耦合，支持先粗后细地适配 |
| 平台与后端的数据关系 | 可统一边界契约，同时允许后端保有私有表示；需要明确标签映射和转换成本 |
| 质量门与版本接受 | 现成质量度量可以复用，但统一规则、证据和提交协议需要平台补齐 |
| 重试与恢复 | 可参考 Foam-Agent 的实际工具反馈、文件交接和停止原因，再设计数据库级版本恢复 |
| 智能编排与确定性执行 | 可参考 MADA 的运行时和策略分离；网格领域契约仍由平台自己定义 |

这些项目提供了可组合的参考：MeshKit 的算子依赖，SMESH 的多算法与几何关联，Gmsh 的模型和算法接口，Foam-Agent 的工程工作流，MADA 的通用工具编排。现有执行计划保持原样；上述内容用于解释架构差别与后续评审对象。

## 10 固定版本与源码入口

| 项目 | 本轮固定提交 | 源码或镜像的说明 |
| --- | --- | --- |
| MeshKit | 5389c057104f，2017-06-14 | meshguy/meshkit；用于比较历史架构，不据此判断当前维护情况 |
| SALOME/SMESH | 83f8bf48211b，2026-09-14 | SalomePlatform/smesh |
| Gmsh | e9aa756b9490，2026-11-27 | live-clones/gmsh 镜像；同时参考官方开发文档，镜像开发提交与稳定版手册分开 |
| Foam-Agent | ac1b19ee7b80，2026-11-13 | csml-rpi/Foam-Agent |
| MADA | b245bc8efd0d，2026-09-09 | llnl/mada；当前编排架构 |
| MADA Tools | ea2cd365f170，2026-08-24 | llnl/mada-tools；用于核对公共工具边界 |

链接固定到具体提交，避免后续分支变化导致对照失真。完整 SHA、所读文件、来源 URL 与文件摘要保存在配套来源索引中。

[MK_graph]: https://github.com/meshguy/meshkit/blob/5389c057104f1a2e1cb08e1f01451a49b2264f23/src/core/MKGraph.cpp#L227
[MK_node]: https://github.com/meshguy/meshkit/blob/5389c057104f1a2e1cb08e1f01451a49b2264f23/src/core/meshkit/GraphNode.hpp#L20
[MK_op]: https://github.com/meshguy/meshkit/blob/5389c057104f1a2e1cb08e1f01451a49b2264f23/src/core/meshkit/MeshOp.hpp#L14
[MK_ent]: https://github.com/meshguy/meshkit/blob/5389c057104f1a2e1cb08e1f01451a49b2264f23/src/core/meshkit/ModelEnt.hpp#L18
[MK_commit]: https://github.com/meshguy/meshkit/blob/5389c057104f1a2e1cb08e1f01451a49b2264f23/src/core/ModelEnt.cpp#L338
[MK_interfaces]: https://github.com/meshguy/meshkit/blob/5389c057104f1a2e1cb08e1f01451a49b2264f23/doc/userguide/interfaces.h
[SM_gen]: https://github.com/SalomePlatform/smesh/blob/83f8bf48211b922fb47623be7a74746a87f97d74/src/SMESH/SMESH_Gen.cxx#L459
[SM_algo]: https://github.com/SalomePlatform/smesh/blob/83f8bf48211b922fb47623be7a74746a87f97d74/src/SMESH/SMESH_Algo.hxx#L140
[SM_state]: https://github.com/SalomePlatform/smesh/blob/83f8bf48211b922fb47623be7a74746a87f97d74/src/SMESH/SMESH_subMesh.hxx#L99
[SM_state_impl]: https://github.com/SalomePlatform/smesh/blob/83f8bf48211b922fb47623be7a74746a87f97d74/src/SMESH/SMESH_subMesh.cxx#L2097
[SM_data]: https://github.com/SalomePlatform/smesh/blob/83f8bf48211b922fb47623be7a74746a87f97d74/src/SMESHDS/SMESHDS_Mesh.hxx#L91
[SM_smds]: https://github.com/SalomePlatform/smesh/blob/83f8bf48211b922fb47623be7a74746a87f97d74/src/SMDS/SMDS_Mesh.hxx#L57
[SM_controls]: https://github.com/SalomePlatform/smesh/blob/83f8bf48211b922fb47623be7a74746a87f97d74/src/Controls/SMESH_ControlsDef.hxx#L131
[SM_interfaces]: https://github.com/SalomePlatform/smesh/blob/83f8bf48211b922fb47623be7a74746a87f97d74/src/SMESH_I/SMESH_Gen_i.hxx#L181
[SM_plugins]: https://docs.salome-platform.org/latest/extra/SALOME_Mesh_Plugins.pdf
[SM_overview]: https://www.salome-platform.org/?page_id=374
[G_model]: https://github.com/live-clones/gmsh/blob/e9aa756b9490d0025349c97c59eaf249fcb42dd2/src/geo/GModel.h#L48
[G_entity]: https://github.com/live-clones/gmsh/blob/e9aa756b9490d0025349c97c59eaf249fcb42dd2/src/geo/GEntity.h#L30
[G_element]: https://github.com/live-clones/gmsh/blob/e9aa756b9490d0025349c97c59eaf249fcb42dd2/src/geo/MElement.h
[G_generate]: https://github.com/live-clones/gmsh/blob/e9aa756b9490d0025349c97c59eaf249fcb42dd2/api/gmsh.h#L712
[G_quality]: https://github.com/live-clones/gmsh/blob/e9aa756b9490d0025349c97c59eaf249fcb42dd2/api/gmsh.h#L1232
[G_sync]: https://github.com/live-clones/gmsh/blob/e9aa756b9490d0025349c97c59eaf249fcb42dd2/api/gmsh.h#L3862
[G_guide]: https://gmsh.info/doc/texinfo/#Information-for-developers
[F_graph]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/main.py#L43
[F_state]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/utils.py#L928
[F_plan]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/services/meshing.py#L32
[F_ops]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/models.py#L53
[F_router]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/router_func.py#L79
[F_native]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/services/mesh.py#L54
[F_snap]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/services/case_workspace.py#L37
[F_commit]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/services/case_workspace.py#L183
[F_static]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/services/static_review.py#L258
[F_report]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/services/workflow_report.py#L143
[F_rag]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/src/services/plan.py#L175
[F_mcp]: https://github.com/csml-rpi/Foam-Agent/blob/ac1b19ee7b800be26ad6970974df66f39b861b9e/docs/mcp.md
[M_arch]: https://github.com/llnl/mada/blob/b245bc8efd0dba40dafde30ca788a35888908f47/docs/developer_guide/architecture.md
[M_orch]: https://github.com/llnl/mada/blob/b245bc8efd0dba40dafde30ca788a35888908f47/src/mada/core/orchestrator.py#L1
[M_mode]: https://github.com/llnl/mada/blob/b245bc8efd0dba40dafde30ca788a35888908f47/src/mada/core/config/orchestration.py#L16
[M_agenttool]: https://github.com/llnl/mada/blob/b245bc8efd0dba40dafde30ca788a35888908f47/src/mada/core/orchestration/agent_as_tool_strategy.py#L22
[M_magentic]: https://github.com/llnl/mada/blob/b245bc8efd0dba40dafde30ca788a35888908f47/src/mada/core/orchestration/magentic_strategy.py#L100
[M_db]: https://github.com/llnl/mada/blob/b245bc8efd0dba40dafde30ca788a35888908f47/src/mada/core/database/session_manager.py#L24
[M_readme]: https://github.com/llnl/mada/blob/b245bc8efd0dba40dafde30ca788a35888908f47/README.md
[MT_geometry]: https://github.com/llnl/mada-tools/blob/ea2cd365f170c7a3645f4ea3d72711580aff923f/docs/user_guide/supported_servers/geometry/index.md
[MT_manifest]: https://github.com/llnl/mada-tools/blob/ea2cd365f170c7a3645f4ea3d72711580aff923f/src/mada_tools/extensions/builtins.py#L16
[MT_arch]: https://github.com/llnl/mada-tools/blob/ea2cd365f170c7a3645f4ea3d72711580aff923f/docs/developer_guide/architecture.md
[M_paper]: https://arxiv.org/html/2603.11515v1
[P_paper]: https://link.springer.com/article/10.1007/s12206-026-0334-6
[P_code]: https://figshare.com/articles/dataset/Pymapdl_code_PAMF_/28208666
