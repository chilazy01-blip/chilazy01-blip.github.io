# AI 原生网格平台进度汇报网站

网站地址：https://chilazy01-blip.github.io/mesh-platform/

独立的网格平台汇报区，发布到 chilazy01-blip/chilazy01-blip.github.io 仓库的 public/mesh-platform。原有主站内容保持原来的路径和入口。

当前默认入口为 2026 年 12 月 4 日的「基础层架构调研与公共接口设计」，沿用 12 月 3 日已复核的第一版汇报内容。8 页依次为 CGAL、Geogram、OCCT、SMLib、复用结构、几何接口、网格与计算接口、验证与近期交付。直接进入调研，聚焦王沈杰的基础层工作。

每项软件研究使用架构图、具体发现和接口影响。主讲区区分已核资料、接口草案与待验证事项；详细说明可展开讲解备注，官方来源在「依据与术语」中。页头不显示时长。配套材料包括讲解稿、内容复核、完整调研文档、PPT 和 PDF。

12 月 1 日的 7 页架构参照及 11 月 28 日的首次详细调研均按原日期保留，可从「汇报版本」或「汇报记录」进入。历史结论按各期证据理解。

## 内容与构建

- content/report.json 保存首次架构调研的结构化内容及平台路线摘要。
- content/briefing.json 保存 12.01 历史 7 页主讲。
- content/briefings/2026-12-04.json 保存本期 8 页内容、固定来源、接口表与讲解备注。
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

默认入口显示 12.04 主讲。备查区保留样本筛选、跨架构机制比较、版本边界与旧调研链接；“项目路线”将 11.28 的 0–6 阶段路线放入历史折叠区，当前说明会议口径和待确认事项。

备查区首部加入 Gmsh、SMESH 与 L1–L9 的职责对应表，区分直接对应、部分对应与待核信息。第 5 页“我们的架构”提供直达入口，支持 `#appendix/layers` 深链接及返回主讲，保持七页主讲。

运行 `checks/foundation.py` 可检查本期的 8 页翻页、图表、下载和打印；`checks/briefing.py` 检查 12.01 历史主讲的翻页、来源弹窗、两种投屏视口、移动端、旧归档、离线和打印；需要已有的 Playwright Chromium 与 PyMuPDF 环境。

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
