# 从一次具体工作理解基础层数据与接口

2026-12-08 · 王沈杰

本讲稿沿用同一带孔零件。先读总图，再逐步说明输入、操作、输出和使用者。公共接口为拟议设计，原生入口有固定源码依据；尚未完成集成运行。

## 1 沿一次具体工作，说明基础层要交付什么

例子：读入带孔 CAD 零件，得到共享三角网格，再查询并修改一个表面点。

先说清任务：为后续算法提供一份能读、能查、能改的网格。这里展示的是计划中的接入过程。

沿总图读一遍：CAD 模型、共享网格、局部数据、查询结果、候选与新版本。线程和内存服务贯穿全程。

后面每页回到这条主线。库的真实入口与平台拟议接口分别标明。

## 2 第一步：CAD 读进来后，库里保存了什么？

CAD 面由支撑曲面和真实边界共同定义；算法还需要知道面、边界环和边怎样关联。

先指零件的一张面和孔边界，再指对象图。曲面表示形状，边界环规定这张面哪些地方有效。

平台返回可检查的模型和实体引用，调用者不直接持有后端私有指针。

修复先保留原模型；无法建立的新旧实体对应必须标为未知。

过渡：模型可以查询以后，下一步把边界离散成后续算法共用的数据。

- 输入：STEP 文件、单位约定与允许的修复范围。
- 处理：读入 → 检查；确需修复时在副本上处理并重新检查。
- 输出：GeometryRef：模型编号和版本；面、环、边及方向；导入和检查报告。
- 使用者：后续离散、沿边布点与表面几何查询。

公共接口草案：load_geometry、inspect_geometry、get_topology、heal_geometry。

对应原生入口：STEPControl_Reader::ReadFile、STEPControl_Reader::TransferRoots、BRep_Tool::Surface、SmApiFaceGetBoundaryLoops。

## 3 第二步：CAD 的三角化，怎样交成共享网格？

离散后要交出坐标、三角形连接和来源关联，并检查它们是否完整对应。

这一步是本次接口复核最需要补齐的交接。两张面各自离散，公共边不一定能靠数组下标直接拼接。

先指出三份输出：坐标、连接、几何来源。来源关联使网格修改后还能够返回原几何。

UV 是曲面上的二维地址；一个空间点可以在两张面上各有一组地址。

CAD 自带边界离散不代表体网格已经生成，也不自动证明输出满足所有算法要求。

- 输入：确定版本的几何模型，以及线性、角度离散参数。
- 处理：调用 CAD 三角化 → 转换坐标与连接 → 对齐共享边和面方向 → 建立 CAD 关联。
- 输出：网格编号与版本（MeshRef）、坐标表、三角形连接、CAD 来源关联与转换报告。
- 使用者：表面和体网格算法读取边界；修改点时仍能找到原 CAD 面或边。

公共接口草案：tessellate_boundary、create_mesh。

对应原生入口：BRepMesh_IncrementalMesh::Perform、Poly_Triangulation::Node、Poly_Triangulation::Triangle、SmApiTessellate。

## 4 第三步：算法怎样读点、读面、找相邻面？

同一份坐标被不同三角形引用；连接和邻接让算法找到需要操作的局部区域。

先读两行连接：F0=[0,1,2]，F1=[0,2,3]。两个面共用编号 0 和 2，因此共用这条边。

Geogram 的 Mesh 把顶点、面连接、面角点、体单元和各自属性组织在一起；表中是其中三个真实访问入口的简写。

CGAL 的 Surface_mesh 可通过半边沿面或跨面遍历；它是另一种组织方式，不等于 Geogram 内部也使用同样的半边对象。

平台还需保证读取期间版本和数组位置有效。体单元的读取入口在备查中补列，不能用两张三角形证明全部体网格能力。

公共接口草案：read_surface_view、build_halfedge_view、get_geometry_association。

对应原生入口：GEO::MeshVertices::point、GEO::MeshFacets::vertex、GEO::MeshFacets::adjacent、CGAL::Surface_mesh::opposite。

## 5 第四步：移动后的点，应放回哪一个表面位置？

最近位置必须属于目标的真实有效区域；带孔面上的孔洞不能被当作可用表面。

指红点：它在整张支撑曲面上，却落在孔里。绿色点示意真实面允许使用的位置。

公共接口必须先说明求最近位置，还是沿给定方向投影，两种问题不可静默混用。

查询 CAD 面通过 CAD 内核；查询三角表面时再复用 L2。统一的是目标和结果含义。

SMLib 成功码为 SM_SUCCESS=1000；具体分类值按接口语义翻译。

