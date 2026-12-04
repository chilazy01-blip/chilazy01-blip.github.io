# AI 原生网格平台进度汇报网站

网站地址：https://chilazy01-blip.github.io/mesh-platform/

独立的网格平台汇报区，发布到 chilazy01-blip/chilazy01-blip.github.io 仓库的 public/mesh-platform。原有主站内容保持原来的路径和入口。

当前默认入口为 2026 年 12 月 4 日的「基础层数据组织与公共接口草案」，与新版完整调研报告对齐。13 页依次为结论总表、CGAL、Geogram、OCCT、SMLib、L1–L4 落点、L3 职责与覆盖、运行与计算数据、几何与网格数据、八叉树交接、五组接口总览、接口例子、交接与验证。聚焦王沈杰的基础层工作，首页直接说明复用与交付结论。

每项软件研究解释数据对象、功能怎样访问、对应哪一层及需交付的对象。正常阅读可展开内部组织表与术语解释；官方来源在「依据与术语」中。页头不显示时长。主讲以外提供 27 组公共数据、58 个接口和 16 组参数对象的完整可检索目录。配套新版 PDF 为 81 页，旧版 8 页 PPT 单独标为历史材料。

主讲直接显示 Kernel/Traits、角点、UV/pcurve、BRep/use/Context 等必要解释，并用中文名称写出具体交付。第 7 页说明 L3 完整职责和本轮 CAD 覆盖，第 8–10 页用三页分别解释数据交给谁、怎样使用和具体例子。第 11 页以五行总览概括每组公共接口的具体内容；第 12 页用 project_on_face 演示输入、后端调用、输出和使用者。58 项逐函数定义保留为开发对接与备查。首页完整清单入口位于总表之前，普通阅读首屏即可看到。

12 月 1 日的 7 页架构参照及 11 月 28 日的首次详细调研均按原日期保留，可从「汇报版本」或「汇报记录」进入。历史结论按各期证据理解。

## 内容与构建

- content/report.json 保存首次架构调研的结构化内容及平台路线摘要。
- content/briefing.json 保存 12.01 历史 7 页主讲。
- content/briefings/2026-12-04.json 保存本期 13 页内容、固定来源、分层落点、接口表与讲解备注。
- content/foundation-assets/foundation-catalog-20261204.json 是本期网页与新版报告共同使用的完整数据和接口目录。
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

默认入口显示 12.04 的结论总表。备查区提供完整数据/接口目录、新版下载、初学者术语与历史材料；“项目路线”将 11.28 的阶段路线放入历史折叠区。

完整目录深链接为 `#catalog/2026-12-04/data` 和 `#catalog/2026-12-04/interfaces`，末尾再加 `/D17` 或 `/L3-09` 可定位并展开单项。目录按模块、优先级和关键词筛选，正文保留字段、输入输出、实现、生命周期、错误与验收例。旧的 geometry-interfaces 与 mesh-interfaces 主讲链接转到新的接口页。

12.01 备查保留 Gmsh、SMESH 与 L1–L9 对应表，支持 `#appendix/layers` 深链接及返回历史主讲。

运行 `checks/foundation.py` 可检查本期 13 页翻页、投屏、图表、下载、完整目录搜索/筛选/交叉定位、离线和打印；`checks/briefing.py` 检查 12.01 历史主讲。需要已有的 Playwright Chromium 与 PyMuPDF 环境。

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
