# 场景生成工作进展网页

## 三库网格验收 · 2026-12-18

[五页汇报](https://chilazy01-blip.github.io/#assets-20261218)与 [PDF](https://chilazy01-blip.github.io/round17/report.pdf) 均以 12 月 16 日的 11,985 件为基线。第七至十七轮净增 2,884 件，含 12 月 17 日已公布的 2,487 件。逐轮增量见 [CSV](content/round17/media/rounds.csv)。前两期保留原锚点。

在实验工作区可用含 NumPy 和 Pillow 的 Python 执行 `python3 -B content/round17/import_snapshot.py`，核对各轮正式索引并渲染剖面。页面和 PDF 是发布时的固定快照，构建只读取静态资料。执行 `./publish.sh --check` 检查构建。

## 两轮网格验收 · 2026-12-17

[四页汇报](https://chilazy01-blip.github.io/#assets-20261217)从 12 月 16 日发布的 11,985 件算起，更新第七、八轮验收和软体专项。上一期五页按原地址保留。网站仅使用 `content/round8` 下的汇总和展示图，运行 `./publish.sh --check` 可以离线核验构建结果。

## 共享资产与体网格验收 · 2026-12-16

[五页汇报](https://chilazy01-blip.github.io/#assets-20261216)对照 12 月 13 日发布口径，展示物流增量、整件软体、普通体网格验收及第七轮启动记录。前一期四页保留在历史归档。正式收录累计 11,985 件，第七轮 10,000 件单列为启动批次。

在实验工作区运行 `python3 content/round6/import_snapshot.py` 核验冻结批次并复制展示图。发布仅使用 `content/round6/` 的页面和静态图片，不依赖原始模型或正在运行的制网任务。修改快照后应同步复核页面文字和统计。用 `./publish.sh --check` 检查。

## 两库物性进展 · 2026-12-13

本期打开 [public/index.html](public/index.html)，依次查看两库概览、摩擦与抽检、整件软体、回弹与阻尼。上一期七页移到历史归档，原锚点仍可用。家居样例目录与 12 月 13 日摩擦总表同步，旧版汇报保留原统计时点。

在本地项目工作区运行 `python3 content/round4/import_snapshot.py`，核对页面采用的固定批次、更新样例目录的分类计数及摘要。网格示意图由 `../scene_runs/whole_soft_round4_20261213/visuals.py` 从验收结果和主档绘制。切换数据版本时同时核对文字、图片和图表。静态构建使用已导出的公开统计和图片，不需要共享盘。运行 `./publish.sh --check` 仅构建和检查。

## 全库基础摩擦 · 2026-12-11

[基础摩擦](https://chilazy01-blip.github.io/#library-friction-20261211)展示干木面估值的全库覆盖率与每类抽 2 件的仿真结果。63 件展示样例均未参加本轮抽检。网站使用 `content/library-physics/friction.json`，构建及部署无需访问实验目录。

如需从原批次重新导入，在本站仓库根目录运行以下命令。导入过程核验总账摘要、资产编号、几何指纹、分类统计和抽检回执。替换批次时也需核对模板中的工况、异常说明、日期和样例范围。

```bash
python3 content/library-physics/import_friction.py ../scene_runs/friction_basic_library_20261211 ../scene_runs/full_library_mass_20261211/assets.jsonl
./publish.sh --check
```

2026-12-04：当期汇报更新为资产物性赋予与四面体化，三页说明处理规模、合格成果、失败原因、已修问题与下次待办。原2026-10-27三页已归入历史，原锚点与素材保留。汇总JSON仅包含公开统计和证据SHA，不包含原始模型、服务器路径或资产数据包。


2026-10-28 参考工作更新：新增RoboSimStudio三页，并为两项工作的每页添加官方项目、论文全文、PDF与代码入口。实验进展日期仍为10月27日。

2026-10-27 导航整理：网站改为「本期汇报／项目路线／相关工作／历史归档」四个栏目，每个栏目内部独立分页。默认打开本期汇报；旧日期页面和证据锚点保留。主站：<https://chilazy01-blip.github.io/>。

- 本期汇报：结论与dev010完整视频（42.64秒）、四项进展、问题与下一步，共3页。
- 项目路线：目标与定位、整体框架、当前技术选择，共3页，展示目前有效的路线。
- 相关工作：先选择GRAIL或RoboSimStudio，再在各自的3页内翻页。GRAIL保留工作概览、技术启发与项目取舍；RoboSimStudio新增工作定位、物理能力启发与视频路线取舍。外部方法与项目候选方向分别标注，已搁置的创新设想不纳入。
- 历史归档：目录与7份原日期记录，涵盖10月21日周报、10月14日路线调整及9月成果、框架、计划和文献对照。每份记录有日期提示，不能当作当前进展。

本目录是独立Git仓库，发布到 `chilazy01-blip/chilazy01-blip.github.io`。仅维护汇报网站，不改写项目代码、实验产物或训练状态。

## 打开与汇报

- 直接打开 `public/index.html` 或在线主站，默认显示本期汇报。顶部切换栏目，第二行切换栏目内的页面；页末也提供翻页按钮。
- 点击“汇报模式”，左右方向键只在当前栏目内翻页；相关工作按当前选中的工作独立翻页。底部显示栏目和局部页码，例如“相关工作 · GRAIL 2 / 3”；Esc退出后仍保留当前页面。顶部可随时切换栏目。
- 旧地址如 `#weekly-20261021`、`#result-dynamics`、`#evidence-training` 仍能定位到归档页，必要时自动展开详情。浏览器前进、后退可恢复栏目与页面。
- 打印仅输出当前栏目内各页；相关工作仅打印当前选中的专题，详情自动展开；PDF中的视频只显示封面。停用JavaScript时，全部内容仍按四个栏目顺序可读。
- 换电脑时解压 `scene-report-offline.zip`，保留完整目录再打开 `index.html`。视频和图片均是相对路径，不依赖网络。
- 证据摘要可展开，原始报告、服务器路径、模型和训练数据不随公开网站上传。历史比较表筛选、场景视图切换、视频和动图交互继续保留。

直达：[本期汇报](public/index.html#assets-20261217) · [项目路线](https://chilazy01-blip.github.io/#project-goal) · [GRAIL参考](https://chilazy01-blip.github.io/#reference-grail) · [RoboSimStudio参考](https://chilazy01-blip.github.io/#reference-robosim) · [历史归档](https://chilazy01-blip.github.io/#history)。

## 内容与证据

- `content/report.json`：指标表、阶段、文献、对比、计划和证据摘要；`navigation`定义四个栏目及其页内导航。
- `content/report.json` 的 `related_work`：GRAIL三页的流程、对照、启发、决定、场景问题与来源；其核对日期独立于旧文献区。
- `content/report.json` 的 `robosim_work`：RoboSimStudio三页内容与来源；`work_resources`统一维护两项工作的官方资料入口。
- `content/page.html`：静态页面模板，以及成果解读和文字说明。
- `public/style.css` / `public/app.js`：外观与渐进增强交互。
- `public/assets/`：原始展示图片/视频的逐字节副本。
- `content/assets.json`：公开素材的路径、大小与 SHA256，用于在独立仓库和 GitHub Actions 中校验素材。
- `source_manifest.json`：本地来源、SHA256、大小和采集时间，不用于公开部署。
- `public/evidence/snapshot.json`：公开的汇报内容摘要，不是实际训练数据包。
- `checks/static.py`：可在新克隆和 GitHub Actions 中运行的静态检查。
- `checks/` 下其他文件：本机浏览器脚本、截图、播放核验和打印预览；通过 `.gitignore` 留在本地。
- `.github/workflows/pages.yml`：推送到 `main` 后构建、检查并部署 `public/`。

当前统一训练目录有 145 条成功开发轨迹，其中 92 条完整腕部 RGB-D；两数不能相加，验证/失败/评价和副本隔离。MG 56/56 批次通过；E 定位对照 3/24 对 22/24，但 W 完整视觉任务未通过；9 月 28 日 MD 六模型一步预测比较也未过门，固定分支已收束。下一步先形成可执行的控制/观测方案与独立任务准入，尚无已准入的自动任务后继。旧 Panda 15 条和 C01 包保留为历史，不并入当前统计。网页不连接运行中的实验，不自动将未封存结果当作最新事实。

## 模型演示接入

汇报首页的「模型演示」打开[统一目录](https://chilazy01-blip.github.io/models/)。以后指定需要演示的模型都在这里登记，使用稳定 ID 分享。三维查看是每个模型的入口，有对应内容时再显示物理仿真和视频。

在网站仓库根目录运行下面的命令。将示例文件名换成模型的自包含 UTF-8 展示 HTML 和可选的 MP4。展示 HTML 自带脚本和显示用几何，可以单独打开。对于软体，应注明载荷、约束、参数来源和位移读数的含义。床的网页使用简化外表面、预先采样的切面和有限元模态响应，完整计算网格留在实验工作区。

```bash
python3 content/model-demos/registry.py register --id bed-001 --title '平台床 001' --summary '查看床架和软垫，并对软垫按压、卸载。' --category family-asset-2/bedroom-living-furniture --category-label 卧室与客厅家具 --asset-type 平台床 --viewer bed-display.html --simulation-anchor press --video bed-press.mp4
python3 build.py
python3 checks/static.py
```

分类沿用资产库的 family/category 目录；传入 --category、--category-label 和 --asset-type 后，目录按库内大类筛选，选择模型时按子类型分组。筛选计数只统计已登记的演示模型。旧登记未分类时显示「未分类」，重新登记时省略分类会沿用已有设置。

同一 ID 再次登记会更新该模型。后三个资源参数中只有 `--viewer` 必填。`--simulation-anchor press` 表示查看器在打开 `#press` 时启动仿真。按下方发布流程推送后，目录会列出新登记的模型。

- 程序读取 `GET /models/catalog.json`。版本字段为 `schema_version`，数组 `models` 每项包含 `id`、`title`、`summary`、`viewer`，分类字段 `category`、`category_label`、`asset_type`（旧条目可省略），可选 `simulation_anchor` 和 `video`。资源路径相对于目录 JSON 地址解析。
- 分享三维查看用 `/models/?model=bed-001`，按压演示用 `/models/?model=bed-001&view=simulation`，视频用 `view=video`。更新展示文件后，这些链接仍然适用。

## 更新流程

1. 只读核对新封存报告，明确日期、验证范围、失败和未知项。
2. 同步修改 `content/report.json` 和 `content/page.html` 中的相关解读；单独更新一个数据文件不会自动改变所有正文。不要只改日期。
3. 在本目录运行 `python3 build.py`，重新生成 `public/index.html` 和 `public/evidence/snapshot.json`。这一步不读取或修改实验项目。
4. 如需刷新原始素材副本与本地来源哈希，再运行 `python3 build.py --copy-assets`。它仅从项目读取输入，写入本报告目录。
5. 运行 `python3 checks/static.py` 检查本地链接、锚点和公开文件路径；运行 `python3 build.py --verify-sources` 核验本轮引用输入是否发生变化。若原始项目同期更新，应核对新旧证据，不自动将变更视为损坏。
6. 用浏览器复查受影响的表格、图片和交互，用户已于 2026-10-08 恢复发布请求。使用 GitHub Actions 时，提交并推送本仓库的 `main` 分支会发布 `public/`；应用连接的写权限与服务器 SSH 独立；服务器专用部署密钥已获授权，`publish.sh` 已完成首次推送和 GitHub Actions 部署。后续按下方持续发布方案执行。

本次专题验收脚本为 `checks/references-browser-20261028.cjs`；旧验收脚本保留为当时布局的记录。浏览器脚本当前环境复用了已安装的 Playwright 和 Chrome，路径写在脚本顶部；换机器时请改为自己的安装路径。网页本身不依赖这些工具。

## GitHub Pages 发布

目标账号：`chilazy01-blip`。仓库：`chilazy01-blip/chilazy01-blip.github.io`。

Git 仓库保存网页素材、页面模板、内容数据、构建脚本和发布配置；正式站点只部署 `public/`。不上传场景项目、实验文件、本地来源清单或浏览器检查记录。网站已经包含 `.nojekyll`，不需要 Node 或数据库。

### 持续发布（推荐；2026-10-08 已上线）

独立目录中的 `publish.sh` 会构建、检查、提交并推送网页；GitHub Actions 随后自动部署 `public/`。页面包含 2026-10-14 的全身控制路线调整和 2026-09-28 的历史成果；执行发布不会自动更新实验进展或重新采集数据。

本服务器的以下两项设置已经完成，首次工作流成功部署，站点已显示汇报页面。后续更新直接执行 `./publish.sh`。以下步骤保留供更换服务器或重新配置时参考：

1. 登录 `chilazy01-blip`，打开 <https://github.com/chilazy01-blip/chilazy01-blip.github.io/settings/keys> → **Add deploy key**。Title 填 `scene-report-server`，Key 粘贴服务器 `checks/scene-report-deploy-key.pub` 的完整公钥，勾选 **Allow write access**，点击 **Add key**。此公钥对应的私钥仅保存在本仓库 `.git/scene-report-deploy/`，权限 600，不在提交或公开文件范围内。
2. 打开 <https://github.com/chilazy01-blip/chilazy01-blip.github.io/settings/pages>，在 **Build and deployment → Source** 中选择 **GitHub Actions**。仓库已有本地工作流，首次推送会上传，不必另选模板。

设置完成后，在服务器终端执行：

```bash
cd /data/wsj/main/scene_report_website
./publish.sh "Publish scene report"
```

以后每次修改本目录的汇报内容，仍使用同一命令，例如：

```bash
./publish.sh "Update report progress"
```

只做本地检查、不提交或推送：

```bash
./publish.sh --check
```

推送成功后到 <https://github.com/chilazy01-blip/chilazy01-blip.github.io/actions> 等待 `Publish scene progress report` 完成，再查看 <https://chilazy01-blip.github.io/>。本地保存文件不会自动推送；脚本也没有后台监听或定时运行。读取新实验记录、核实汇报内容仍在发布之前进行。

脚本仅暂存指定的网站路径；预先暂存了其他路径会拒绝。远端有未合并提交时会停止，保留双方内容，不强制推送。认证失败时先检查 Deploy key 是否完整、是否勾选写权限；无需更改 ChatGPT GitHub 应用连接。本服务器 SSH 设置仅对当前网页仓库有效，不改变全局 Git 或其他项目配置。换服务器后需另配密钥。

依据：[GitHub 部署密钥](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys)、[GitHub Pages 发布来源](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)。

### 浏览器上传（当前可自行完成）

这是首次自动部署前准备的手动备选方案。当前已使用服务器 SSH 推送与 GitHub Actions 上线，日常更新应使用上面的持续发布流程；若切换到手动上传，需要同时调整 Pages 来源和发布目录。GitHub 应用连接与服务器 SSH、VS Code 和浏览器登录相互独立。

1. 将 `checks/github-pages-upload-20261008.zip` 下载到自己的电脑并解压。包内是 40 个公开网站文件，内容快照仍为 2026-09-28。压缩包只包含 `public/` 的内容，没有外层 `public` 文件夹。
2. 在浏览器登录 `chilazy01-blip`，打开 <https://github.com/chilazy01-blip/chilazy01-blip.github.io/upload/main>（或仓库 Code → Add file → Upload files）。
3. 把解压目录**里面的文件和文件夹**拖入上传区，包括 `index.html`、`style.css`、`app.js`、`favicon.svg`、`assets/` 和 `evidence/`；隐藏的 `.nojekyll` 若未被选中，可在仓库 Add file → Create new file 中以该文件名创建，内容写 `Disable Jekyll`。不要上传 ZIP 本身，也不要多套一层文件夹。上传后 `index.html` 应与原 README 位于仓库同一层。选择直接提交到 `main`，点击 Commit changes。
4. 打开 <https://github.com/chilazy01-blip/chilazy01-blip.github.io/settings/pages>，将 Source 设为 **Deploy from a branch**，Branch 选 **main**，目录选 **/(root)**，点击 Save；已有相同设置则无需改动。本方案不选择 GitHub Actions 源。
5. 在仓库 Actions 页面查看 Pages 部署成功，再访问 <https://chilazy01-blip.github.io/>。若仍显示初始 README，先确认部署结束，再刷新浏览器缓存。

上传后的根目录应包含：

```text
README.md          原文件可保留
index.html
style.css
app.js
favicon.svg
.nojekyll
assets/            图片、视频、动图
evidence/          内含 snapshot.json
```

后续更新可重新生成并上传这套公开文件。若改用下面的 Git 推送/Actions 方案，应先获取并合并浏览器提交，核对根目录与 `public/` 的发布布局；不要强制推送覆盖远端。

### Git 推送与自动构建（具备终端写权限后）

在仓库 **Settings → Pages → Build and deployment → Source** 中选择 **GitHub Actions**。然后在独立网页文件夹中提交并推送 `main`，或在 Actions 中手动运行 **Publish scene progress report**。设置 Pages 需要仓库管理或维护权限。

发布后预期网址为 `https://chilazy01-blip.github.io/`。是否已经上线，以 Actions 的成功部署和实际网页访问为准。

换电脑继续维护时，克隆本仓库即可：

```bash
git clone https://github.com/chilazy01-blip/chilazy01-blip.github.io.git
cd chilazy01-blip.github.io
python3 build.py
python3 checks/static.py
```

普通构建与素材检查不依赖场景项目或本机绝对路径。`--copy-assets` 和 `--verify-sources` 是原始工作区内的来源维护功能，换电脑后无需运行。

官方说明：https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages

账号切换、登录或授权应在 GitHub/连接设置界面完成，不要把密码或令牌写入本目录或对话。

## 网格平台进度汇报

网格平台另设独立汇报区：[AI 原生网格平台](https://chilazy01-blip.github.io/mesh-platform/)。首次内容是 2026 年 11 月 28 日的已有工作架构调研。源码与更新方式见 [mesh-platform/README.md](mesh-platform/README.md)。