- 输入：原 CAD 面的引用、待查询点，以及“真实面最近点”模式。
- 处理：L3 找到目标面，调用对应内核，并检查结果是否有效。
- 输出：有效位置、距离、命中信息和逐点状态；UV 等字段仅在可取得时返回。
- 使用者：调用算法决定是否采用该位置，再将修改写入候选网格。

公共接口草案：project_on_face、closest_on_edge、register_triangle_geometry、nearest_on_geometry。

对应原生入口：GeomAPI_ProjectPointOnSurf::NearestPoint、BRepExtrema_DistShapeShape::IsDone、SmApiFaceClosestPoint。

## 6 还要问：拟修改的三角形，会与哪些面相交？

先筛选可能相关的面，再计算真实交集；把交集交回算法解释。

沿同一个移动点的例子，调用算法构造拟修改的局部三角形，并按其策略选择要查询的区域。

共边或共点可能是正常连接，不能把任何接触都自动判成碰撞；基础层返回交集，算法解释是否允许。

精确谓词为方向和圆球内外判断提供基础。容差和几何构造精度分别约定。

CGAL all_intersected_primitives 是真实相交编号，不直接当作只筛包围盒的接口。索引查询必须绑定来源版本。

公共接口草案：build_spatial_index、query_candidates、intersect_triangles、orient2d、orient3d、incircle、insphere。

对应原生入口：GEO::MeshFacetsAABB::compute_bbox_facet_bbox_intersections、CGAL::intersection、CGAL::orientation。

## 7 第五步：怎样修改，并保留正确的标签和关联？

在独立候选上修改；结构和约定质量验收通过后，再登记为新版本。

候选是尚未发布的修改副本。Geogram copy 可以复制网格与属性，平台外存的关联和版本记录仍需处理。

本期将原先泛泛的 EditPatch 补为新增、删除和更新记录，返回临时编号映射与未解决项。

L4 检查结构，L6 负责约定质量验收；发布凭据必须绑定刚刚检查的准确候选。

原 CAD 修复后引用发生变化，也需要更新或作废网格关联。

公共接口草案：begin_edit、apply_patch、finish_candidate、validate_mesh_structure、publish_candidate、discard_candidate。

对应原生入口：GEO::Mesh::copy、GEO::Attribute<T>。

## 8 整条流程运行时，谁管资源、临时数据和停止？

L1 贯穿各步：分配实际额度，让临时数据按时结束使用，并报告真实退出状态。

这不是完成五个步骤后才调用的第六步，L1 在整个处理期间提供运行条件。

本期补入执行额度、范围计算、临时区和逻辑块随机流四个公共入口草案。

Geogram 有进程共享配置；OCCT 线程与临时内存可作参照；SMLib 通用入口按独立进程组织并发。

release 和 end_job 处理持有与任务私有资源，已经移交的发布网格继续有效。

公共接口草案：create_job、acquire_execution_resources、parallel_for_blocks、create_scratch、get_random_stream、request_cancel、get_diagnostics、release、end_job。

对应原生入口：GEO::parallel_for、OSD_ThreadPool::Launcher::Perform、NCollection_IncAllocator::Reset、Message_ProgressIndicator::UserBreak。

## 9 沿着流程，各方向最终拿到哪些数据？

每份数据都要能说清来源、内容、用途和什么时候仍然有效。

这页是前面出现过的数据汇总。按产生者和使用者查清单，不需要背数据编号。

数据详细目录还列出表面、四面体、一般多面体交换和边界组等字段。哪些单元类型能实际支持仍按后端能力验证。

公共引用与内部数组下标分别解释；数组读取期间禁止底层悄悄重排。

## 10 这些数据，通过哪几组公共操作交给算法？

四组接口分别负责运行、计算、几何目标和网格状态；每组可展开查看具体输入输出。

这里是平台要提供的服务，不是把四库函数直接拼成同名清单。

详细目录按组给出输入、输出、修改与错误规则；另一份原生接口目录解释库的真实入口与来源。

当前是接口草案。一个服务可能组合多个原生调用，也可以通过对象方法表达，不以函数数量衡量完整性。

## 11 本次补到哪一步，接下来用什么验证？

已补充接口与交接规则；它们能否组合工作，需要用同一个小模型逐步验证。

这页区分源码已有、公共接口设计、实际运行验证三个状态。

CAD 转共享网格要检查共享边、朝向和关联；候选修改要检查标签、编号和索引；运行支持要记录实际退出。

完整四面体闭环还需要生成方向参与，本期基础示例不替代四面体生成。

其他几何表示保留在 L3 范围中，具体实现等后续需求和资料验证。
