# AI 原生网格平台进度汇报网站

网站地址：https://chilazy01-blip.github.io/mesh-platform/

独立的网格平台汇报区，发布到 chilazy01-blip/chilazy01-blip.github.io 仓库的 public/mesh-platform。原有主站内容保持原来的路径和入口。

当前默认入口为 2026 年 12 月 8 日的「从一次具体工作理解基础层数据与接口」，共 11 页。以带孔 CAD 零件为同一个例子，沿“读入并检查 → 转成共享三角网格 → 读取局部区域 → 查询位置与相交 → 修改候选并核对”展开。L1 执行、内存、随机流和取消贯穿全程。

首页的流程节点可以点击；每页高亮当前步骤，默认显示必要输入、处理、输出和下游用途。主讲后两页汇总数据和四组公共操作，最后说明本期补充的设计规则与待验证项。页头不显示时长。逐页讲解备注含开场、图示解释和过渡，汇报模式隐藏备注。

本期另有可搜索的 30 组数据、56 项公共接口草案及 98 条精选原生接口说明。它们是已列范围，不表示全部职责已经覆盖或已经完成实现。公共服务与库原生入口分别展示；源码名称与所述能力已有资料依据，组合流程尚未集成运行。本期不展开共享空间树，历史内容按原日期保留。

本期补入 L1 执行额度、工作块执行、临时内存区、逻辑块随机流，以及三角几何目标登记和统一最近点入口；补充 CAD 离散到公共编号的对应、共享边和参数关系、修改补丁的实体记录及标签继承规则。保留体网格和其他几何表示的覆盖缺口，未把设计说明当成运行结果。

12 月 4 日的 13 页数据组织调研、12 月 1 日的 7 页架构参照和 11 月 28 日首次调研，均可从“汇报版本”或“汇报记录”进入。四份 12 月 6 日分层报告、完整 ZIP、数据与接口 CSV，以及本期辅助讲解稿在备查区下载。

## 内容与构建

- content/briefings/2026-12-08.json 保存本期流程主线、各页输入输出、调研落点与讲解备注。
- content/foundation-assets/foundation-catalog-20261208.json 保存本期数据、公共接口和原生入口目录，schema 为 0.2-draft。
- src/workflow-report.js 和 src/workflow-report.css 实现流程定位、分步讲解及三类可检索目录。
- checks/make_workflow_report.py 从工作区已核资料生成本期内容与公开下载；CI 只需已有文件，无需执行此生成器。
- content/report.json 保存首次架构调研的结构化内容及平台路线摘要。
- content/briefing.json 保存 12.01 历史 7 页主讲。
- content/briefings/2026-12-04.json 保存历史 13 页内容、固定来源、分层落点、接口表与讲解备注。
- content/foundation-assets/foundation-catalog-20261204.json 是 12.04 网页与对应报告共同使用的完整数据和接口目录。
- src/foundation-v2.js 和 src/foundation-v2.css 实现新版主讲与可搜索、筛选和展开的完整目录。
- src/report-assets/2026-12-04-v2 保存适配投屏的内部数据与功能组织图。
- src/report-assets/2026-12-04 保存从已复核 PPT 提取并适配网页的矢量架构图。
- content/foundation-assets 保存本期公开配套下载，来源索引仅保留公开标题和链接。
- content/briefing-guide.md 是配套辅助理解与讲解稿，构建后可在网页下载。
- content/research-scope.md 保存会议 AI 总结与开发计划的相关节选，区分明确分工、据此展开的调研表与尚未对齐的几何边界。
- content/predicate-evidence.json 记录数值微例的输入、整数真值、浮点与自适应结果、源码摘要和编译环境；checks/research/predicate_counterexample.py 可复现该检查。
- content/source-index.json 固定 6 个仓库、53 个关键文件的来源版本。
- content/architecture-review.md 是适合随网站分发的完整调研文档副本。
- src 保存页面、样式和交互；dist 是可以直接部署的完整静态网站。
- build.py 使用 Python 标准库构建，无需 Node、数据库或 CDN。
- checks 保存本地检查脚本和验证记录，不作为网站公开内容。

