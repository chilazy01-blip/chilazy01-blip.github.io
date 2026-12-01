# AI 原生网格平台进度汇报网站

网站地址：https://chilazy01-blip.github.io/mesh-platform/

独立的网格平台汇报区，发布到 chilazy01-blip/chilazy01-blip.github.io 仓库的 public/mesh-platform。原有主站内容保持原来的路径和入口。

当前主讲为 2026 年 12 月 1 日的架构参照与基础模块调研：7 页、13 分钟，另留 2 分钟讨论。主讲 Gmsh、SMESH 与 Ansys Prime 公开调用架构，再解释我们的设计和基础模块。11 月 28 日的五项目详细调研作为历史记录保留。

主讲采用“一个问题、一句结论、同一个流道例子、对我们设计的影响”。架构图使用中文职责与带动词的箭头，支持三个步骤分别突出相关框和连线；源码类名放在“依据与术语”弹窗中。辅助讲解稿首页提供每页问题与结论总表。

页头不显示预计时长。SMESH 图保留几何关联、局部设置、子网格依赖与状态、算法插件及质量度量。商业页依据公开 API 给出模型、操作结果与版本配对三项适配约束；基础页主讲完整引擎与细粒度算法两种接入方式、三项已有证据及初步判断、尚缺的集成验证；五类调研范围保留为备查。投影与四个二维微例放在备查，不能代替完整基础模块调研，也不构成工程覆盖或性能结论。

## 内容与构建

- content/report.json 保存首次架构调研的结构化内容及平台路线摘要。
- content/briefing.json 保存本次 7 页主讲、架构图、样本筛选、官方来源与讲解要点。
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

默认入口显示 12.01 主讲。备查区保留样本筛选、跨架构机制比较、版本边界与旧调研链接；“项目路线”将 11.28 的 0–6 阶段路线放入历史折叠区，当前说明会议口径和待确认事项。

备查区首部加入 Gmsh、SMESH 与 L1–L9 的职责对应表，区分直接对应、部分对应与待核信息。第 5 页“我们的架构”提供直达入口，支持 `#appendix/layers` 深链接及返回主讲，保持七页主讲。

运行 `checks/briefing.py` 可检查新主讲的翻页、来源弹窗、两种投屏视口、移动端、旧归档、离线和打印；需要已有的 Playwright Chromium 与 PyMuPDF 环境。

保持 dist 的目录结构，打开 index.html 即可离线阅读。外部源码链接仍需网络。

## 追加后续进度

在 content/updates 中新增按日期命名的 JSON 文件，再运行 build.py。新报告进入汇报记录，并按日期排序；旧报告保留。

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
