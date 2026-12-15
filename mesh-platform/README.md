# AI 原生网格平台进度汇报网站

网站地址：https://chilazy01-blip.github.io/mesh-platform/

独立的网格平台汇报区，发布到 chilazy01-blip/chilazy01-blip.github.io 仓库的 public/mesh-platform。原有主站内容保持原来的路径和入口。

## 2026 年 12 月 15 日 · 基础层接口设计与跨层审查

默认入口为 `#report/2026-12-15/overview`。初版设计分层介绍 45 项公共接口和 12 项内部操作，最后列出 14 项交接核查。L2 的 16 项公共接口统一展示，另列 7 项需要与算法层核对的调用约定。六组小试验只验证涉及的开源库操作。点击功能名称查看详情，关闭后保留阅读位置。开源参考可直接打开原始资料。

- `content/briefings/2026-12-15.json` 保存本期表格、审查记录和带孔板实测表面三角形。配套材料在 `content/foundation-assets/review*20261215.*`。
- `src/interface-review.js` 和 `src/interface-review.css` 实现本期页面。静态构建无需重新导入资料。
- 刷新资料时，将本期复核包解压在独立临时目录，按包内说明准备环境，在 tests 中运行 `python3 chain.py` 生成 surf.dat。执行 `python3 checks/make_interface_review.py 材料目录 surf.dat路径` 从含“L2调用约定”页的评审表、PDF、复核包和同批实测表面重新生成网页数据。导入依赖 openpyxl。
- 运行 `python3 build.py` 和 `python3 checks/static.py` 后，用 `python3 checks/interface_review.py` 检查浏览器交互和打印。另可传入完整网址或单文件路径。依赖 Playwright Chromium、PyMuPDF。
- 运行 `python3 checks/package_interface_review.py 输出目录` 生成可双击打开的单文件和包含 index.html 的完整网站压缩包。查看站外源码需要联网。

## 2026 年 12 月 8 日 · 历史版本

2026 年 12 月 8 日的「L1–L4：怎样复用现有库，交付共同数据与服务」，版本 `two-figures-one-table-v5`。主讲只有 L1、L2、L3、L4 四个板块，每层依次展示两张图和一张交付表。

交付表保留调研报告的三列：“数据或服务—要说清楚的内容—对下游的价值”。第二列按交付内容扩写为完整段落。点击某段说明只查看相关公共接口的用途、输入输出及约定；返回时回到原句和原阅读位置。接口细节不替代表格叙述。四层正文不额外放逐个函数的清单。

八张图中七张直接沿用 12 月 6 日报告原图；L2 补一张共同能力组织图，并保留原三角形求交流程。图中文字保持原字号，页面自然滚动；手机可以横向移动图或打开原图。正文和汇报模式均不强求单屏，不显示右上角时长。图旁说明库的数据与功能组织、可复用位置以及平台仍要补的部分。

发布前已按会议分工、四份报告和原架构 2.1–2.4 节核对交付。30 类交付中的 57 段说明对应到当前全部 56 项公共接口草案和 30 组数据。补明执行额度归还、随机状态导出恢复、数值局部化与构造复检、三角模型目标，以及网格读写和失效管理。公共服务仍为草案，未把材料完成当成集成完成。

复核说明保留暂缓和未完成部分：共享空间树按用户本轮范围暂不展开；GPU、尺寸生成和动态自适应暂缓；隐式/距离场、特征简化、几何缓存与失败降级尚未确定完整通路。完整范围见 `content/foundation-assets/delivery-review-20261208.md` 和对应 JSON。不能把当前条目的交叉覆盖宣称为未来所有场景永久无遗漏。

12 月 4 日、12 月 1 日和首次汇报保留原日期内容。四份 12 月 6 日 MD/PDF 是当时调研快照；本期讲解稿、数据/接口 CSV 和 JSON、复核说明已同步。历史主讲链接通过别名继续定位到相关新板块，技术目录也保留。

## 内容与构建

- content/briefings/2026-12-08.json 保存本期流程主线、各页输入输出、调研落点与讲解备注。
- content/foundation-assets/foundation-catalog-20261208.json 保存本期数据、公共接口和原生入口目录，schema 为 0.2-draft。
- src/layer-report.js 和 src/layer-report.css 实现本期两图一表、说明到接口详情的跳转、原位置返回与复核备查；src/workflow-report.js 继续提供三类完整技术目录。
- checks/make_layer_briefing.py 生成本期四层正文、交付到接口和数据的对应、完整性复核、原图副本和同步讲解稿。CI 使用提交的文件，无需执行生成器；早期生成器设有保护，不得覆盖新版。
- src/report-assets/2026-12-08-layers 保存八张实际展示的 SVG，复用图保留原文件摘要。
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

12.08 历史入口显示 L1 板块，可在四层导航间切换。备查区提供正文、完整数据/接口目录、下载和历史材料；“项目路线”说明本轮尚需实际验证的过程。

12.08 句子详情可用 `#catalog/2026-12-08/interfaces?delivery=l3-boundary&point=order`，返回定位为 `#report/2026-12-08/l3?row=l3-boundary&point=order`。

12.08 完整目录深链接为 `#catalog/2026-12-08/data`、`#catalog/2026-12-08/interfaces` 和 `#catalog/2026-12-08/native`，末尾可以加条目 ID 直接展开。

12.04 历史完整目录深链接为 `#catalog/2026-12-04/data` 和 `#catalog/2026-12-04/interfaces`，末尾再加 `/D17` 或 `/L3-09` 可定位并展开单项。目录按模块、优先级和关键词筛选，正文保留字段、输入输出、实现、生命周期、错误与验收例。旧的 geometry-interfaces 与 mesh-interfaces 主讲链接转到新的接口页。

12.01 备查保留 Gmsh、SMESH 与 L1–L9 对应表，支持 `#appendix/layers` 深链接及返回历史主讲。

运行 `checks/layers.py` 检查每层恰好两张图和一张三列表、全部说明的接口对应、三种尺寸、原位置返回、汇报模式、完整目录、原图、下载、历史入口和正文打印。现有 `checks/readable.py`、`checks/workflow.py` 和 `checks/interface_navigation.py` 在当前版本下转入同一检查。运行 `checks/foundation.py` 检查 12.04 历史调研，`checks/briefing.py` 检查 12.01 历史主讲。浏览器检查需要已有的 Playwright Chromium 和 PyMuPDF 环境。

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

## 早期资料的 L3 范围说明

L3 的完整职责是几何适配。本轮 13 项 L3 接口主要覆盖 CAD 通路；离散几何适配、隐式/距离场，以及隔离、缓存和失败降级规则仍需补齐。27 组数据、58 项接口是当前已列条目的草案目录，不代表全部 L1–L4 职责已覆盖。

原 81 页报告保留为此前资料快照，范围解释以当前网页和最新讲解稿为准。