运行 python3 build.py 后，使用 python3 -m http.server 8765 --directory dist 本地预览。

构建时，入口中的脚本、样式和图标 URL 带有内容摘要版本号，文件变化后浏览器会请求新 URL。已经打开的旧页面仍需刷新；入口缓存未过期时可使用带新查询参数的网址或强制刷新。

## 汇报与离线使用

网页“汇报模式”可用左右键翻页，Esc 退出。架构图和来源数据均随静态文件提供，不依赖外部图表服务。“打印汇报”输出本期报告的各页。

默认入口显示 12.08 的工作流程。备查区提供完整数据/接口目录、新版下载、初学者术语与历史材料；“项目路线”将 11.28 的阶段路线放入历史折叠区。

本期目录深链接为 `#catalog/2026-12-08/data`、`#catalog/2026-12-08/interfaces` 和 `#catalog/2026-12-08/native`，末尾可以加条目 ID 直接展开。

12.04 历史完整目录深链接为 `#catalog/2026-12-04/data` 和 `#catalog/2026-12-04/interfaces`，末尾再加 `/D17` 或 `/L3-09` 可定位并展开单项。目录按模块、优先级和关键词筛选，正文保留字段、输入输出、实现、生命周期、错误与验收例。旧的 geometry-interfaces 与 mesh-interfaces 主讲链接转到新的接口页。

12.01 备查保留 Gmsh、SMESH 与 L1–L9 对应表，支持 `#appendix/layers` 深链接及返回历史主讲。

运行 `checks/workflow.py` 检查本期流程、清单、投屏、手机、下载和离线阅读；运行 `checks/foundation.py` 可检查 12.04 历史 13 页翻页、投屏、图表、下载、完整目录搜索/筛选/交叉定位、离线和打印；`checks/briefing.py` 检查 12.01 历史主讲。需要已有的 Playwright Chromium 与 PyMuPDF 环境。

保持 dist 的目录结构，打开 index.html 即可离线阅读。外部源码链接仍需网络。

## 追加后续进度

多页主讲报告放在 content/briefings，以日期命名，使用本期结构；设置独立讲稿、来源与配图。普通进度记录放在 content/updates 中，使用以下格式。再运行 build.py。新报告进入汇报记录，并按日期排序；旧报告保留。

文件包含以下字段：

~~~json
{
  "id": "实际汇报日期",
  "date": "YYYY-MM-DD",
  "kind": "progress",
  "title": "本次汇报标题",
  "summary": "本次进展概述",
  "updates": [
    {"title": "具体进展", "status": "实际状态", "detail": "证据范围与结果"}
  ],
  "next": [
    {"title": "后续工作", "detail": "拟进行的具体事项"}
  ],
  "evidence": [
    {"title": "证据名称", "url": "可公开访问的链接"}
  ]
}
~~~

此处字段仅为格式说明，不会生成未来进展或自动改变阶段状态。后续阶段通过验收后，再更新路线中的实际状态。

## 发布

GitHub Pages 仓库根目录的 mesh-platform 保存本网站源码。现有发布工作流构建该目录，并把输出同步到 public/mesh-platform，与原主站一同发布。

在网站仓库根目录运行 python3 mesh-platform/build.py --publish-directory public/mesh-platform，再运行 python3 mesh-platform/checks/static.py。首次发布已同时提交源码和网页；后续修改、追加报告后提交并推送 main，GitHub Actions 会重新构建。

每次只提交网格汇报区的相关变更，发布前检查差异与远端新提交。

首次发布记录保存在 checks/deployment.json。凭据和部署密钥不随网站或源码提交。

## L3 范围说明

L3 的完整职责是几何适配。本轮 13 项 L3 接口主要覆盖 CAD 通路；离散几何适配、隐式/距离场，以及隔离、缓存和失败降级规则仍需补齐。27 组数据、58 项接口是当前已列条目的草案目录，不代表全部 L1–L4 职责已覆盖。

原 81 页报告保留为此前资料快照，范围解释以当前网页和最新讲解稿为准。
